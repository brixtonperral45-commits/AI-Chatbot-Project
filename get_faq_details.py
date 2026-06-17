#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from faq.models import FAQ, Category

print("\n" + "="*120)
print("CATEGORIES IN DATABASE")
print("="*120)
for cat in Category.objects.all():
    print(f"  {cat.id}. {cat.name} - {cat.faqs.count()} FAQs")

print("\n" + "="*120)
print("ALL FAQS IN DATABASE")
print("="*120)

faqs = FAQ.objects.all().select_related('category').order_by('id')
for i, faq in enumerate(faqs, 1):
    print(f"\n{'='*120}")
    print(f"{i}. Question: {faq.question}")
    print(f"   Category: {faq.category.name if faq.category else 'None'}")
    print(f"   Answer:\n   {faq.answer}")
    print(f"   Keywords: {faq.keywords}")
    print(f"   Difficulty: {faq.difficulty_level}")
    print(f"   Views: {faq.views_count}, Helpful: {faq.helpful_count}, Not Helpful: {faq.not_helpful_count}")
    print(f"   Featured: {faq.is_featured}, Active: {faq.is_active}")

print(f"\n\nTotal: {faqs.count()} FAQs")
