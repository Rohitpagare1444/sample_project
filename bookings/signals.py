# Bookings app signals
from django.apps import apps
from django.dispatch import receiver
from django.db.models.signals import post_save
from users.models import UserBookingStats
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender='bookings.Booking')
def trigger_user_booking_stats_on_first_booking(sender, instance, created, **kwargs):
    """
    Create UserBookingStats when user makes their first booking
    
    This signal creates a UserBookingStats record on the user's first booking,
    tracking their booking history and statistics.
    """
    if created:
        UserBookingStats.objects.get_or_create(user=instance.user)


@receiver(post_save, sender='bookings.Booking')
def update_timeslot_on_booking_created(sender, instance, created, **kwargs):
    """
    Signal to update FacilityTimeSlot status to BOOKED when a booking is created.
    
    When a booking is confirmed for a specific date, start_time, and end_time,
    the corresponding FacilityTimeSlot is automatically marked as BOOKED.
    
    This ensures that:
    - Only one booking per time slot can exist
    - Slot status reflects actual booking state
    - Frontend can query slot availability in real-time
    """
    if created:
        try:
            from facilities.models import FacilityTimeSlot, FacilityTimeSlotStatus
            
            # Get or create the BOOKED status
            booked_status, _ = FacilityTimeSlotStatus.objects.get_or_create(
                name='BOOKED',
                defaults={'description': 'Time slot is booked'}
            )
            
            # Find the corresponding FacilityTimeSlot
            time_slot = FacilityTimeSlot.objects.get(
                facility=instance.facility,
                sports_at_facility=instance.selectedsport,
                date=instance.date,
                start_time=instance.start_time,
                end_time=instance.end_time
            )
            
            # Update the status to BOOKED
            time_slot.status = booked_status
            time_slot.save(update_fields=['status', 'updated_at'])
            
            logger.info(
                f"FacilityTimeSlot updated to BOOKED for booking {instance.booking_reference}"
            )
            
        except Exception as e:
            logger.error(
                f"Error updating FacilityTimeSlot for booking {instance.booking_reference}: {str(e)}"
            )


@receiver(post_save, sender='bookings.BookingCancellation')
def update_timeslot_on_booking_cancellation(sender, instance, created, **kwargs):
    """
    Signal to update FacilityTimeSlot status back to AVAILABLE when a booking is cancelled.
    
    When a booking cancellation is created, the corresponding FacilityTimeSlot 
    is automatically marked as AVAILABLE again so it can be booked by other users.
    
    This ensures:
    - Cancelled time slots become available for new bookings
    - Slot status accurately reflects cancellation
    - No manual updates needed to FacilityTimeSlot
    """
    if created:
        try:
            from facilities.models import FacilityTimeSlot, FacilityTimeSlotStatus
            
            booking = instance.booking
            
            # Get or create the AVAILABLE status
            available_status, _ = FacilityTimeSlotStatus.objects.get_or_create(
                name='AVAILABLE',
                defaults={'description': 'Time slot is available for booking'}
            )
            
            # Find the corresponding FacilityTimeSlot
            time_slot = FacilityTimeSlot.objects.get(
                facility=booking.facility,
                sports_at_facility=booking.selectedsport,
                date=booking.date,
                start_time=booking.start_time,
                end_time=booking.end_time
            )
            
            # Update the status back to AVAILABLE
            time_slot.status = available_status
            time_slot.save(update_fields=['status', 'updated_at'])
            
            logger.info(
                f"FacilityTimeSlot updated to AVAILABLE after cancellation of booking {booking.booking_reference}"
            )
            
        except Exception as e:
            logger.error(
                f"Error updating FacilityTimeSlot during cancellation: {str(e)}"
            )