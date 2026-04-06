#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from faq.models import FAQ

# Get all FAQs
faqs = FAQ.objects.all()
print("Available FAQs in the system:\n")
print("=" * 80)

if not faqs.exists():
    print("No FAQs found in the database. Load sample data first!")
else:
    for i, faq in enumerate(faqs, 1):
        print(f"\n{i}. FAQ Question:")
        print(f"   Q: {faq.question}")
        print(f"\n   A: {faq.answer[:150]}...")
        print(f"   Category: {faq.category.name if faq.category else 'Uncategorized'}")
        print("-" * 80)

print(f"\nTotal FAQs: {faqs.count()}")
