from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import UserProfile
from faq.models import Category, FAQ
from chat.models import ChatSession, Message
from django.utils import timezone


class Command(BaseCommand):
    help = 'Load sample data for PCDS Chatbot'

    def handle(self, *args, **options):
        self.stdout.write('Loading sample data...')

        # Create sample users
        self.create_sample_users()

        # Create FAQ categories and FAQs
        self.create_sample_faqs()

        # Create sample chat sessions
        self.create_sample_chat_sessions()

        self.stdout.write(
            self.style.SUCCESS('Successfully loaded sample data')
        )

    def create_sample_users(self):
        """Create sample users with profiles"""
        users_data = [
            {
                'username': 'admin',
                'email': 'admin@pcds.edu.ph',
                'first_name': 'System',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
                'profile': {
                    'user_type': 'admin'
                }
            },
            {
                'username': 'student1',
                'email': 'student1@pcds.edu.ph',
                'first_name': 'Juan',
                'last_name': 'Dela Cruz',
                'profile': {
                    'user_type': 'student',
                    'student_id': '2021-00123',
                    'grade_level': '3rd Year',
                    'section': 'CS-A'
                }
            },
            {
                'username': 'faculty1',
                'email': 'faculty1@pcds.edu.ph',
                'first_name': 'Maria',
                'last_name': 'Santos',
                'profile': {
                    'user_type': 'teacher'
                }
            }
        ]

        for user_data in users_data:
            profile_data = user_data.pop('profile')
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults=user_data
            )

            if created:
                user.set_password('password123')
                user.save()

                # Create or update profile
                UserProfile.objects.get_or_create(user=user, defaults=profile_data)
                self.stdout.write(f'Created user: {user.username}')

    def create_sample_faqs(self):
        """Create sample FAQ categories and questions"""
        categories_data = [
            {'name': 'Admissions', 'description': 'Questions about admission requirements and process'},
            {'name': 'Academics', 'description': 'Academic programs, courses, and curriculum'},
            {'name': 'Student Services', 'description': 'Student support services and facilities'},
            {'name': 'Campus Life', 'description': 'Campus activities, organizations, and facilities'},
        ]

        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            categories[cat_data['name']] = category
            if created:
                self.stdout.write(f'Created category: {category.name}')

        faqs_data = [
            {
                'question': 'What are the admission requirements for undergraduate programs?',
                'answer': 'To be admitted to PCDS undergraduate programs, you need: High school diploma or equivalent, Satisfactory GPA (at least 2.5), Entrance examination results, Interview (for some programs), and Complete application form with supporting documents.',
                'category': 'Admissions',
                'difficulty_level': 'beginner',
                'keywords': 'admission, requirements, undergraduate, application'
            },
            {
                'question': 'How do I apply for admission?',
                'answer': 'To apply for admission: 1) Complete the online application form, 2) Submit required documents (high school transcript, birth certificate, etc.), 3) Take the entrance examination, 4) Attend an interview if required, 5) Pay the application fee. Applications are accepted year-round.',
                'category': 'Admissions',
                'difficulty_level': 'beginner',
                'keywords': 'apply, application, process, admission'
            },
            {
                'question': 'What programs does PCDS offer?',
                'answer': 'PCDS offers the following undergraduate programs: Bachelor of Science in Information Technology (BSIT), Bachelor of Science in Nursing (BSN), Bachelor of Science in Radiologic Technology (BSRT), Bachelor of Science in Criminology (BS Criminology), Bachelor of Science in Hospitality Management (BSHM), and Diploma in Hotel and Restaurant Technology (DHRT).',
                'category': 'Academics',
                'difficulty_level': 'beginner',
                'keywords': 'programs, courses, degrees, majors'
            },
            {
                'question': 'What is the estimated tuition per semester?',
                'answer': 'Estimated tuition is approximately ₱20,000 to ₱30,000 per semester for most programs. This is an estimate in Philippine pesos and not official; actual fees may vary. Please verify with the Finance Office for the latest rates.',
                'category': 'Financial',
                'difficulty_level': 'beginner',
                'keywords': 'tuition, fees, cost, estimate'
            },
            {
                'question': 'How do I access the library?',
                'answer': 'The PCDS library is open to all enrolled students. You need your student ID to enter. Library hours are Monday-Friday 8:00 AM to 8:00 PM, Saturday 9:00 AM to 5:00 PM. You can borrow books, use computers, and access online resources.',
                'category': 'Student Services',
                'difficulty_level': 'beginner',
                'keywords': 'library, books, resources, access'
            },
            {
                'question': 'What student organizations are available?',
                'answer': 'PCDS has various student organizations including: Computer Science Society, Business Club, Arts and Culture Club, Sports Clubs (Basketball, Volleyball), Religious Organizations, and Community Service Groups. You can join organizations that match your interests.',
                'category': 'Campus Life',
                'difficulty_level': 'intermediate',
                'keywords': 'organizations, clubs, activities, student life'
            }
        ]

        for faq_data in faqs_data:
            category_name = faq_data.pop('category')
            category = categories[category_name]

            faq, created = FAQ.objects.get_or_create(
                question=faq_data['question'],
                defaults={
                    **faq_data,
                    'category': category
                }
            )

            if created:
                self.stdout.write(f'Created FAQ: {faq.question[:50]}...')

    def create_sample_chat_sessions(self):
        """Create sample chat sessions"""
        try:
            student = User.objects.get(username='student1')
        except User.DoesNotExist:
            self.stdout.write('Skipping chat sessions - sample user not found')
            return

        sessions_data = [
            {
                'messages': [
                    {'sender': 'user', 'content': 'What are the requirements for admission?'},
                    {'sender': 'bot', 'content': 'To be admitted to PCDS undergraduate programs, you need: High school diploma or equivalent, Satisfactory GPA (at least 2.5), Entrance examination results, Interview (for some programs), and Complete application form with supporting documents.'},
                    {'sender': 'user', 'content': 'How do I apply?'},
                    {'sender': 'bot', 'content': 'To apply for admission: 1) Complete the online application form, 2) Submit required documents (high school transcript, birth certificate, etc.), 3) Take the entrance examination, 4) Attend an interview if required, 5) Pay the application fee. Applications are accepted year-round.'},
                ]
            },
            {
                'messages': [
                    {'sender': 'user', 'content': 'What programs do you offer?'},
                    {'sender': 'bot', 'content': 'PCDS offers the following undergraduate programs: Bachelor of Science in Information Technology (BSIT), Bachelor of Science in Nursing (BSN), Bachelor of Science in Radiologic Technology (BSRT), Bachelor of Science in Criminology (BS Criminology), Bachelor of Science in Hospitality Management (BSHM), and Diploma in Hotel and Restaurant Technology (DHRT).'},
                ]
            }
        ]

        for session_data_index, session_data in enumerate(sessions_data):
            messages_data = session_data.pop('messages')

            session = ChatSession.objects.create(
                user=student,
                session_id=f"sample-session-{session_data_index + 1}",
                status='ended',
                ended_at=timezone.now()
            )

            for msg_data in messages_data:
                Message.objects.create(
                    session=session,
                    **msg_data
                )

            self.stdout.write(f'Created chat session with {len(messages_data)} messages')