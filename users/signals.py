from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta
from .models import User, UserPreferences, UserBookingStats


@receiver(post_save, sender=User)
def create_user_preferences(sender, instance, created, **kwargs):
    """
    Signal to create UserPreferences when User is created
    """
    if created:
        UserPreferences.objects.get_or_create(user=instance)
