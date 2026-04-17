from django.core.management.base import BaseCommand
from ai_module.ollama_client import OllamaClient

class Command(BaseCommand):
    help = 'Test AI response for fee information'

    def handle(self, *args, **options):
        self.stdout.write('Testing AI response for fee information...')

        client = OllamaClient(use_rag=False)
        response = client.generate_response("What is the registration fee?")

        self.stdout.write(f"Success: {response['success']}")
        self.stdout.write(f"Response: {response['response']}")
        self.stdout.write(f"Model: {response['model']}")
        self.stdout.write(f"Duration: {response['total_duration']} ns")