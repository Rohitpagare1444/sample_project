from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from datetime import timedelta
from .models import (
    User, UserPreferences, UserVerification, Role,
    UserBookingStats
)
from .validators import (
    validate_phone_number, validate_email_unique, validate_phone_unique,
    validate_phone_exists, validate_email_exists, validate_username_exists,
    validate_password_strength, normalize_phone_number
)
from .otp_service import OTPService


# ============================================================================
# OTP & Two-Step Authentication Serializers
# ============================================================================

class OTPRequestSerializer(serializers.Serializer):
    """
    Request OTP for signup
    User can signup with email OR phone_number
    """
    email = serializers.EmailField(required=False, allow_blank=True)
    phone_number = serializers.CharField(required=False, allow_blank=True, max_length=20)
    
    def validate(self, data):
        """Validate that either email or phone is provided"""
        email = data.get('email', '').strip()
        phone = data.get('phone_number', '').strip()
        
        # At least one must be provided
        if not email and not phone:
            raise serializers.ValidationError(
                'Either email or phone_number must be provided.'
            )
        
        # Validate and normalize phone if provided
        if phone:
            try:
                validate_phone_number(phone)
                data['phone_number'] = normalize_phone_number(phone)
                validate_phone_unique(data['phone_number'])
            except serializers.ValidationError as e:
                raise serializers.ValidationError({'phone_number': str(e)})
        
        # Validate email if provided
        if email:
            try:
                validate_email_unique(email)
            except serializers.ValidationError as e:
                raise serializers.ValidationError({'email': str(e)})
        
        return data


class OTPVerificationSerializer(serializers.Serializer):
    """
    Verify OTP and create user account (without password yet)
    """
    email = serializers.EmailField(required=False, allow_blank=True)
    phone_number = serializers.CharField(required=False, allow_blank=True)
    otp = serializers.CharField(max_length=10, min_length=4)
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    
    def validate_otp(self, value):
        """Validate OTP format"""
        if not value.isdigit():
            raise serializers.ValidationError('OTP must contain only digits.')
        return value
    
    def validate(self, data):
        """Verify OTP and check identifier"""
        otp = data.get('otp')
        email = data.get('email', '').strip()
        phone = data.get('phone_number', '').strip()
        
        if not email and not phone:
            raise serializers.ValidationError('Either email or phone_number must be provided.')
        
        # Verify OTP for email
        if email:
            result = OTPService.verify_otp(email, otp, otp_type='email')
            if not result['success']:
                raise serializers.ValidationError({
                    'otp': result['message'],
                    'attempts_remaining': result['attempts_remaining']
                })
        
        # Verify OTP for phone
        if phone:
            phone = normalize_phone_number(phone)
            result = OTPService.verify_otp(phone, otp, otp_type='phone')
            if not result['success']:
                raise serializers.ValidationError({
                    'otp': result['message'],
                    'attempts_remaining': result['attempts_remaining']
                })
        
        return data


class SetPasswordAfterOTPSerializer(serializers.Serializer):
    """
    Set password after OTP verification (Step 2 of signup)
    """
    email = serializers.EmailField(required=False, allow_blank=True)
    phone_number = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    
    def validate_password(self, value):
        """Validate password strength"""
        try:
            validate_password_strength(value)
        except serializers.ValidationError as e:
            raise serializers.ValidationError(str(e))
        return value
    
    def validate(self, data):
        """Validate passwords match"""
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({
                'password': 'Passwords do not match.'
            })
        
        # Ensure email or phone is provided
        if not data.get('email') and not data.get('phone_number'):
            raise serializers.ValidationError(
                'Either email or phone_number must be provided.'
            )
        
        return data


class TwoStepLoginStep1Serializer(serializers.Serializer):
    """
    Step 1 of Login: Validate identifier (email/phone/username)
    This endpoint runs a query immediately to check if user exists
    """
    identifier = serializers.CharField(max_length=255)  # email, phone, or username
    
    def validate_identifier(self, value):
        """Check if identifier (email, phone, or username) exists"""
        value = value.strip().lower()
        
        # Try to find user by email
        if '@' in value:
            try:
                validate_email_exists(value)
            except serializers.ValidationError:
                raise serializers.ValidationError(
                    'No account found with this email address.'
                )
            return value
        
        # Try to find user by phone (10 digits)
        elif value.isdigit() or (value[0] == '+' and value[1:].replace(' ', '').isdigit()):
            try:
                validate_phone_number(value)
                normalized = normalize_phone_number(value)
                validate_phone_exists(normalized)
                return normalized
            except serializers.ValidationError as e:
                raise serializers.ValidationError(str(e))
        
        # Try to find user by username
        else:
            try:
                validate_username_exists(value)
            except serializers.ValidationError:
                raise serializers.ValidationError(
                    'No account found with this username.'
                )
            return value


class TwoStepLoginStep2Serializer(serializers.Serializer):
    """
    Step 2 of Login: Authenticate with password
    User must provide identifier and password
    Tracks login attempts and locks account after N failures
    """
    identifier = serializers.CharField(max_length=255)  # email, phone, or username
    password = serializers.CharField(write_only=True)
    
    def validate(self, data):
        """
        Validate password and check for account lockout
        """
        identifier = data.get('identifier', '').strip().lower()
        password = data.get('password', '')
        
        # Find user by email, phone, or username
        user = None
        if '@' in identifier:
            user = User.objects.filter(email=identifier).first()
        elif identifier.isdigit() or (identifier[0] == '+'):
            normalized = normalize_phone_number(identifier)
            user = User.objects.filter(phone_number=normalized).first()
        else:
            user = User.objects.filter(username=identifier).first()
        
        if not user:
            raise serializers.ValidationError(
                'Invalid identifier or password.'
            )
        
        # Check if account is locked
        if user.locked_until:
            from django.utils import timezone
            if timezone.now() < user.locked_until:
                remaining_time = (user.locked_until - timezone.now()).total_seconds() / 60
                raise serializers.ValidationError({
                    'error': f'Account is locked. Try again in {int(remaining_time)} minutes.',
                    'locked_until': user.locked_until
                })
            else:
                # Lock period has expired, reset attempts
                user.login_attempts = 0
                user.locked_until = None
                user.save()
        
        # Check password
        if not user.check_password(password):
            # Increment failed attempts
            user.login_attempts += 1
            
            # Lock account if max attempts reached
            max_attempts = 5  # Configurable
            if user.login_attempts >= max_attempts:
                # Lock for 24 hours
                user.locked_until = timezone.now() + timedelta(hours=24)
                user.save()
                raise serializers.ValidationError({
                    'error': f'Too many failed login attempts. Account locked for 24 hours.',
                    'locked_until': user.locked_until
                })
            else:
                user.save()
                attempts_remaining = max_attempts - user.login_attempts
                raise serializers.ValidationError({
                    'error': f'Invalid identifier or password.',
                    'attempts_remaining': attempts_remaining
                })
        
        # Check if user is active
        if not user.is_active:
            raise serializers.ValidationError('This account has been deactivated.')
        
        # Check if email is verified (optional depending on requirements)
        # if not user.is_email_verified and not user.is_phone_verified:
        #     raise serializers.ValidationError('Please verify your email or phone before logging in.')
        
        # Reset login attempts on successful authentication
        user.login_attempts = 0
        user.locked_until = None
        user.last_login_ip = self.context.get('request').META.get('REMOTE_ADDR')
        user.save()
        
        data['user'] = user
        return data


class RoleSerializer(serializers.ModelSerializer):
    """Role serializer for role management"""
    class Meta:
        model = Role
        fields = ['id', 'name', 'description', 'permissions', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class UserBookingStatsSerializer(serializers.ModelSerializer):
    """User booking statistics serializer"""
    cancellation_rate = serializers.SerializerMethodField(read_only=True)
    success_rate = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = UserBookingStats
        fields = [
            'id', 'total_bookings', 'successful_bookings',
            'cancelled_bookings', 'no_show_bookings',
            'total_amount_spent', 'total_refunded',
            'average_rating_given', 'total_reviews_given',
            'cancellation_rate', 'success_rate',
            'created_at', 'updated_at'
        ]
        read_only_fields = fields
    
    def get_cancellation_rate(self, obj):
        return obj.cancellation_rate
    
    def get_success_rate(self, obj):
        return obj.success_rate

class UserSerializer(serializers.ModelSerializer):
    """
    Basic user serializer for registration/list
    Includes role reference (FK) using role object
    """
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    role_name = serializers.CharField(source='role.name', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'phone_number', 'role', 'role_name',
            'is_email_verified', 'is_phone_verified',
            'is_active', 'created_at', 'password'
        ]
        read_only_fields = ['id', 'username', 'created_at', 'role_name']
        extra_kwargs = {
            'password': {'write_only': True, 'min_length': 8}
        }
    
    def create(self, validated_data):
        """Create user with password hashing"""
        password = validated_data.pop('password')
        # Ensure role is provided
        if 'role' not in validated_data:
            # Default to USER role
            user_role = Role.objects.get(name='USER')
            validated_data['role'] = user_role
        
        user = User.objects.create_user(**validated_data, password=password)
        return user


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Extended user serializer for registration
    Auto-fills username from email if not provided
    """
    password = serializers.CharField(write_only=True, required=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'phone_number', 'first_name', 'last_name',
            'password', 'password_confirm', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def validate(self, data):
        """Validate password match"""
        if data['password'] != data.pop('password_confirm'):
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return data
    
    def create(self, validated_data):
        """Create user with default USER role"""
        password = validated_data.pop('password')
        
        # Default role is USER
        user_role = Role.objects.get(name='USER')
        user = User.objects.create_user(
            **validated_data,
            password=password,
            role=user_role
        )
        return user


class UserDetailSerializer(serializers.ModelSerializer):
    """
    Detailed user serializer with profile info and stats
    """
    role_name = serializers.CharField(source='role.name', read_only=True)
    booking_stats = UserBookingStatsSerializer(read_only=True, source='booking_stats')
    profile_completion = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'phone_number', 'role', 'role_name', 'bio', 'profile_image',
            'is_email_verified', 'is_phone_verified',
            'is_active', 'last_login_ip', 'created_at', 'updated_at',
            'booking_stats', 'profile_completion'
        ]
        read_only_fields = [
            'id', 'username', 'created_at', 'updated_at',
            'role_name', 'booking_stats'
        ]
    
    def get_profile_completion(self, obj):
        """Calculate profile completion percentage"""
        completed = 0
        total = 6
        
        if obj.first_name:
            completed += 1
        if obj.last_name:
            completed += 1
        if obj.phone_number:
            completed += 1
        if obj.bio:
            completed += 1
        if obj.profile_image:
            completed += 1
        if obj.is_email_verified:
            completed += 1
        
        return (completed / total) * 100


class UserPreferencesSerializer(serializers.ModelSerializer):
    """User preferences serializer"""
    class Meta:
        model = UserPreferences
        fields = [
            'id', 'email_notifications', 'sms_notifications',
            'push_notifications', 'show_profile_publicly', 'show_email',
            'interested_sports', 'preferred_time_slots', 'preferred_locations',
            'updated_at'
        ]
        read_only_fields = ['id', 'updated_at']


class UserVerificationSerializer(serializers.ModelSerializer):
    """User verification serializer"""
    is_expired = serializers.SerializerMethodField(read_only=True)
    attempts_remaining = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = UserVerification
        fields = [
            'id', 'user', 'verification_type', 'is_verified', 'verified_at',
            'created_at', 'expires_at', 'is_expired', 'attempts', 'attempts_remaining'
        ]
        read_only_fields = [
            'id', 'user', 'verified_at', 'created_at', 'is_expired',
            'attempts', 'attempts_remaining'
        ]
    
    def get_is_expired(self, obj):
        return obj.is_expired
    
    def get_attempts_remaining(self, obj):
        return obj.attempts_remaining


class UserLightSerializer(serializers.ModelSerializer):
    """Light user serializer for nested responses"""
    role_name = serializers.CharField(source='role.name', read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'role_name']
        read_only_fields = fields
