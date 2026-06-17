import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from faq.models import FAQ
faqs = FAQ.objects.all().select_related('category')
for faq in faqs:
    print(f"\n{'='*100}")
    print(f"ID: {faq.id} | Category: {faq.category.name}")
    print(f"Question: {faq.question}")
    print(f"\nAnswer:\n{faq.answer}")
    print(f"\nKeywords: {faq.keywords}")
    print(f"Difficulty: {faq.difficulty_level}")
    print(f"Views: {faq.views_count} | Featured: {faq.is_featured} | Active: {faq.is_active}")
