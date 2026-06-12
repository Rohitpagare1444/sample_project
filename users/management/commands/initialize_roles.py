"""
Management command to initialize roles
Run after first migration: python manage.py initialize_roles
"""

from django.core.management.base import BaseCommand
from users.models import Role


class Command(BaseCommand):
    help = 'Initialize default roles for the application'
    
    def handle(self, *args, **options):
        """Create default roles if they don't exist"""
        
        roles_data = [
            {
                'name': 'ADMIN',
                'description': 'Administrator with full access to all features',
                'permissions': [
                    'create_facility', 'edit_facility', 'delete_facility',
                    'view_bookings', 'manage_users', 'view_analytics'
                ]
            },
            {
                'name': 'FACILITY_OWNER',
                'description': 'Facility owner who manages their sports venue',
                'permissions': [
                    'create_facility', 'edit_facility', 'delete_facility',
                    'view_own_bookings', 'manage_timeslots', 'view_own_analytics'
                ]
            },
            {
                'name': 'USER',
                'description': 'Regular user who books facilities',
                'permissions': [
                    'view_facilities', 'create_booking', 'cancel_booking',
                    'rate_facility', 'view_own_bookings'
                ]
            },
        ]
        
        created_count = 0
        for role_data in roles_data:
            role, created = Role.objects.get_or_create(
                name=role_data['name'].lower(),
                defaults={
                    'description': role_data['description'],
                    'permissions': role_data['permissions'],
                }
            )
            
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created role: {role.name}')
                )
                created_count += 1
            else:
                self.stdout.write(f'○ Role already exists: {role.name}')
        
        self.stdout.write(
            self.style.SUCCESS(f'\n✓ Successfully initialized {created_count} new roles')
        )
