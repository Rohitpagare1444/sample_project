from django.apps import AppConfig


class UsersConfig(AppConfig):
    name = 'users'
    verbose_name = 'Users'

    def ready(self):
        """Import signals when app is ready"""
        import users.signals  # noqa
