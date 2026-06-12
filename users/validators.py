"""
Custom validators for user authentication
"""

import re
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

User = get_user_model()


def validate_phone_number(value):
    """
    Validate phone number is 10 digits
    Accepts: 1234567890, +91 1234567890, +1 (123) 456-7890, etc.
    """
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', value)
    
    if len(digits_only) < 10:
        raise ValidationError('Phone number must be at least 10 digits.')
    
    if len(digits_only) > 10:
        raise ValidationError('Phone number cannot be more than 15 digits.')
    
    return True


def validate_email_unique(email):
    """
    Check if email is already registered
    """
    if User.objects.filter(email=email).exists():
        raise ValidationError('This email is already registered.')
    return True


def validate_phone_unique(phone):
    """
    Check if phone number is already registered
    """
    if User.objects.filter(phone_number=phone).exists():
        raise ValidationError('This phone number is already registered.')
    return True


def validate_phone_exists(phone):
    """
    Check if phone number exists in database (for login)
    """
    if not User.objects.filter(phone_number=phone).exists():
        raise ValidationError('No account found with this phone number.')
    return True


def validate_email_exists(email):
    """
    Check if email exists in database (for login)
    """
    if not User.objects.filter(email=email).exists():
        raise ValidationError('No account found with this email.')
    return True


def validate_username_exists(username):
    """
    Check if username exists in database (for login)
    """
    if not User.objects.filter(username=username).exists():
        raise ValidationError('No account found with this username.')
    return True


def validate_password_strength(password):
    """
    Validate password meets security requirements:
    - At least 8 characters
    - Contains uppercase letter
    - Contains lowercase letter
    - Contains digit
    - Contains special character
    """
    if len(password) < 8:
        raise ValidationError('Password must be at least 8 characters long.')
    
    if not re.search(r'[A-Z]', password):
        raise ValidationError('Password must contain at least one uppercase letter.')
    
    if not re.search(r'[a-z]', password):
        raise ValidationError('Password must contain at least one lowercase letter.')
    
    if not re.search(r'\d', password):
        raise ValidationError('Password must contain at least one digit.')
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        raise ValidationError('Password must contain at least one special character (!@#$%^&*(),.?":{}|<>).')
    
    return True


def normalize_phone_number(phone):
    """
    Normalize phone number to standard format
    Returns: str of digits only (10 digits minimum)
    """
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Keep last 10 digits (handles country codes)
    if len(digits_only) > 10:
        digits_only = digits_only[-10:]
    
    return digits_only
