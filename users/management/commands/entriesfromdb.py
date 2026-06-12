"""
Management command to display database entries
"""

from django.core.management.base import BaseCommand
from users.models import Role,User


class Command(BaseCommand):
    help = 'fetch entries from database tables'
    
    def handle(self, *args, **options):
        # roles=Role.objects.all()
        # for role in roles:
        #     self.stdout.write(
        #             self.style.SUCCESS(f'✓ Created role: {role.name}')
        #         )
        # self.stdout.write(
        #             self.style.SUCCESS(f'✓ user_default_manager: {User._default_manager}'))
        ...