from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import NotificationSettings


class Command(BaseCommand):
    help = 'Create missing NotificationSettings for existing users'

    def handle(self, *args, **options):
        users_without_settings = []
        
        for user in User.objects.all():
            # Create notification settings if it doesn't exist
            settings, created = NotificationSettings.objects.get_or_create(user=user)
            if created:
                users_without_settings.append(user.username)
        
        if users_without_settings:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Created NotificationSettings for {len(users_without_settings)} user(s): {", ".join(users_without_settings)}'
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    'All users already have NotificationSettings'
                )
            )
