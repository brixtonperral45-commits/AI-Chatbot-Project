from django.core.management.base import BaseCommand
from accounts.models import ApplicationSettings


class Command(BaseCommand):
    help = 'Initialize application settings'

    def handle(self, *args, **options):
        # Create or get the default application settings
        settings, created = ApplicationSettings.objects.get_or_create(
            pk=1,  # Use pk=1 to ensure only one instance
            defaults={
                'site_name': 'PCDS Chatbot',
                'site_status': 'active',
                'chatbot_model': 'llama2',
                'max_context_length': 2048,
                'temperature': 0.7,
                'enable_rate_limiting': True,
                'messages_per_hour': 100,
                'require_email_verification': True,
                'enable_two_factor_auth': False,
                'session_timeout_minutes': 30,
            }
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(
                    'Application settings initialized successfully!'
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    'Application settings already exist'
                )
            )
