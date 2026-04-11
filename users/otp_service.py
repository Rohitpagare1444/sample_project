"""
OTP (One-Time Password) Generation and Verification Service
"""

import random
import string
from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.core.cache import cache
import logging

logger = logging.getLogger(__name__)


class OTPService:
    """
    Service for generating, storing, and verifying OTPs
    Uses Django cache for OTP storage (configurable backend)
    """
    
    # Configuration
    OTP_LENGTH = 6  # 6-digit OTP
    OTP_VALIDITY_DURATION = 5  # 5 minutes
    OTP_CACHE_TIMEOUT = OTP_VALIDITY_DURATION * 60  # Convert to seconds
    MAX_OTP_ATTEMPTS = 5
    
    @staticmethod
    def generate_otp():
        """
        Generate a random 6-digit OTP
        Returns: str (e.g., "123456")
        """
        return ''.join(random.choices(string.digits, k=OTPService.OTP_LENGTH))
    
    @staticmethod
    def send_otp_via_email(email, otp, user_type='signup'):
        """
        Send OTP via email
        
        Args:
            email: recipient email
            otp: OTP code
            user_type: 'signup' or 'forgot_password'
        
        Returns: bool (success/failure)
        """
        try:
            if user_type == 'signup':
                subject = 'SportsBook - Verify Your Email Address'
                message = f"""
                Hello,
                
                Welcome to SportsBook! Your One-Time Password (OTP) for email verification is:
                
                {otp}
                
                This OTP is valid for 5 minutes. Do not share this code with anyone.
                
                If you didn't request this code, please ignore this email.
                
                Best regards,
                SportsBook Team
                """
            else:  # forgot_password
                subject = 'SportsBook - Password Reset OTP'
                message = f"""
                Hello,
                
                Your One-Time Password (OTP) for password reset is:
                
                {otp}
                
                This OTP is valid for 5 minutes. Do not share this code with anyone.
                
                If you didn't request this, please ignore this email.
                
                Best regards,
                SportsBook Team
                """
            
            # Send email
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            
            logger.info(f"OTP sent successfully to {email}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to send OTP to {email}: {str(e)}")
            return False
    
    @staticmethod
    def send_otp_via_sms(phone_number, otp):
        """
        Send OTP via SMS (placeholder - implement with Twilio/AWS SNS)
        
        Args:
            phone_number: recipient phone
            otp: OTP code
        
        Returns: bool (success/failure)
        """
        try:
            # TODO: Integrate with SMS provider (Twilio, AWS SNS, etc.)
            # Example with Twilio:
            # from twilio.rest import Client
            # client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            # message = client.messages.create(
            #     to=phone_number,
            #     from_=settings.TWILIO_PHONE_NUMBER,
            #     body=f"Your SportsBook OTP is: {otp}. Valid for 5 minutes."
            # )
            
            # For now, just log it (in development)
            logger.info(f"OTP for {phone_number}: {otp} (valid for 5 minutes)")
            return True
        
        except Exception as e:
            logger.error(f"Failed to send OTP to {phone_number}: {str(e)}")
            return False
    
    @staticmethod
    def store_otp(identifier, otp, otp_type='email'):
        """
        Store OTP in cache with expiry
        
        Args:
            identifier: email or phone_number
            otp: OTP code
            otp_type: 'email' or 'phone'
        
        Returns: bool (success)
        """
        cache_key = f"otp:{otp_type}:{identifier}"
        
        # Store OTP with expiry
        cache.set(cache_key, otp, OTPService.OTP_CACHE_TIMEOUT)
        
        # Store attempts counter
        attempts_key = f"otp_attempts:{otp_type}:{identifier}"
        cache.set(attempts_key, 0, OTPService.OTP_CACHE_TIMEOUT)
        
        logger.info(f"OTP stored for {otp_type}: {identifier}")
        return True
    
    @staticmethod
    def verify_otp(identifier, otp_provided, otp_type='email'):
        """
        Verify OTP provided by user
        
        Args:
            identifier: email or phone_number
            otp_provided: OTP entered by user
            otp_type: 'email' or 'phone'
        
        Returns: dict with keys:
            - success (bool): OTP is valid
            - message (str): Status message
            - attempts_remaining (int): Remaining attempts
        """
        cache_key = f"otp:{otp_type}:{identifier}"
        attempts_key = f"otp_attempts:{otp_type}:{identifier}"
        
        # Get stored OTP
        stored_otp = cache.get(cache_key)
        
        if not stored_otp:
            return {
                'success': False,
                'message': 'OTP has expired. Please request a new one.',
                'attempts_remaining': 0
            }
        
        # Get attempts
        attempts = cache.get(attempts_key, 0)
        
        if attempts >= OTPService.MAX_OTP_ATTEMPTS:
            # Clear OTP on max attempts
            cache.delete(cache_key)
            cache.delete(attempts_key)
            return {
                'success': False,
                'message': f'Maximum OTP attempts ({OTPService.MAX_OTP_ATTEMPTS}) exceeded. Please request a new OTP.',
                'attempts_remaining': 0
            }
        
        # Check OTP
        if str(otp_provided) == str(stored_otp):
            # OTP is correct, clear it
            cache.delete(cache_key)
            cache.delete(attempts_key)
            logger.info(f"OTP verified successfully for {identifier}")
            return {
                'success': True,
                'message': 'OTP verified successfully.',
                'attempts_remaining': OTPService.MAX_OTP_ATTEMPTS
            }
        else:
            # OTP is incorrect, increment attempts
            attempts += 1
            cache.set(attempts_key, attempts, OTPService.OTP_CACHE_TIMEOUT)
            attempts_remaining = OTPService.MAX_OTP_ATTEMPTS - attempts
            
            logger.warning(f"Invalid OTP attempt for {identifier}. Attempts: {attempts}/{OTPService.MAX_OTP_ATTEMPTS}")
            return {
                'success': False,
                'message': f'Invalid OTP. Please try again.',
                'attempts_remaining': attempts_remaining
            }
    
    @staticmethod
    def is_otp_valid(identifier, otp_type='email'):
        """
        Check if OTP exists and is still valid (not expired)
        
        Returns: bool
        """
        cache_key = f"otp:{otp_type}:{identifier}"
        return cache.get(cache_key) is not None
    
    @staticmethod
    def clear_otp(identifier, otp_type='email'):
        """
        Clear OTP from cache (used after successful verification)
        """
        cache_key = f"otp:{otp_type}:{identifier}"
        attempts_key = f"otp_attempts:{otp_type}:{identifier}"
        cache.delete(cache_key)
        cache.delete(attempts_key)
        logger.info(f"OTP cleared for {otp_type}: {identifier}")
