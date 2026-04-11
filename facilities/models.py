from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from users.models import User
import uuid


class SportType(models.Model):
    """
    Different sports available (Tennis, Basketball, Badminton, etc.)
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    icon = models.ImageField(upload_to='sport_icons/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'facilities_sport_type'
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
        ]
    
    def __str__(self):
        return self.name


class Facility(models.Model):
    """
    Main facility model - represents a sports complex/venue
    """
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('MAINTENANCE', 'Maintenance'),
        ('CLOSED', 'Closed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='facilities')
    name = models.CharField(max_length=255)
    description = models.TextField()
    sports_types = models.ManyToManyField(SportType,through="AvailableSportsAtFacility",related_name='facilities')
    
    # Location
    address = models.CharField(max_length=500)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    latitude = models.FloatField(validators=[MinValueValidator(-90), MaxValueValidator(90)])
    longitude = models.FloatField(validators=[MinValueValidator(-180), MaxValueValidator(180)])
    location_link = models.CharField(max_length=500, blank=True, null=True)
    
    # Pricing
    avg_pricing= models.DecimalField(max_digits=10, decimal_places=2)
    
    # Rating
    total_ratings = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)]
    )
    total_reviews = models.IntegerField(default=0)
    total_bookings = models.IntegerField(default=0)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    is_verified = models.BooleanField(default=False)
    
    # Operating hours
    opening_time = models.TimeField(default='00:00')
    closing_time = models.TimeField(default='24:00')
    max_advance_booking_days = models.IntegerField(default=30)
    
    # Contact
    contact_phone1 = models.CharField(max_length=20)
    contact_phone2 = models.CharField(max_length=20,null=True)
    contact_email = models.EmailField()
    
    # Capacity
    max_concurrent_bookings = models.IntegerField(default=1)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'sports_facility'
        ordering = ['-total_ratings', '-created_at']
        indexes = [
            models.Index(fields=['owner']),
            models.Index(fields=['city']),
            models.Index(fields=['status']),
            models.Index(fields=['total_ratings']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.city}"
    
    def average_rating(self):
        """Calculate average rating"""
        if self.total_reviews == 0:
            return 0.0
        return self.rating / self.total_reviews


class AvailableSportsAtFacility(models.Model):
    """
    Through model for Facility and SportType M2M relationship.
    Each facility may have multiple sports with different timings, fields, and pricing.
    Renamed to AvailableSportsAtFacility to better reflect available sports at a facility.
    """
    SLOT_DURATION_CHOICES = [
        ('HOURLY', 'Hourly (60 minutes)'),
        ('HALF_HOURLY', 'Half Hourly (30 minutes)'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='sports')
    sport_type = models.ForeignKey(SportType, on_delete=models.CASCADE, related_name='facilities_sports')
    
    # Operating hours for this specific sport
    start_time = models.TimeField(help_text="Opening time for this sport")
    close_time = models.TimeField(help_text="Closing time for this sport")
    
    # Available fields/courts for this sport
    available_fields = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Number of available playing fields/courts for this sport"
    )
    
    # Slot configuration
    slot_duration = models.CharField(
        max_length=20,
        choices=SLOT_DURATION_CHOICES,
        default='HOURLY',
        help_text="Duration of booking slots (Hourly or Half-Hourly)"
    )
    
    # Pricing
    price_per_session = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Price for each session/slot of this sport"
    )
    
    # Rating specifically for this sport
    total_rating = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)],
        help_text="Cumulative rating for this sport at facility"
    )
    total_sport_reviews = models.IntegerField(default=0)
    
    # Status
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'facilities_available_sports_at_facility'
        unique_together = ['facility', 'sport_type']
        ordering = ['sport_type__name']
        indexes = [
            models.Index(fields=['facility']),
            models.Index(fields=['sport_type']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.facility.name} - {self.sport_type.name}"
    
    def average_sport_rating(self):
        """Calculate average rating for this sport at this facility"""
        if self.total_sport_reviews == 0:
            return 0.0
        return self.total_rating / self.total_sport_reviews


class FacilityAmenity(models.Model):
    """
    Amenities offered at facility (Parking, WiFi, etc.)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='amenities')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(
        upload_to='amenity_images/',
        blank=True,
        null=True,
        help_text="Image of the amenity"
    )
    is_available = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'facilities_amenity'
        unique_together = ['facility', 'name']
        ordering = ['name']
    
    def __str__(self):
        return f"{self.facility.name} - {self.name}"


class FacilityImage(models.Model):
    """
    Images for a facility (gallery)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='facility_images/')
    caption = models.CharField(max_length=255, blank=True, null=True)
    is_primary = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'facilities_image'
        ordering = ['-is_primary', 'uploaded_at']
        indexes = [
            models.Index(fields=['facility']),
        ]
    
    def __str__(self):
        return f"{self.facility.name} - Image"

class DocumentType(models.Model):
    """
    Document types for facility verification
    Separate table for better management and extensibility
    """
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(
        max_length=50,
        unique=True,
        help_text="Document type name (e.g., BUSINESS_LICENSE, REGISTRATION_CERTIFICATE, etc.)"
    )
    display_name = models.CharField(
        max_length=100,
        help_text="Human-readable display name for the document type"
    )
    description = models.TextField(blank=True, null=True)
    is_required = models.BooleanField(
        default=False,
        help_text="Whether this document type is required for facility verification"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'facilities_document_type'
        ordering = ['display_name']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.display_name

class FacilityDocument(models.Model):
    """
    Important documents for facility verification (License, Registration Certificate, etc.)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='documents')
    document_type = models.ForeignKey(
        DocumentType,
        on_delete=models.PROTECT,
        related_name='facility_documents',
        help_text="Type of document being uploaded"
    )
    document = models.FileField(
        upload_to='facility_documents/',
        help_text="Upload document file (PDF, Image, etc.)"
    )
    description = models.TextField(blank=True, null=True)
    is_verified = models.BooleanField(
        default=False,
        help_text="Whether the document has been verified by admin"
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(blank=True, null=True, help_text="When the document was verified")
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_facility_documents',
        help_text="Admin who verified the document"
    )
    
    class Meta:
        db_table = 'facilities_document'
        ordering = ['-uploaded_at']
        indexes = [
            models.Index(fields=['facility']),
            models.Index(fields=['document_type']),
            models.Index(fields=['is_verified']),
        ]
    
    def __str__(self):
        return f"{self.facility.name} - {self.document_type.display_name}"


class FacilityTimeSlotStatus(models.Model):
    """
    Status options for facility time slots
    Separate table for status management and reusability
    """
    # id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        max_length=50,
        unique=True,
        help_text="Status name (e.g., AVAILABLE, BOOKED, RESERVED, MAINTENANCE, UNAVAILABLE)"
    )
    # description = models.TextField(blank=True, null=True)
    # is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'facilities_timeslot_status'
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
            # models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.name


class FacilityTimeSlot(models.Model):
    """
    Time slots available for booking at a facility for specific sports
    Each slot is associated with a specific sport at a facility via AvailableSportsAtFacility
    Status is stored in separate table for better management and flexibility
    """
    # id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='time_slots')
    sports_at_facility = models.ForeignKey(
        AvailableSportsAtFacility,
        on_delete=models.CASCADE,
        related_name='time_slots',
        help_text="The sport type and associated facility this slot is for"
    )
    
    # Slot timing
    date = models.DateField(db_index=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    
    # Status as FK to separate table
    status = models.ForeignKey(
        FacilityTimeSlotStatus,
        on_delete=models.PROTECT,
        related_name='time_slots',
        help_text="Current status of this time slot"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'facilities_timeslot'
        unique_together = ['facility', 'sports_at_facility', 'date', 'start_time', 'end_time']
        ordering = ['date', 'start_time']
        indexes = [
            models.Index(fields=['facility', 'date']),
            models.Index(fields=['status']),
            models.Index(fields=['facility', 'status']),
            models.Index(fields=['sports_at_facility', 'date']),
        ]
    
    def __str__(self):
        sport_name = self.sports_at_facility.sport_type.name if self.sports_at_facility else "Unknown"
        return f"{self.facility.name} - {sport_name} - {self.date} {self.start_time}-{self.end_time}"
    
    @property
    def is_available(self):
        """Check if slot is available for booking"""
        return self.status.name == 'AVAILABLE'
    
    def is_in_past(self):
        """Check if slot is in the past"""
        from datetime import datetime
        slot_datetime = datetime.combine(self.date, self.end_time)
        return slot_datetime < datetime.now()
    
    def can_be_cancelled(self, hours_before=2):
        """Check if slot can still be cancelled (must be minimum hours before)"""
        from datetime import datetime, timedelta
        slot_datetime = datetime.combine(self.date, self.start_time)
        return slot_datetime > datetime.now() + timedelta(hours=hours_before)
