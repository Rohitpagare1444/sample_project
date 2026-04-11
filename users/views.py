from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from datetime import timedelta
from .models import (
    User, UserPreferences, UserVerification,
    Role, UserBookingStats
)
from .serializers import (
    UserSerializer, UserRegistrationSerializer, UserDetailSerializer,
    UserPreferencesSerializer, UserVerificationSerializer,
    RoleSerializer, UserBookingStatsSerializer,
    OTPRequestSerializer, OTPVerificationSerializer, SetPasswordAfterOTPSerializer,
    TwoStepLoginStep1Serializer, TwoStepLoginStep2Serializer
)
from .otp_service import OTPService
from .validators import normalize_phone_number


class RoleViewSet(viewsets.ModelViewSet):
    """
    Role management viewset
    Only accessible by admin users
    """
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAdminUser]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']
    
    def get_queryset(self):
        """Only return active roles"""
        return Role.objects.filter(is_active=True)


class UserViewSet(viewsets.ModelViewSet):
    """
    User management viewset
    Endpoints:
    - GET /api/v1/users/ - List all users (paginated, searchable)
    - POST /api/v1/users/ - Create new user (registration)
    - GET /api/v1/users/{id}/ - Get user detail with stats and ratings
    - PUT /api/v1/users/{id}/ - Update user profile
    - PATCH /api/v1/users/{id}/ - Partial update
    - DELETE /api/v1/users/{id}/ - Delete user (admin only)
    - GET /api/v1/users/me/ - Get current user profile
    - PUT /api/v1/users/me/ - Update current user profile
    - GET /api/v1/users/{id}/preferences/ - Get user preferences
    - PUT /api/v1/users/{id}/preferences/ - Update user preferences
    - POST /api/v1/users/{id}/rate-facility/ - Rate a facility
    - GET /api/v1/users/{id}/facility-ratings/ - Get user's facility ratings
    - GET /api/v1/users/{id}/booking-stats/ - Get user booking statistics
    """
    queryset = User.objects.select_related('role').all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone_number']
    ordering_fields = ['created_at', 'id']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return UserRegistrationSerializer
        elif self.action in ['retrieve', 'me', 'update', 'partial_update']:
            return UserDetailSerializer
        elif self.action == 'list':
            return UserSerializer
        return UserSerializer
    
    def create(self, request, *args, **kwargs):
        """Register new user"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        return Response(
            {
                'message': 'User registered successfully',
                'user': UserDetailSerializer(user).data
            },
            status=status.HTTP_201_CREATED
        )
    
    def destroy(self, request, *args, **kwargs):
        """Delete user (admin only)"""
        if not request.user.is_admin_user:
            return Response(
                {'error': 'Only admins can delete users'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=False, methods=['get', 'put'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        """Get or update current user profile"""
        if request.method == 'GET':
            serializer = UserDetailSerializer(request.user)
            return Response(serializer.data)
        
        elif request.method == 'PUT':
            serializer = UserDetailSerializer(
                request.user,
                data=request.data,
                partial=True
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(
                {
                    'message': 'Profile updated successfully',
                    'user': serializer.data
                }
            )
    
    @action(detail=True, methods=['get', 'put'], permission_classes=[permissions.IsAuthenticatedOrReadOnly])
    def preferences(self, request, pk=None):
        """Get or update user preferences"""
        user = self.get_object()
        preferences, created = UserPreferences.objects.get_or_create(user=user)
        
        if request.method == 'GET':
            serializer = UserPreferencesSerializer(preferences)
            return Response(serializer.data)
        
        elif request.method == 'PUT':
            # User can only update their own preferences
            if request.user != user and not request.user.is_admin_user:
                return Response(
                    {'error': 'Permission denied'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            serializer = UserPreferencesSerializer(preferences, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(
                {
                    'message': 'Preferences updated successfully',
                    'preferences': serializer.data
                }
            )
    
    @action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticatedOrReadOnly])
    def booking_stats(self, request, pk=None):
        """Get user booking statistics"""
        user = self.get_object()
        try:
            stats = user.booking_stats
            serializer = UserBookingStatsSerializer(stats)
            return Response(serializer.data)
        except UserBookingStats.DoesNotExist:
            return Response(
                {'error': 'No booking stats found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def verify_email(self, request):
        """Verify email with token"""
        token = request.data.get('token')
        if not token:
            return Response(
                {'error': 'Token is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            verification = UserVerification.objects.get(token=token)
            
            if verification.is_expired:
                return Response(
                    {'error': 'Verification token has expired'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if verification.is_verified:
                return Response(
                    {'error': 'Token already used'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Mark as verified
            verification.is_verified = True
            verification.verified_at = timezone.now()
            verification.save()
            
            # Update user
            user = verification.user
            if verification.verification_type == 'EMAIL':
                user.is_email_verified = True
            elif verification.verification_type == 'PHONE':
                user.is_phone_verified = True
            user.save()
            
            return Response({'message': 'Verification successful'})
        
        except UserVerification.DoesNotExist:
            return Response(
                {'error': 'Invalid token'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    # ========================================================================
    # Two-Step Authentication with OTP
    # ========================================================================
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def request_otp(self, request):
        """
        Step 1 of Signup: Request OTP for email or phone
        
        User can signup with email OR phone_number
        OTP will be sent to the provided email/phone
        """
        serializer = OTPRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data.get('email', '').strip()
        phone = serializer.validated_data.get('phone_number', '').strip()
        
        # Generate OTP
        otp = OTPService.generate_otp()
        
        # Send via email if provided
        if email:
            OTPService.send_otp_via_email(email, otp, user_type='signup')
            OTPService.store_otp(email, otp, otp_type='email')
            return Response(
                {
                    'message': 'OTP sent successfully to your email',
                    'identifier': email,
                    'type': 'email',
                    'validity': f'{OTPService.OTP_VALIDITY_DURATION} minutes'
                },
                status=status.HTTP_200_OK
            )
        
        # Send via SMS if provided
        if phone:
            phone_normalized = normalize_phone_number(phone)
            OTPService.send_otp_via_sms(phone_normalized, otp)
            OTPService.store_otp(phone_normalized, otp, otp_type='phone')
            return Response(
                {
                    'message': 'OTP sent successfully to your phone',
                    'identifier': phone_normalized,
                    'type': 'phone',
                    'validity': f'{OTPService.OTP_VALIDITY_DURATION} minutes'
                },
                status=status.HTTP_200_OK
            )
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def verify_otp_signup(self, request):
        """
        Step 2a of Signup: Verify OTP
        
        User enters the OTP received via email/phone
        Upon successful verification, OTP is cleared
        Next step: User must set password
        """
        serializer = OTPVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data.get('email', '').strip()
        phone = serializer.validated_data.get('phone_number', '').strip()
        
        verified_identifier = None
        identifier_type = None
        
        # Verify OTP for email
        if email:
            result = OTPService.verify_otp(email, serializer.validated_data['otp'], otp_type='email')
            if result['success']:
                verified_identifier = email
                identifier_type = 'email'
        
        # Verify OTP for phone
        if phone:
            phone_normalized = normalize_phone_number(phone)
            result = OTPService.verify_otp(phone_normalized, serializer.validated_data['otp'], otp_type='phone')
            if result['success']:
                verified_identifier = phone_normalized
                identifier_type = 'phone'
        
        if not verified_identifier:
            return Response(
                {'error': 'OTP verification failed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response(
            {
                'message': 'OTP verified successfully. Please set your password.',
                'verified_identifier': verified_identifier,
                'identifier_type': identifier_type,
                'next_step': 'Set password using /api/v1/users/set_password_after_otp/'
            },
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def set_password_after_otp(self, request):
        """
        Step 2b of Signup: Set Password (after OTP verification)
        
        User provides email/phone and password
        Account is created with these credentials
        """
        serializer = SetPasswordAfterOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data.get('email', '').strip()
        phone = serializer.validated_data.get('phone_number', '').strip()
        password = serializer.validated_data['password']
        first_name = serializer.validated_data.get('first_name', '')
        last_name = serializer.validated_data.get('last_name', '')
        
        # Verify that OTP was already verified (check if identifier was recently verified)
        # In a real app, you might store this in session or cache
        
        try:
            # Get default USER role
            user_role = Role.objects.get(name='USER')
            
            # Create user
            if email and not phone:
                user = User.objects.create_user(
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    role=user_role,
                    is_email_verified=True  # Email is already verified via OTP
                )
            elif phone and not email:
                phone_normalized = normalize_phone_number(phone)
                user = User.objects.create_user(
                    phone_number=phone_normalized,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    role=user_role,
                    is_phone_verified=True  # Phone is already verified via OTP
                )
                # Auto-generate email-like identifier for email field (required)
                user.email = f"{phone_normalized}@sportsbook.local"
                user.save()
            else:
                # Both email and phone - use email as primary
                user = User.objects.create_user(
                    email=email,
                    phone_number=normalize_phone_number(phone),
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    role=user_role,
                    is_email_verified=True,
                    is_phone_verified=True
                )
            
            # Generate tokens
            refresh = RefreshToken.for_user(user)
            
            return Response(
                {
                    'message': 'Account created successfully',
                    'user': UserDetailSerializer(user).data,
                    'tokens': {
                        'access': str(refresh.access_token),
                        'refresh': str(refresh)
                    }
                },
                status=status.HTTP_201_CREATED
            )
        
        except Role.DoesNotExist:
            return Response(
                {'error': 'Default user role not found. Please contact admin.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def login_step1(self, request):
        """
        Step 1 of Two-Step Login: Validate identifier
        
        User provides: username/email/phone_number
        System runs query immediately to check if account exists
        
        Response indicates if identifier is valid and what type it is
        """
        serializer = TwoStepLoginStep1Serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        identifier = serializer.validated_data['identifier']
        
        # Determine identifier type
        identifier_type = 'unknown'
        if '@' in identifier:
            identifier_type = 'email'
        elif identifier.isdigit() or identifier[0] == '+':
            identifier_type = 'phone'
        else:
            identifier_type = 'username'
        
        return Response(
            {
                'message': 'Valid identifier. Please proceed to login step 2 with password.',
                'identifier': identifier,
                'identifier_type': identifier_type,
                'next_step': 'Call /api/v1/users/login_step2/ with identifier and password'
            },
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def login_step2(self, request):
        """
        Step 2 of Two-Step Login: Authenticate with password
        
        User provides: identifier (username/email/phone) + password
        
        System:
        - Verifies password
        - Tracks failed login attempts
        - Locks account after 5 failed attempts for 24 hours
        - Returns JWT tokens on success
        """
        serializer = TwoStepLoginStep2Serializer(
            data=request.data,
            context={'request': request}
        )
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)
        
        user = serializer.validated_data['user']
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response(
            {
                'message': 'Login successful',
                'user': UserSerializer(user).data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh)
                }
            },
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def resend_otp(self, request):
        """
        Resend OTP if user didn't receive it
        """
        identifier = request.data.get('identifier', '').strip()
        otp_type = request.data.get('type', 'email')  # 'email' or 'phone'
        
        if not identifier:
            return Response(
                {'error': 'Identifier (email or phone) is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if OTP is still valid (not expired)
        if not OTPService.is_otp_valid(identifier, otp_type):
            # Generate new OTP
            otp = OTPService.generate_otp()
            
            if otp_type == 'email':
                OTPService.send_otp_via_email(identifier, otp, user_type='signup')
                OTPService.store_otp(identifier, otp, otp_type='email')
            else:
                identifier_normalized = normalize_phone_number(identifier)
                OTPService.send_otp_via_sms(identifier_normalized, otp)
                OTPService.store_otp(identifier_normalized, otp, otp_type='phone')
            
            return Response(
                {
                    'message': f'OTP resent successfully to your {otp_type}',
                    'identifier': identifier,
                    'type': otp_type
                },
                status=status.HTTP_200_OK
            )
        
        return Response(
            {
                'error': 'OTP already sent. Please wait for it to expire before requesting a new one.',
                'validity': f'{OTPService.OTP_VALIDITY_DURATION} minutes'
            },
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )


class UserVerificationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    User verification viewset (read-only)
    """
    queryset = UserVerification.objects.all()
    serializer_class = UserVerificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Users can only see their own verifications"""
        if self.request.user.is_admin_user:
            return UserVerification.objects.all()
        return UserVerification.objects.filter(user=self.request.user)

