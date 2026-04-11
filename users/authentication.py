"""
Custom authentication backend for multi-field login support
"""

from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class MultiFieldAuthenticationBackend(ModelBackend):
    """
    Custom authentication backend that supports login with:
    - username
    - email
    - phone_number
    
    Combined with password authentication
    
    Features:
    - Tracks failed login attempts
    - Locks account after 5 failed attempts for 24 hours
    - Resets attempts on successful login
    - Validates user is active before authentication
    """
    
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION = 24  # hours
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Authenticate user with username/email/phone_number and password
        
        Args:
            request: Django request object
            username: Can be username, email, or phone_number
            password: User password
            
        Returns:
            User object if authentication successful, None otherwise
        """
        
        if username is None or password is None:
            return None
        
        username = username.strip().lower()
        
        try:
            # Try to find user by username, email, or phone_number
            user = User.objects.get(
                Q(username=username) |
                Q(email=username) |
                Q(phone_number=username)
            )
        except User.DoesNotExist:
            # If user doesn't exist, return None
            # In production, could log this attempt
            return None
        
        # Check if account is locked
        if not self._check_account_lock(user):
            return None
        
        # Check if user can login (not locked, active)
        if not user.can_login():
            return None
        
        # Check password
        if user.check_password(password) and self.user_can_authenticate(user):
            # Reset login attempts on successful authentication
            self._reset_login_attempts(user)
            
            # Update last login IP
            if request:
                user.last_login_ip = request.META.get('REMOTE_ADDR')
                user.last_login_device = request.META.get('HTTP_USER_AGENT', '')[:255]
                user.save(update_fields=['last_login_ip', 'last_login_device'])
            
            return user
        else:
            # Increment failed attempts
            self._increment_login_attempts(user)
            return None
    
    def _check_account_lock(self, user):
        """
        Check if account is locked due to failed attempts
        Returns: True if account is NOT locked, False if locked
        """
        if not user.locked_until:
            return True
        
        now = timezone.now()
        if now >= user.locked_until:
            # Lock period has expired, unlock account
            user.locked_until = None
            user.login_attempts = 0
            user.save(update_fields=['locked_until', 'login_attempts'])
            return True
        
        # Account is still locked
        return False
    
    def _increment_login_attempts(self, user):
        """
        Increment failed login attempts and lock if needed
        """
        user.login_attempts += 1
        
        if user.login_attempts >= self.MAX_LOGIN_ATTEMPTS:
            # Lock account for 24 hours
            user.locked_until = timezone.now() + timedelta(hours=self.LOCKOUT_DURATION)
        
        user.save(update_fields=['login_attempts', 'locked_until'])
    
    def _reset_login_attempts(self, user):
        """
        Reset login attempts after successful authentication
        """
        if user.login_attempts != 0 or user.locked_until is not None:
            user.login_attempts = 0
            user.locked_until = None
            user.save(update_fields=['login_attempts', 'locked_until'])
    
    def get_user(self, user_id):
        """Get user by ID"""
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None


class OTPAuthenticationBackend:
    """
    OTP-based authentication backend
    Supports login via OTP instead of password
    
    Features:
    - Validates OTP against stored value
    - Tracks OTP attempts
    - Can be combined with multi-factor authentication
    """
    
    MAX_OTP_ATTEMPTS = 5
    OTP_VALIDITY_DURATION = 5  # minutes
    
    @staticmethod
    def authenticate_with_otp(user, otp_code):
        """
        Authenticate user with OTP code
        
        Args:
            user: User object
            otp_code: OTP code to verify
            
        Returns:
            True if OTP is valid, False otherwise
        """
        
        if not user.otp_enabled or not user.otp_secret:
            return False
        
        # You would integrate with a library like pyotp here
        # For now, this is a placeholder
        # Example implementation:
        # import pyotp
        # totp = pyotp.TOTP(user.otp_secret)
        # return totp.verify(otp_code)
        
        return False
    
    @staticmethod
    def generate_otp_secret(user):
        """
        Generate and save OTP secret for user
        
        Args:
            user: User object
        
        Returns:
            OTP secret string
        """
        try:
            import pyotp
            secret = pyotp.random_base32()
            user.otp_secret = secret
            user.otp_enabled = False  # Require user to verify OTP first
            user.save(update_fields=['otp_secret', 'otp_enabled'])
            return secret
        except ImportError:
            # pyotp not installed
            return None
    
    @staticmethod
    def verify_and_enable_otp(user, otp_code):
        """
        Verify OTP code and enable OTP for user
        
        Args:
            user: User object
            otp_code: OTP code to verify
        
        Returns:
            True if verification successful, False otherwise
        """
        try:
            import pyotp
            if not user.otp_secret:
                return False
            
            totp = pyotp.TOTP(user.otp_secret)
            if totp.verify(otp_code):
                user.otp_enabled = True
                user.save(update_fields=['otp_enabled'])
                return True
        except ImportError:
            pass
        
        return False
