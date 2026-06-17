import os
import django
import json
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from faq.models import FAQ, Category

# Get all categories
categories = Category.objects.all()
print("CATEGORIES:")
for cat in categories:
    print(f"  - {cat.name} (ID: {cat.id})")

print("\n" + "="*120)
print("\nFAQ DETAILS:")
print("="*120)

faqs = FAQ.objects.all().select_related('category').order_by('category', 'question')
for faq in faqs:
    print(f"\nID: {faq.id}")
    print(f"Category: {faq.category.name if faq.category else 'None'}")
    print(f"Question: {faq.question}")
    print(f"Answer: {faq.answer}")
    print(f"Keywords: {faq.keywords}")
    print(f"Difficulty: {faq.difficulty_level}")
    print(f"Views: {faq.views_count}, Helpful: {faq.helpful_count}, Not Helpful: {faq.not_helpful_count}")
    print(f"Featured: {faq.is_featured}, Active: {faq.is_active}")
    print("-"*120)
