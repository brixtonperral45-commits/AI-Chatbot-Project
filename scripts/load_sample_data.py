#!/usr/bin/env python
"""
Sample Data Loader for PCDS Chatbot
Loads initial data for development and testing
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chatbot.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import UserProfile
from faq.models import Category, FAQ
from ai_module.models import Document, DocumentChunk

def create_superuser():
    """Create superuser if it doesn't exist"""
    if not User.objects.filter(username='admin').exists():
        user = User.objects.create_superuser(
            username='admin',
            email='admin@pcds.edu.ph',
            password='admin123',
            first_name='System',
            last_name='Administrator'
        )
        print(f"Created superuser: {user.username}")
    else:
        print("Superuser already exists")

def create_sample_users():
    """Create sample users for testing"""
    users_data = [
        {
            'username': 'student1',
            'email': 'student1@pcds.edu.ph',
            'password': 'student123',
            'first_name': 'John',
            'last_name': 'Doe',
            'user_type': 'student',
            'student_id': '2024001',
            'grade_level': 'Grade 12',
            'section': 'A'
        },
        {
            'username': 'teacher1',
            'email': 'teacher1@pcds.edu.ph',
            'password': 'teacher123',
            'first_name': 'Jane',
            'last_name': 'Smith',
            'user_type': 'teacher'
        },
        {
            'username': 'staff1',
            'email': 'staff1@pcds.edu.ph',
            'password': 'staff123',
            'first_name': 'Bob',
            'last_name': 'Johnson',
            'user_type': 'staff'
        }
    ]

    for user_data in users_data:
        if not User.objects.filter(username=user_data['username']).exists():
            user = User.objects.create_user(
                username=user_data['username'],
                email=user_data['email'],
                password=user_data['password'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name']
            )

            profile_data = {k: v for k, v in user_data.items() if k not in ['username', 'email', 'password', 'first_name', 'last_name']}
            UserProfile.objects.create(user=user, **profile_data)

            print(f"Created user: {user.username} ({user_data['user_type']})")
        else:
            print(f"User {user_data['username']} already exists")

def create_faq_categories():
    """Create FAQ categories"""
    categories_data = [
        {
            'name': 'Admissions',
            'description': 'Questions about admission requirements and procedures',
            'icon': 'fas fa-user-plus',
            'order': 1
        },
        {
            'name': 'Academics',
            'description': 'Information about courses, curriculum, and academic policies',
            'icon': 'fas fa-graduation-cap',
            'order': 2
        },
        {
            'name': 'Facilities',
            'description': 'Campus facilities, library, laboratories, and resources',
            'icon': 'fas fa-building',
            'order': 3
        },
        {
            'name': 'Student Life',
            'description': 'Extracurricular activities, clubs, and student services',
            'icon': 'fas fa-users',
            'order': 4
        },
        {
            'name': 'Financial',
            'description': 'Tuition fees, scholarships, and financial aid',
            'icon': 'fas fa-money-bill-wave',
            'order': 5
        }
    ]

    for cat_data in categories_data:
        category, created = Category.objects.get_or_create(
            name=cat_data['name'],
            defaults=cat_data
        )
        if created:
            print(f"Created category: {category.name}")
        else:
            print(f"Category {category.name} already exists")

def create_sample_faqs():
    """Create sample FAQs"""
    faqs_data = [
        {
            'category': 'Admissions',
            'question': 'What are the admission requirements for new students?',
            'answer': 'To be admitted to PCDS (Polytechnic College of Davao Del Sur), applicants must submit: High School Report Card, Certificate of Good Moral Character, Birth Certificate, Medical Certificate, and 2x2 ID photos. Entrance examination and interview are also required.',
            'difficulty_level': 'beginner',
            'keywords': 'admission requirements documents entrance exam'
        },
        {
            'category': 'Admissions',
            'question': 'When is the application deadline for enrollment?',
            'answer': 'The application period typically opens in January and closes in May for the upcoming school year. However, applications are accepted on a rolling basis until classes are full. Early application is recommended.',
            'difficulty_level': 'beginner',
            'keywords': 'deadline application period enrollment'
        },
        {
            'category': 'Academics',
            'question': 'What programs does PCDS offer?',
            'answer': 'PCDS offers the following undergraduate programs: Bachelor of Science in Information Technology (BSIT), Bachelor of Science in Nursing (BSN), Bachelor of Science in Radiologic Technology (BSRT), Bachelor of Science in Criminology (BS Criminology), Bachelor of Science in Hospitality Management (BSHM), and Diploma in Hotel and Restaurant Technology (DHRT).',
            'difficulty_level': 'beginner',
            'keywords': 'programs courses degrees curriculum'
        },
        {
            'category': 'Academics',
            'question': 'How many units do I need to graduate?',
            'answer': 'The number of units required varies by program. Most undergraduate programs require 120-150 units for graduation. Your academic advisor can provide specific requirements for your chosen program.',
            'difficulty_level': 'intermediate',
            'keywords': 'units graduation requirements credits'
        },
        {
            'category': 'Facilities',
            'question': 'Does the college have a library?',
            'answer': 'Yes, PCDS (Polytechnic College of Davao Del Sur) has a well-equipped library with extensive collections of books, journals, and digital resources. The library also provides computer access, study areas, and research assistance.',
            'difficulty_level': 'beginner',
            'keywords': 'library resources books journals'
        },
        {
            'category': 'Facilities',
            'question': 'Are there computer laboratories available?',
            'answer': 'Yes, we have multiple computer laboratories equipped with modern computers, high-speed internet, and various software applications. These labs are available for student use during regular school hours.',
            'difficulty_level': 'beginner',
            'keywords': 'computer lab laboratory technology'
        },
        {
            'category': 'Student Life',
            'question': 'What extracurricular activities are available?',
            'answer': 'PCDS (Polytechnic College of Davao Del Sur) offers various clubs and organizations including student government, religious clubs, sports teams, cultural groups, and academic societies. Regular activities include worship services, sports events, and community outreach programs.',
            'difficulty_level': 'beginner',
            'keywords': 'clubs activities organizations sports'
        },
        {
            'category': 'Student Life',
            'question': 'Is there a student council or government?',
            'answer': 'Yes, the Supreme Student Council (SSC) represents student interests and organizes various activities throughout the school year. Students can participate in elections and serve in leadership positions.',
            'difficulty_level': 'intermediate',
            'keywords': 'student council government leadership'
        },
        {
            'category': 'Financial',
            'question': 'What is the tuition fee for undergraduate programs?',
            'answer': 'Estimated tuition for PCDS is around ₱20,000 to ₱30,000 per semester, depending on the program and year level. This is an approximate range and not official. Additional fees (laboratory, miscellaneous, etc.) may apply, so please check with the Finance Office for the current exact rates.',
            'difficulty_level': 'beginner',
            'keywords': 'tuition fees cost payment'
        },
        {
            'category': 'Financial',
            'question': 'Are there scholarships available?',
            'answer': 'Yes, PCDS (Polytechnic College of Davao Del Sur) offers various scholarships including academic scholarships, athletic scholarships, need-based aid, and special program scholarships. Applications are available through the Student Services Office.',
            'difficulty_level': 'beginner',
            'keywords': 'scholarships financial aid grants'
        }
    ]

    for faq_data in faqs_data:
        category_name = faq_data.pop('category')
        try:
            category = Category.objects.get(name=category_name)
            faq, created = FAQ.objects.get_or_create(
                question=faq_data['question'],
                defaults={**faq_data, 'category': category}
            )
            if created:
                print(f"Created FAQ: {faq.question[:50]}...")
            else:
                print(f"FAQ already exists: {faq.question[:50]}...")
        except Category.DoesNotExist:
            print(f"Warning: Category '{category_name}' not found for FAQ: {faq_data['question']}")

def create_sample_documents():
    """Create sample documents for AI training"""
    documents_data = [
        {
            'title': 'Student Handbook 2024',
            'content': '''
            PCDS (Polytechnic College of Davao Del Sur) Student Handbook 2024

            Welcome to PCDS (Polytechnic College of Davao Del Sur)! This handbook contains important information about our policies, procedures, and resources.

            Academic Policies:
            - Regular attendance is required for all classes
            - Students must maintain a minimum GPA of 2.0
            - Academic dishonesty will result in disciplinary action

            Student Conduct:
            - Respect for others and property is expected
            - Dress code must be followed at all times
            - Participation in religious activities is encouraged

            Campus Facilities:
            - Library: Open 7 AM to 9 PM weekdays
            - Computer Labs: Available during school hours
            - Sports facilities: Gym, basketball court, and track field

            Contact Information:
            - Academic Affairs: academic@pcds.edu.ph
            - Student Services: students@pcds.edu.ph
            - Finance Office: finance@pcds.edu.ph
            ''',
            'doc_type': 'handbook',
            'metadata': {'year': '2024', 'version': '1.0'}
        },
        {
            'title': 'Course Catalog',
            'content': '''
            PCDS Course Catalog

            Bachelor of Science in Information Technology (BSIT):
            - Programming Fundamentals
            - Database Systems
            - Web Development
            - Network Administration
            - Software Engineering

            Bachelor of Science in Nursing (BSN):
            - Anatomy and Physiology
            - Fundamentals of Nursing
            - Medical-Surgical Nursing
            - Community Health Nursing
            - Maternal and Child Health

            Bachelor of Science in Radiologic Technology (BSRT):
            - Radiation Physics
            - Radiographic Procedures
            - Radiation Protection
            - Medical Imaging
            - Clinical Practice

            Bachelor of Science in Criminology (BS Criminology):
            - Introduction to Criminology
            - Criminal Law
            - Forensic Science
            - Criminal Investigation
            - Juvenile Justice

            Bachelor of Science in Hospitality Management (BSHM):
            - Hospitality Management
            - Food and Beverage Management
            - Hotel Operations
            - Tourism Management
            - Event Planning

            Diploma in Hotel and Restaurant Technology (DHRT):
            - Culinary Arts
            - Food Service Management
            - Restaurant Operations
            - Hospitality Services
            - Practical Training

            Program Requirements:
            All programs require completion of required units for graduation
            General Education courses are required for all students
            Major courses depend on chosen field of study
            ''',
            'doc_type': 'catalog',
            'metadata': {'year': '2024', 'programs': ['Business', 'IT', 'Education', 'Nursing']}
        }
    ]

    for doc_data in documents_data:
        doc, created = Document.objects.get_or_create(
            title=doc_data['title'],
            defaults=doc_data
        )
        if created:
            print(f"Created document: {doc.title}")
            # Create chunks for the document
            doc.create_chunks()
        else:
            print(f"Document {doc.title} already exists")

def main():
    """Main function to load all sample data"""
    print("Loading sample data for PCDS Chatbot...")
    print("=" * 50)

    try:
        create_superuser()
        print()

        create_sample_users()
        print()

        create_faq_categories()
        print()

        create_sample_faqs()
        print()

        create_sample_documents()
        print()

        print("Sample data loading completed successfully!")
        print("You can now log in with:")
        print("  Admin: admin / admin123")
        print("  Student: student1 / student123")
        print("  Teacher: teacher1 / teacher123")
        print("  Staff: staff1 / staff123")

    except Exception as e:
        print(f"Error loading sample data: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()