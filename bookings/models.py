from django.db import models
from users.models import User
from facilities.models import Facility, FacilityTimeSlot, AvailableSportsAtFacility
import uuid
import random
import string


class BookingStatus(models.Model):
    """
    Status options for bookings and refunds
    Separate table for centralized status management
    """
    CATEGORY_CHOICES = [
        ('BOOKING', 'Booking Status'),
        ('REFUND', 'Refund Status'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        max_length=50,
        unique=True,
        help_text="Status name (e.g., PENDING, CONFIRMED, PAID, PENDING_REFUND, REFUNDED, FAILED_REFUND)"
    )
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        help_text="Category of status: Booking or Refund"
    )
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'booking_statuses'
        ordering = ['category', 'name']
        unique_together = ['name', 'category']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['category']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


class Booking(models.Model):
    """
    Main booking model - represents a user's booking of a time slot
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='bookings')
    facility = models.ForeignKey(Facility, on_delete=models.SET_NULL, null=True, related_name='bookings')
    selectedsport = models.ForeignKey(AvailableSportsAtFacility, on_delete=models.SET_NULL, null=True, related_name='bookings')
    
    # Booking details
    booking_reference = models.CharField(max_length=20, unique=True)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    
    # Status - FK to separate status table
    status = models.ForeignKey(
        BookingStatus,
        on_delete=models.PROTECT,
        related_name='bookings',
        limit_choices_to={'category': 'BOOKING'},
        help_text="Current booking status"
    )
    
    # Cancellation flag
    is_cancelled = models.BooleanField(default=False)
    
    # Pricing
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(default=1)
    base_amount = models.DecimalField(max_digits=10, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=255, blank=True, null=True)
    # currency = models.CharField(max_length=3, default='INR')
    
    # Participants
    number_of_participants = models.IntegerField(default=1)
    participant_names = models.JSONField(default=list, blank=True)
    
    # Special requests
    special_requests = models.TextField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'Booking'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['facility']),
            models.Index(fields=['status']),
            models.Index(fields=['start_time']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.booking_reference} - {self.user.email} @ {self.facility.name}"
    
    def save(self, *args, **kwargs):
        """Generate booking reference if not exists"""
        if not self.booking_reference:
            self.booking_reference = self.generate_reference()
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_reference():
        """Generate unique booking reference"""
        return f"BOOK{uuid.uuid4().hex[:12].upper()}"
    
    @property
    def is_upcoming(self):
        """Check if booking is in future"""
        from datetime import datetime
        return self.start_time > datetime.now().time()
    
    @property
    def is_past(self):
        """Check if booking is in past"""
        from datetime import datetime
        return self.end_time < datetime.now().time()
    
    def can_be_cancelled(self, hours_before=2):
        """Check if booking can still be cancelled"""
        from datetime import datetime, timedelta
        return self.start_time > (datetime.now() + timedelta(hours=hours_before)).time()


class BookingCancellation(models.Model):
    """
    Track cancellation details for cancelled bookings
    Consolidates all cancellation-related information in a separate model
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    booking = models.OneToOneField(
        Booking,
        on_delete=models.SET_NULL,
        related_name='cancellation',
        help_text="The booking that was cancelled",null=True
    )
    
    # Cancellation details
    reason = models.TextField(help_text="Reason for cancellation")
    cancelled_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='cancelled_bookings_made',
        help_text="User who initiated the cancellation"
    )
    cancelled_at = models.DateTimeField(auto_now_add=True)
    
    # Refund information
    refund_status = models.ForeignKey(
        BookingStatus,
        on_delete=models.PROTECT,
        related_name='cancellations_with_refund_status',
        limit_choices_to={'category': 'REFUND'},
        help_text="Current refund status"
    )
    refund_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Amount to be refunded"
    )
    refund_initiated_at = models.DateTimeField(null=True, blank=True)
    refund_completed_at = models.DateTimeField(null=True, blank=True)
    refund_transaction_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Refund gateway transaction ID"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'bookings_cancellation'
        ordering = ['-cancelled_at']
        indexes = [
            models.Index(fields=['booking']),
            models.Index(fields=['refund_status']),
            models.Index(fields=['cancelled_at']),
        ]
    
    def __str__(self):
        return f"Cancellation of {self.booking.booking_reference}"


class Payment(models.Model):
    """
    Payment details for bookings
    """
    PAYMENT_METHODS = [
        ('CREDIT_CARD', 'Credit Card'),
        ('DEBIT_CARD', 'Debit Card'),
        ('UPI', 'UPI'),
        ('WALLET', 'Wallet'),
        ('BANK_TRANSFER', 'Bank Transfer'),
    ]
    
    STATUS_CHOICES = [
        ('INITIATED', 'Initiated'),
        ('PROCESSING', 'Processing'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
        ('REFUNDED', 'Refunded'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='INITIATED')
    
    # Payment gateway details
    # gateway_transaction_id = models.CharField(max_length=255, unique=True)
    gateway_transaction_id = models.CharField(
    max_length=255, 
    unique=True,
    null=True,
    blank=True
)
    gateway_response = models.JSONField(null=True, blank=True)
    
    # Amount
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    
    # Additional charges
    platform_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    convenience_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Timestamps
    initiated_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    failed_at = models.DateTimeField(null=True, blank=True)
    failure_reason = models.TextField(blank=True, null=True)
    
    # Idempotency
    idempotency_key = models.CharField(max_length=255, unique=True,null=True)
    
    class Meta:
        db_table = 'bookings_payment'
        ordering = ['-initiated_at']
        indexes = [
            models.Index(fields=['booking']),
            models.Index(fields=['status']),
            models.Index(fields=['gateway_transaction_id']),
        ]
    
    def __str__(self):
        return f"Payment {self.id} for {self.booking.booking_reference}"
