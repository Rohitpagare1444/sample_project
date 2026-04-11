from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from users.models import User
from facilities.models import Facility, SportType
import uuid


class FacilityReview(models.Model):
    """
    Reviews and ratings for facilities
    Can be facility-wide or sport-specific
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='reviews')
    booking = models.ForeignKey(
        'bookings.Booking',
        on_delete=models.SET_NULL,
        related_name="reviews_for_booking",
        null=True,
        blank=True
    )
    sport_type = models.ForeignKey(
        SportType,
        on_delete=models.SET_NULL,
        related_name='sport_reviews',
        null=True,
        blank=True,
        help_text="Sports category for the review. Leave empty for facility-wide review."
    )
    reviewer = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='facility_reviews', null=True)
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    review_text = models.TextField()
    helpful_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'reviews_facility_review'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['facility']),
            models.Index(fields=['sport_type']),
            models.Index(fields=['reviewer']),
            models.Index(fields=['rating']),
        ]
    
    def __str__(self):
        return f"{self.facility.name} - {self.rating}★ by {self.reviewer.username if self.reviewer else 'Unknown'}"
