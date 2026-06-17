import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "your_project.settings")
django.setup()

from django.apps import apps

# Try to find FAQ model
try:
    from faq.models import FAQ
    print("=" * 80)
    print("QUERYING ALL FAQs FROM DATABASE")
    print("=" * 80)
    
    faqs = FAQ.objects.all()
    
    if faqs.exists():
        print(f"\nTotal FAQs found: {faqs.count()}\n")
        
        for idx, faq in enumerate(faqs, 1):
            print(f"FAQ #{idx}")
            print("-" * 80)
            
            # Display all fields
            if hasattr(faq, 'question'):
                print(f"Question: {faq.question}")
            if hasattr(faq, 'answer'):
                print(f"Answer: {faq.answer}")
            if hasattr(faq, 'category'):
                print(f"Category: {faq.category}")
            if hasattr(faq, 'keywords'):
                print(f"Keywords: {faq.keywords}")
            if hasattr(faq, 'id'):
                print(f"ID: {faq.id}")
            if hasattr(faq, 'created_at'):
                print(f"Created: {faq.created_at}")
            if hasattr(faq, 'updated_at'):
                print(f"Updated: {faq.updated_at}")
            
            print()
    else:
        print("No FAQs found in the database.")
        
except ImportError as e:
    print(f"Error importing FAQ model: {e}")
    print("\nTrying to find available models...")
    from django.apps import apps
    for model in apps.get_models():
        if 'faq' in model.__name__.lower():
            print(f"Found model: {model.__name__} in app {model._meta.app_label}")
