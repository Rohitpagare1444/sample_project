from django.db import models
from django.contrib.auth.models import AbstractUser, UserManager as BaseUserManager
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid


class UserManager(BaseUserManager):
    """
    Custom user manager for handling user creation with role assignment.
    Automatically assigns "Admin" role to superusers.
    """
    
    def create_superuser(self, email, password, **extra_fields):
        """
        Create and save a superuser with the Admin role.
        
        Args:
            email: User's email address
            password: User's password
            **extra_fields: Additional fields (username, first_name, etc.)
        
        Returns:
            User instance with Admin role assigned
        """
        # Get or create the Admin role
        admin_role, _ = Role.objects.get_or_create(
            name='admin',
            defaults={
                'description': 'Administrator with full system access',
                'is_active': True
            }
        )
        
        # Set extra fields for superuser
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', admin_role)
        
        # Validate that required fields are provided
        if not email:
            raise ValueError('Email address is required for superuser creation.')
        if not password:
            raise ValueError('Password is required for superuser creation.')
        
        # Normalize email
        email = self.normalize_email(email)
        
        # Create and save the superuser
        user = self.model(email=email, **extra_fields)
        print(self.model.mro())
        print(type(user))
        user.set_password(password)
        user.save(using=self._db)
        
        return user


class Role(models.Model):
    """
    Role model - centralized role management
    Allows easy addition of new roles and permission management
    """
    # id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True)  # ADMIN, FACILITY_OWNER, USER
    description = models.TextField(blank=True, null=True)
    permissions = models.JSONField(default=list, blank=True)  # List of permission codes
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users_role'
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
        ]
    
    def __str__(self):
        return self.name


class User(AbstractUser):
    """
    Custom User Model with role-based access
    
    Key Features:
    - UUID primary key for better security and scalability
    - Auto-generated username from email
    - Role management through FK to Role model
    - Support for multiple login methods (username/email/phone + password/OTP)
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Email and authentication fields
    email = models.EmailField(max_length=50,unique=True, db_index=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True, unique=True)
    
    # Role management (FK to Role table, not CharField)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name='users')
    
    # Profile information
    bio = models.TextField(blank=True, null=True)
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)
    
    # Multi-factor 
    # Login tracking
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    last_login_device = models.CharField(max_length=255, blank=True, null=True)
    login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)  # Account lock for security
    
    # Account status
    is_active = models.BooleanField(default=True)
    is_email_verified = models.BooleanField(default=False)
    is_phone_verified = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_password_changed = models.DateTimeField(null=True, blank=True)
    
    # Use custom manager
    objects = UserManager()
    
    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['phone_number']),
            models.Index(fields=['role']),
            models.Index(fields=['created_at']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role.name})"
    
    def save(self, *args, **kwargs):
        """
        Override save to:
        1. Auto-generate username from email if not provided
        2. Hash password (handled by AbstractUser set_password)
        """
        if not self.username and self.email:
            # Extract part before @ symbol from email
            self.username = self.email.split('@')[0]
        
        super().save(*args, **kwargs)
    
    @property
    def is_facility_owner(self):
        """Check if user is a facility owner"""
        return self.role.name == 'FACILITY_OWNER'
    
    @property
    def is_admin_user(self):
        """Check if user is an admin"""
        return self.role.name == 'ADMIN'
    
    def can_login(self):
        """Check if user can login (account not locked, active)"""
        if not self.is_active:
            return False
        
        if self.locked_until:
            from django.utils import timezone
            if timezone.now() < self.locked_until:
                return False
        
        return True


class UserVerification(models.Model):
    """
    Track verification attempts (email, phone, OTP)
    """
    VERIFICATION_TYPES = [
        ('EMAIL', 'Email Verification'),
        ('PHONE', 'Phone Verification'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='verifications')
    verification_type = models.CharField(max_length=10, choices=VERIFICATION_TYPES)
    token = models.CharField(max_length=255, unique=True, db_index=True)
    is_verified = models.BooleanField(default=False)
    otp_secret = models.CharField(max_length=32, blank=True, null=True)  # For TOTP
    otp_enabled = models.BooleanField(default=False)  # OTP enabled flag
    verified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    attempts = models.IntegerField(default=0)
    max_attempts = models.IntegerField(default=5)
    
    class Meta:
        db_table = 'users_verification'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['token']),
            models.Index(fields=['user', 'verification_type']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.verification_type}"
    
    @property
    def is_expired(self):
        """Check if verification token is expired"""
        from django.utils import timezone
        return timezone.now() > self.expires_at
    
    @property
    def attempts_remaining(self):
        """Get remaining attempts"""
        return max(0, self.max_attempts - self.attempts)


class UserPreferences(models.Model):
    """
    Store user preferences and settings
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    
    # Notification preferences
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    push_notifications = models.BooleanField(default=True)
    
    # Interests (sports)
    interested_sports = models.JSONField(default=list, blank=True)
    
    # Preferences
    preferred_locations = models.JSONField(default=list, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users_preferences'
        indexes = [
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        return f"preferences for {self.user.username}"


class UserBookingStats(models.Model):
    """
    Track user booking statistics
    Updated via signals when bookings are created/cancelled/completed
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='booking_stats')
    
    # Booking counts
    total_bookings = models.IntegerField(default=0)
    successful_bookings = models.IntegerField(default=0)
    cancelled_bookings = models.IntegerField(default=0)
    no_show_bookings = models.IntegerField(default=0)
    
    # Financial tracking
    total_refunded = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    # Activity tracking
    total_reviews_given = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_booking_stats'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['total_bookings']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - Bookings: {self.total_bookings}"
    
    @property
    def cancellation_rate(self):
        """Calculate cancellation rate percentage"""
        if self.total_bookings == 0:
            return 0
        return (self.cancelled_bookings / self.total_bookings) * 100
    
    @property
    def success_rate(self):
        """Calculate success rate percentage"""
        if self.total_bookings == 0:
            return 0
        return (self.successful_bookings / self.total_bookings) * 100