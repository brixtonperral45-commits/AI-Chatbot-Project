"""
REAL PCDS School Documents for RAG System
Based on actual school flyers and course offerings
"""

PCDS_DOCUMENTS = [
    {
        'content': """
PCDS JUNIOR HIGH SCHOOL PROGRAM (Grades 7-10)

Junior High School covers Grades 7, 8, 9, and 10.
This is the foundational level for secondary education at PCDS.

Core Subjects include:
- English, Filipino, Mathematics, Science
- Araling Panlipunan (Social Studies)
- Edukasyon sa Pagpapakatao (Values Education)
- MAPEH (Music, Arts, Physical Education, Health)
- Technology and Livelihood Education (TLE)

Special Programs:
- Modified Work and Study Program (MWSP) - Sunday High School option available
- This program allows students to work while studying
- Classes are held on Sundays for working students
        """,
        'metadata': {
            'title': 'Junior High School Program',
            'category': 'High School',
            'level': 'Junior High',
            'grades': '7-10'
        }
    },
    {
        'content': """
PCDS SENIOR HIGH SCHOOL PROGRAM (Grades 11-12)

ACADEMIC TRACKS:

1. GAS (General Academic Strand)
   - For students who are still exploring career paths
   - Subjects: Humanities, Social Sciences, General Academics
   - Prepares for college programs in business, education, liberal arts

2. HUMSS (Humanities and Social Sciences)
   - For students interested in psychology, law, education, communication
   - Subjects: Philippine Politics, Creative Writing, Social Sciences
   - Career paths: Teacher, Lawyer, Psychologist, Journalist

3. ABM (Accountancy, Business and Management)
   - For future business professionals and entrepreneurs
   - Subjects: Business Math, Accounting, Marketing, Economics
   - Career paths: Accountant, Business Owner, Manager

4. STEM (Science, Technology, Engineering and Mathematics)
   - For students pursuing science and tech careers
   - Subjects: Calculus, Biology, Chemistry, Physics
   - Career paths: Engineer, Doctor, IT Professional, Architect

TECHNICAL VOCATIONAL LIVELIHOOD (TVL) TRACK:

A. HOME ECONOMICS:
   - Cookery NC II
   - Caregiving NC II
   - Housekeeping NC II
   - Food and Beverage Services NC II
   - Front Office Services NC II
   - Bread and Pastry Production NC II

B. INFORMATION, COMMUNICATION & TECHNOLOGY (ICT):
   - Computer Programming NC II
   - Computer System Servicing NC II

C. INDUSTRIAL ARTS:
   - Automotive Servicing NC II
   - SMAW (Shield Metal Arc Welding) NC II
        """,
        'metadata': {
            'title': 'Senior High School Program',
            'category': 'High School',
            'level': 'Senior High',
            'grades': '11-12'
        }
    },
    {
        'content': """
PCDS COLLEGE DEGREE PROGRAMS

The following undergraduate programs are offered at PCDS:

1. BS INFORMATION TECHNOLOGY (BSIT)
   - Duration: 4 years
   - Focus: Programming, Networking, Database, Web Development
   - Career paths: Software Developer, Network Administrator, IT Consultant

2. BS HOSPITALITY MANAGEMENT (BSHM)
   - Duration: 4 years
   - Focus: Hotel Operations, Restaurant Management, Tourism
   - Career paths: Hotel Manager, Restaurant Owner, Events Planner

3. BS RADIOLOGIC TECHNOLOGY (BSRT)
   - Duration: 4 years
   - Focus: Medical Imaging, X-Ray Technology, Patient Care
   - Career paths: Radiologic Technologist, MRI Technician, Ultrasound Tech

4. BS CRIMINOLOGY
   - Duration: 4 years
   - Focus: Criminal Law, Forensics, Law Enforcement
   - Career paths: Police Officer, Forensic Expert, Legal Researcher

5. BS NURSING (BSN)
   - Duration: 4 years
   - Focus: Patient Care, Medical Procedures, Healthcare Management
   - Career paths: Registered Nurse, Clinical Instructor, Healthcare Admin

Complete list of undergraduate programs:
- Bachelor of Science in Information Technology (BSIT)
- Bachelor of Science in Nursing (BSN)
- Bachelor of Science in Radiologic Technology (BSRT)
- Bachelor of Science in Criminology (BS Criminology)
- Bachelor of Science in Hospitality Management (BSHM)
- Diploma in Hotel and Restaurant Technology (DHRT)
        """,
        'metadata': {
            'title': 'College Degree Programs',
            'category': 'College',
            'level': 'Tertiary'
        }
    },
    {
        'content': """
PCDS ADMISSION AND ENROLLMENT REQUIREMENTS

HIGH SCHOOL
• Form 138 (Report Card)
• Certificate of Elementary/JHS Completion
• NSO/PSA Birth Certificate
• 2 pc. 2x2 picture

COLLEGE
• High School Card
• Certificate of Good Moral Character
• NSO/PSA Birth Certificate
• Photocopy of Marriage Contract (for Married Female students)

TRANSFEREE
• Certificate of Transfer Credential
• Certificate of Good Moral Character
• NSO/PSA Birth Certificate
• Transcript of Records (for Evaluation)
• Photocopy of Marriage Contract (for Married Female students)
• 2 pc. 2x2 picture
        """,
        'metadata': {
            'title': 'PCDS Admission Requirements',
            'category': 'Admissions',
            'type': 'requirements'
        }
    },
    {
        'content': """
PCDS SCHOOL FEES AND SCHOLARSHIPS

SCHOOL FEES
• ESC Program for Junior High School (JHS)
• PHP 1,700 Downpayment for Regular JHS and SHS
• PHP 1,350 Downpayment for MWSP JHS
• PHP 600 Downpayment for SHS
• Government Voucher Subsidy
For Grade 11 & 12 Senior High School (SHS)
• PHP 1,500 Downpayment for College

SCHOLARSHIPS
• Provincial Capitol Assistance
• City Assistance
• OWWA
• CHED (Tulong Dulong Congressional Scholarship)
• DOST
• TESDA (TWSP, RESPA, PESFA, BUB, STEP)
• DOLE
• UNIFAST
        """,
        'metadata': {
            'title': 'PCDS School Fees and Scholarships',
            'category': 'Financing',
            'type': 'fees_scholarships'
        }
    },
    {
        'content': """
PCDS TESDA PROGRAMS AND SHORT COURSES

TESDA ACCREDITED PROGRAMS:

3-YEAR DIPLOMA PROGRAMS:
- Diploma in Hotel and Restaurant Technology (DHRT)

TESDA NC II CERTIFICATIONS:

FOOD AND BEVERAGE SERVICE NC II
- Learn restaurant service, table setting, customer service
- Duration: 3-6 months

HOUSEKEEPING NC II
- Hotel room cleaning, laundry, guest services
- Duration: 3-6 months

FRONT OFFICE SERVICES NC II
- Hotel reception, reservations, guest relations
- Duration: 3-6 months

BARTENDING NC II
- Mixing drinks, bar operations, customer service
- Duration: 3-6 months

CAREGIVING NC II
- Elderly care, child care, basic nursing skills
- Duration: 3-6 months

BREAD AND PASTRY PRODUCTION NC II
- Baking breads, pastries, cakes, desserts
- Duration: 3-6 months

COOKERY NC II
- Food preparation, cooking techniques, kitchen management
- Duration: 3-6 months

COMPUTER PROGRAMMING NC II
- Basic programming, Java, database management
- Duration: 6-8 months

COMPUTER SYSTEM SERVICING NC II
- Computer hardware repair, networking, maintenance
- Duration: 6-8 months

AUTOMOTIVE SERVICING NC II
- Car maintenance, engine repair, electrical systems
- Duration: 6-8 months

SMAW (Shield Metal Arc Welding) NC II
- Welding techniques, metal fabrication, safety procedures
- Duration: 6-8 months
        """,
        'metadata': {
            'title': 'TESDA Programs and Short Courses',
            'category': 'TESDA',
            'type': 'vocational'
        }
    },
    {
        'content': """
PCDS MODIFIED WORK AND STUDY PROGRAM (MWSP)

What is MWSP?
The Modified Work and Study Program (MWSP) is a Sunday High School program designed for working students who want to continue their education while working.

Program Features:
- Classes are held on SUNDAYS only
- Designed for Junior High School students (Grades 7-10)
- Perfect for students who work during weekdays
- Flexible schedule accommodating work commitments
- Same quality education as regular program
- Slower pace but complete curriculum

Requirements:
- Must be a working student
- Must be at least 14 years old
- Previous school records required
- Employment certification

Benefits:
- Earn while studying
- Flexible learning schedule
- Supportive environment for working students
- Quality education from PCDS

MWSP Motto: "Shaping the will for a better tomorrow"
        """,
        'metadata': {
            'title': 'Modified Work and Study Program (MWSP)',
            'category': 'Special Programs',
            'type': 'working_students'
        }
    },
    {
        'content': """
PCDS SCHOOL MISSION AND VALUES

Motto: "Shaping the will for a better tomorrow"

PCDS (Philippine Christian University - Dasmariñas) is committed to:
- Providing quality Christian education
- Developing well-rounded individuals
- Preparing students for successful careers
- Serving the community

Why Choose PCDS?
- "BE ONE OF US" - Join the PCDS community
- Quality education with Christian values
- Complete programs from Junior High to College
- TESDA accredited vocational courses
- Work and Study program for working students
- Affordable tuition with scholarship options

Programs Offered:
- Junior High School (Grades 7-10)
- Senior High School (Grades 11-12) with Academic and TVL Tracks
- College Degree Programs
- TESDA Short Courses
- MWSP Sunday High School

PCDS SLOGAN:
- BE ONE OF US
- Shaping the will for a better tomorrow
        """,
        'metadata': {
            'title': 'About PCDS',
            'category': 'General',
            'type': 'information'
        }
    },
    {
        'content': """
FREQUENTLY ASKED QUESTIONS ABOUT PCDS PROGRAMS

Q: What Senior High School tracks are available?
A: Academic tracks: GAS, HUMSS, ABM, STEM
   TVL tracks: Home Economics (Cookery, Caregiving, Housekeeping, Food & Beverage, Front Office, Bread & Pastry), ICT (Computer Programming, Computer System Servicing), Industrial Arts (Automotive Servicing, SMAW)

Q: What College programs does PCDS offer?
A: BS Information Technology, BS Hospitality Management, BS Radiologic Technology, BS Criminology, BS Nursing, and Diploma in Hotel and Restaurant Technology (DHRT)

Q: Is there a program for working students?
A: Yes! The Modified Work and Study Program (MWSP) - Sunday High School for Grades 7-10

Q: Does PCDS offer TESDA courses?
A: Yes! Various NC II certifications in Food & Beverage, Housekeeping, Front Office, Bartending, Caregiving, Bread & Pastry, Cookery, Computer Programming, Computer Servicing, Automotive Servicing, and SMAW Welding

Q: What is the school motto?
A: "Shaping the will for a better tomorrow"
        """,
        'metadata': {
            'title': 'Frequently Asked Questions',
            'category': 'FAQs',
            'type': 'information'
        }
    }
]

def load_pcds_documents(rag_system):
    """Load all PCDS documents into the RAG system"""
    count = rag_system.add_documents_batch(PCDS_DOCUMENTS)
    print(f"✅ Loaded {count} PCDS documents into RAG system")
    print(f"   - Junior/Senior High School programs")
    print(f"   - College degree programs")
    print(f"   - TESDA courses")
    print(f"   - MWSP working student program")
    return count