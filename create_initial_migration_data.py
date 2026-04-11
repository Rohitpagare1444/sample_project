"""
Script: create_initial_migration_data.py
Purpose: Create required model records after migrations

Usage: python manage.py shell < create_initial_migration_data.py
OR manually run commands in: python manage.py shell
"""

from django.core.management import execute_from_command_line
from users.models import Role
from bookings.models import BookingStatus
from facilities.models import FacilityTimeSlotStatus

def create_roles():
    """Create initial roles required for User model"""
    print("\n📝 Creating Roles...")
    
    roles_data = [
        {
            'name': 'ADMIN',
            'description': 'System Administrator with full access',
            'permissions': ['all']
        },
        {
            'name': 'FACILITY_OWNER',
            'description': 'Facility Owner - manages facility bookings and operations',
            'permissions': ['manage_facility', 'view_bookings', 'manage_pricing', 'view_analytics']
        },
        {
            'name': 'USER',
            'description': 'Regular User - can book slots and leave reviews',
            'permissions': ['book_slots', 'cancel_booking', 'give_reviews', 'view_history']
        },
    ]
    
    for role_data in roles_data:
        role, created = Role.objects.get_or_create(
            name=role_data['name'],
            defaults={
                'description': role_data['description'],
                'permissions': role_data['permissions'],
                'is_active': True
            }
        )
        if created:
            print(f"  ✅ {role.name} - Created")
        else:
            print(f"  ⏭️  {role.name} - Already exists")
    
    return Role.objects.count()


def create_booking_statuses():
    """Create booking and refund statuses required for Booking/BookingCancellation models"""
    print("\n📝 Creating BookingStatus Records...")
    
    # Booking statuses
    booking_statuses = [
        {
            'name': 'PENDING',
            'category': 'BOOKING',
            'description': 'Booking pending confirmation'
        },
        {
            'name': 'CONFIRMED',
            'category': 'BOOKING',
            'description': 'Booking confirmed by user'
        },
        {
            'name': 'PAID',
            'category': 'BOOKING',
            'description': 'Payment received for booking'
        },
        {
            'name': 'COMPLETED',
            'category': 'BOOKING',
            'description': 'Booking completed successfully'
        },
        {
            'name': 'NO_SHOW',
            'category': 'BOOKING',
            'description': 'User did not show up for booking'
        },
    ]
    
    # Refund statuses
    refund_statuses = [
        {
            'name': 'PENDING_REFUND',
            'category': 'REFUND',
            'description': 'Refund pending initiation'
        },
        {
            'name': 'REFUND_INITIATED',
            'category': 'REFUND',
            'description': 'Refund initiated with payment gateway'
        },
        {
            'name': 'REFUNDED',
            'category': 'REFUND',
            'description': 'Refund completed successfully'
        },
        {
            'name': 'FAILED_REFUND',
            'category': 'REFUND',
            'description': 'Refund failed - will retry'
        },
    ]
    
    all_statuses = booking_statuses + refund_statuses
    count = 0
    
    for status_data in all_statuses:
        status, created = BookingStatus.objects.get_or_create(
            name=status_data['name'],
            defaults={
                'category': status_data['category'],
                'description': status_data['description'],
                'is_active': True
            }
        )
        if created:
            print(f"  ✅ {status.name} ({status.get_category_display()}) - Created")
            count += 1
        else:
            print(f"  ⏭️  {status.name} ({status.get_category_display()}) - Already exists")
    
    return BookingStatus.objects.count(), len(all_statuses)


def create_timeslot_statuses():
    """Create facility time slot statuses required for FacilityTimeSlot model"""
    print("\n📝 Creating FacilityTimeSlotStatus Records...")
    
    slot_statuses = [
        {
            'name': 'AVAILABLE',
            'description': 'Time slot is available for booking'
        },
        {
            'name': 'BOOKED',
            'description': 'Time slot is booked'
        },
        {
            'name': 'RESERVED',
            'description': 'Time slot is reserved (not for general booking)'
        },
        {
            'name': 'MAINTENANCE',
            'description': 'Facility is under maintenance during this slot'
        },
        {
            'name': 'UNAVAILABLE',
            'description': 'Time slot is unavailable for other reasons'
        },
    ]
    
    count = 0
    for status_data in slot_statuses:
        status, created = FacilityTimeSlotStatus.objects.get_or_create(
            name=status_data['name'],
            defaults={
                'description': status_data['description'],
                'is_active': True
            }
        )
        if created:
            print(f"  ✅ {status.name} - Created")
            count += 1
        else:
            print(f"  ⏭️  {status.name} - Already exists")
    
    return FacilityTimeSlotStatus.objects.count(), len(slot_statuses)


def verify_data():
    """Verify all required data has been created"""
    print("\n✅ Verification Results:")
    print(f"  - Roles: {Role.objects.count()} (expected: 3)")
    print(f"  - BookingStatus (BOOKING): {BookingStatus.objects.filter(category='BOOKING').count()} (expected: 5)")
    print(f"  - BookingStatus (REFUND): {BookingStatus.objects.filter(category='REFUND').count()} (expected: 4)")
    print(f"  - FacilityTimeSlotStatus: {FacilityTimeSlotStatus.objects.count()} (expected: 5)")
    
    role_count = Role.objects.count()
    status_count = BookingStatus.objects.count()
    slot_count = FacilityTimeSlotStatus.objects.count()
    
    if role_count >= 3 and status_count >= 9 and slot_count >= 5:
        print("\n🎉 All required records created successfully!")
        return True
    else:
        print("\n⚠️  Some records are missing!")
        return False


def main():
    """Main execution function"""
    print("="*60)
    print("🚀 Creating Initial Migration Data")
    print("="*60)
    
    try:
        role_count = create_roles()
        status_count, expected_status = create_booking_statuses()
        slot_count, expected_slot = create_timeslot_statuses()
        
        print("\n" + "="*60)
        success = verify_data()
        print("="*60)
        
        if success:
            print("\n✨ Migration data setup completed successfully!")
            print("\n📌 Next Steps:")
            print("  1. Create some sports types (optional)")
            print("  2. Create facility records")
            print("  3. Create time slots for facilities")
            print("  4. Test booking workflow")
            return 0
        else:
            print("\n❌ Some records are missing. Please check for errors.")
            return 1
            
    except Exception as e:
        print(f"\n❌ Error creating initial data: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
