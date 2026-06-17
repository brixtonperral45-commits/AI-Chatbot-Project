#!/usr/bin/env python
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from faq.models import Category, FAQ

def populate():
    # Categories
    cats = {}
    cat_data = [
        ('Admission', 'admission', 'fa-user-plus', 1),
        ('Academics', 'academics', 'fa-graduation-cap', 2),
        ('Enrollment', 'enrollment', 'fa-file-alt', 3),
        ('Tuition & Fees', 'tuition', 'fa-money-bill', 4),
        ('Contact', 'contact', 'fa-phone', 5),
    ]
    
    for name, slug, icon, order in cat_data:
        cat, created = Category.objects.get_or_create(
            slug=slug,
            defaults={'name': name, 'icon': icon, 'order': order}
        )
        if not created:
            cat.name = name
            cat.icon = icon
            cat.order = order
            cat.save()
        cats[name] = cat
        print(f"{'Created' if created else 'Updated'} category: {name}")
    
    # FAQs from PCDS website
    faqs = [
        ('Admission', 'What are admission requirements for new students?', 'Form 138 (High School Report Card), Certificate of Good Moral Character, 2 Recent Passport Size Photos, Photocopy of PSA Birth Certificate, Photocopy of Marriage Contract (for Married Female enrollees), other requirements per MORPHE/CHED/TESDA.', 'admission,requirements,new student', True),
        ('Admission', 'What are requirements for transferees?', 'Certificate of Transfer (Honorable Dismissal), Transcript of Records, Certificate of Good Moral Character, 2 Recent Passport Size Photos, Photocopy of PSA Birth Certificate, Photocopy of Marriage Contract (for Married Female enrollees).', 'transferee,transfer,requirements', True),
        ('Academics', 'What programs does PCDS offer?', 'BS Criminology, BS Hospitality Management, BS Information Technology, BS Nursing, BS Radiologic Technology, Diploma in Hotel and Restaurant Technology.', 'programs,courses,offered', True),
        ('Academics', 'What are PCDS core values?', 'SPIRIT: Service, Patriotism, Integrity, Respect, Innovation, Transcendence.', 'core values,spirit,values', True),
        ('Academics', 'What is PCDS vision?', 'A leading educational institution in Southern Philippines maximizing human potentials.', 'vision,educational institution', True),
        ('Academics', 'What is PCDS mission?', 'Educational excellence through research, instruction, and community extension accessible to all and responsive to global trends.', 'mission,educational excellence', True),
        ('Academics', 'What are PCDS goals?', 'Produce globally competent graduates, implement researches, provide conducive learning environment, establish partnerships, instill moral values.', 'goals,competent graduates,research', True),
        ('Enrollment', 'When is enrollment period?', 'Announced by Registrar. Regular enrollment before semester start. Late enrollment allowed with fee.', 'enrollment,schedule,when', True),
        ('Enrollment', 'Is late enrollment allowed?', 'Yes, within late enrollment period with a late enrollment fee.', 'late enrollment,late', True),
        ('Enrollment', 'What is enrollment procedure?', 'Get pre-enrollment form from Registrar, Program Head validation, submit with requirements, pay at Cashier, return for enrolled stamp, proceed to encoder.', 'enrollment procedure,process', True),
        ('Tuition & Fees', 'How can I pay tuition fees?', 'Pay at Cashier\'s Office via cash, bank transfer, or approved methods.', 'payment,pay,tuition,fees', True),
        ('Contact', 'How can I contact PCDS?', 'Phone: (082) 553 1662, Email: digospcds@pcds.edu.ph', 'contact,phone,email', True),
        ('Contact', 'What is the student portal?', 'Student Portal is available at https://student-portal.pcds.edu.ph/', 'student portal,portal', False),
        ('Contact', 'Where is PCDS located?', 'PCDS is located in Digos City, Davao del Sur, Philippines.', 'location,address,digos city', False),
    ]
    
    for cat_name, question, answer, keywords, featured in faqs:
        FAQ.objects.get_or_create(
            question=question,
            defaults={
                'category': cats[cat_name],
                'answer': answer,
                'keywords': keywords,
                'is_featured': featured,
                'is_active': True
            }
        )
        print(f"Added: {question[:50]}...")

if __name__ == '__main__':
    populate()
    print("FAQs populated successfully!")
