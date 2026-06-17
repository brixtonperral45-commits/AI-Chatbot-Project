"""
COMPLETE PCDS School Documents for RAG System
Includes: Class Schedules for ALL Departments (RadTech, HM, IT, Crim, Nursing)
Based on official 1st Sem 2025-2026 class schedules
"""

PCDS_DOCUMENTS = [
    # ==================== GENERAL SCHOOL INFO ====================
    {
        'content': """
POLYTECHNIC COLLEGE OF DAVAO DEL SUR, INC. (PCDS)
Located at: By Pass Road, Barangay Kiagot, Digos City, Davao del Sur
Website: www.pcds.edu.ph
Powered by: AIMS (Academic Information Management System)

ABOUT PCDS:
Polytechnic College of Davao del Sur, Inc. is an educational institution in Digos City offering:
- Junior High School (Grades 7-10)
- Senior High School (Grades 11-12) with Academic and TVL Tracks
- College Degree Programs
- TESDA Accredited Courses

ACADEMIC OFFICIALS:
- Vice President for Academic Affairs: LIGAYA N. GOHITING, RN
- Vice President for Finance: CHRISTIAAN DAVE B. RAMOS, RN
- Registrar: PRINCESS HAZEL L. FAGARAGAN
- Secretary to VPAA: DONNA JANE PELONIO, LPT
        """,
        'metadata': {
            'title': 'PCDS General Information',
            'category': 'School Info',
            'department': 'All'
        }
    },

    # ==================== RADIOLOGIC TECHNOLOGY (RADTECH) ====================
    {
        'content': """
PCDS RADIOLOGIC TECHNOLOGY (RADTECH) DEPARTMENT
1st Semester, School Year 2025-2026

YEAR 1 - FIRST SEMESTER:
Subjects:
- Purposive Communication (GEC 1) - Schedule varies by section
- Mathematics in the Modern World (GEC 2)
- Readings in Philippine History (GEC 3)
- Understanding the Self (GEC 3)
- Living in the IT Era (GEC E1)
- Introduction to Radiologic Technology and Health Care (RT 101)
- Physical Education 1 - Wellness and Fitness (PE1)
- Personality Development with Gender and Development (PD1)
- National Service Training Program I (NSTP 1)

YEAR 2 - FIRST SEMESTER:
Subjects:
- Life and Works of Rizal (RT 210)
- Human Anatomy and Physiology (RT 103)
- Imaging Science and Informatics (RT 104)
- Radiation Production and Characteristics (RT 105)
- Principles of Imaging (RT 106)
- Professional Ethics, Jurisprudence and Cultural Sensitivity (RT 107)
- Personality Development with Drug Education Peace and Order (PD3)
- Statistics (RT 108)

YEAR 3 - FIRST SEMESTER:
Subjects:
- Radiographic Positioning and Radiologic Procedures 1 (RT 116)
- Radiologic Contrast Examinations (RT 117)
- Radiation Protection (RT 125)
- Computed Tomography (RT 126)
- Magnetic Resonance Imaging (RT 127)
- Mammography (RT 121)
- Administration, Leadership and Entrepreneurship (RT 129)
- Introduction to Research (RES 1)
- Personality Development with Career Orientation (GEC E3)
- Philippine Popular Culture (GEC E3)

YEAR 4 - FIRST SEMESTER:
Subjects:
- Clinical Education (RT CE1)
- Academic Audit 1 (RT AA1)

SCHEDULE NOTES:
- RT Room: Main laboratory for RadTech classes
- Clinical Education: 7:00 AM - 11:00 PM
- Various sections available (A, B, C, D) for each year level
        """,
        'metadata': {
            'title': 'Radiologic Technology (RadTech) Class Schedule',
            'category': 'Class Schedules',
            'department': 'RadTech',
            'semester': '1st Sem 2025-2026'
        }
    },

    # ==================== HOSPITALITY MANAGEMENT (HM) ====================
    {
        'content': """
PCDS HOSPITALITY MANAGEMENT (HM) DEPARTMENT
1st Semester, School Year 2025-2026

YEAR 1 - FIRST SEMESTER:
Subjects:
- Macro Perspective of Tourism and Hospitality (THC 1)
- Risk Management as Applied to Safety, Security and Sanitation (THC 2)
- Business Marketing (BMC 1)
- Purposive Communication (GEC 1)
- Mathematics in the Modern World (GEC 2)
- Readings in Philippine History (GEC 3)
- National Service Training Program 1 (HM 116)
- Physical Education - Wellness and Fitness (PE 1)
- Personality Development with Gender and Development (PD1)
- Sections: A, B, C, D, E, F available

YEAR 2 - FIRST SEMESTER:
Subjects:
- Philippine Tourism, Geography and Culture (THC 3)
- Kitchen Essentials and Basic Food Preparation (HMPC 2) - with lab
- Micro Perspective of Tourism and Hospitality (THC 4)
- Tourism and Hospitality Marketing (THC 5)
- Applied Economics (BMC 3)
- Understanding the Self (GEC 6)
- Basic Skills in Driving (HM 216A)
- Physical Education 3 - Swimming (PE 3)
- Personality Development with Drug Education and Peace and Order (PD 3)
- Science, Technology and Society (GEC 5)

YEAR 3 - FIRST SEMESTER:
Subjects:
- Quality Service Management in Tourism and Hospitality (THC 6)
- Professional Development and Applied Ethics (THC 7)
- Front Office (HMPE 3)
- Introduction to MICE (HMPC 5)
- Living in the IT Era (GECE 3)
- Applied Business Tools and Technologies - PMS w/ Lab (HMPC 6)
- Foreign Language I (HMPC 7)
- Personality Development with Career Orientation (HM 317A)

YEAR 4 - FIRST SEMESTER:
Subjects:
- Entrepreneurship in Tourism and Hospitality (THC 10)
- Research in Hospitality (HMPC 10A)
- Catering Management (HMPE 5)
- Strategic Management in Tourism (BME 2)
- Advanced Computer (ICT 1)
- Life and Works of Rizal

FACILITIES:
- FBS Room (Food and Beverage Service)
- HM Lab (Hospitality Management Laboratory)
- Conference Room
- LTO (Driving range)

SCHEDULE NOTE: Various sections A, B, C, D for core subjects
        """,
        'metadata': {
            'title': 'Hospitality Management (HM) Class Schedule',
            'category': 'Class Schedules',
            'department': 'HM',
            'semester': '1st Sem 2025-2026'
        }
    },

    # ==================== INFORMATION TECHNOLOGY (IT) ====================
    {
        'content': """
PCDS INFORMATION TECHNOLOGY (IT) DEPARTMENT
1st Semester, School Year 2025-2026

YEAR 1 - FIRST SEMESTER:
Subjects:
- Introduction to Computing (IT 110)
- Computer Programming 1 (IT 112)
- Purposive Communication (GEC 1)
- Mathematics in the Modern World (GEC 2)
- Readings in Philippine History (GEC 3)
- Understanding the Self (GEC 4)
- National Service Training Program 1 (NSTP 1)
- Physical Education - Wellness and Fitness (PE 1)
- Personality Development with Gender and Development (PD1)
- Classroom: Room 102, 103, COMLAE

YEAR 2 - FIRST SEMESTER:
Subjects:
- Data Structures and Algorithms (IT 211)
- Discrete Mathematics (IT 123)
- Object-Oriented Programming (IT 212)
- Web Systems and Technologies (IT 213)
- IT Elective 1 (IT ELECT 1)
- Basic Skills in Driving (SKL.DRV)
- Physical Education 3 - Swimming (PE 3)
- Personality Development with Drug Education (217)
- Instructors: FERNANDEZ, NILOU JAY; GUIRITAN; REYES; VILLAHERMOSA, CHRISTOPHER C.

YEAR 3 - FIRST SEMESTER:
Subjects:
- Advanced Database Systems (IT 310)
- Networking 2 (IT 311)
- System Integration and Architecture 1 (IT 312)
- Social and Professional Issues (IT 313)
- Multimedia Systems (IT 315)
- IT Elective 3 - Web System (IT Else 3)
- Philippine Popular Culture (IT 316)
- Personality Development with Career Orientation (IT 317)

YEAR 4 - FIRST SEMESTER:
Subjects:
- Information Assurance and Security 2 (IT 411)
- System Administration and Maintenance (IT 412)
- IT Capstone 2 (IT 413)
- Graphic Design and Animation (IT 414)
- Game Design and Development (IT 415)

LABORATORY:
- COMLAE (Computer Laboratory) - Main lab for programming classes
- Room 101, 102, 103 for lectures
        """,
        'metadata': {
            'title': 'Information Technology (IT) Class Schedule',
            'category': 'Class Schedules',
            'department': 'IT',
            'semester': '1st Sem 2025-2026'
        }
    },

    # ==================== CRIMINOLOGY ====================
    {
        'content': """
PCDS CRIMINOLOGY DEPARTMENT
1st Semester, School Year 2025-2026

YEAR 1 - FIRST SEMESTER:
Subjects:
- Purposive Communication (GE 1)
- Mathematics in Modern World - Plane Trigonometry (GE 2)
- Readings in Philippine History (GE 3)
- Understanding the Self - General Psychology (GE 4)
- The Security Guard Profession (AISS 1)
- Introduction to Criminology (CRIM 1)
- Fundamentals of Martial Arts (PE 1 CRIM)
- Military Science 11 and 12 (ROTC 1)
- Personality Development with Gender and Development (PD1)

YEAR 2 - FIRST SEMESTER:
Subjects:
- Theories of Crime Causation (CRIM 2)
- Human Behavior and Victimology (CRIM 3)
- Fundamentals of Criminal Investigation and Intelligence (CDI 1)
- Human Rights Education (CLJ 2)
- Law Enforcement Organization and Administration - Inter-Agency Approach (LEA 1)
- Comparative Models in Policing (LEA 2)
- Forensic Photography (Forensic 1)
- First Aid and Water Safety (PE 3 CRIM)
- Personality Development with Drug Education (PD3)
- Instructors: GICA, ALONA L.; LOVITOS, FABRILYN; GASTA, CRYSTYL; NAVARRO

YEAR 3 - FIRST SEMESTER:
Subjects:
- Law Enforcement Operations and Planning with Crime Mapping (LEA 4)
- Forensic Chemistry and Toxicology (FORENSIC 3)
- Questioned Document Examination (Forensic 4)
- Character Formation with Leadership, Decision Making, Management (CLFM - 2)
- Criminal Law Book 1 (CLJ 3)
- Specialized Crime Investigation 2 with Simulation on Interrogation (CDI 3)
- Professional Conduct and Ethical Standards (CRIM 4)
- Philippine Literature (GE 11)
- Personality Development with Career Orientation (PD5)
- Instructors: SUMAYAO; BACUDO; RELATIVO, JOSELITO; AVILA, ANATOLIO; TOÑACAO

YEAR 4 - FIRST SEMESTER:
Subjects:
- Therapeutic Modalities (CA 3)
- Evidence (CLJ 5)
- Forensic Ballistics (FORENSIC 6)
- Criminal Legal Research 2 - Thesis Writing (Crim 8)
- Dispute Resolution and Crisis/Incidents Management (CRIM 6)
- Criminal Procedure and Court Testimony (CLJ 6)
- Vice and Drug Education and Control (CDI 7)
- Technical English 2 - Legal Forms (CDI 8)
- Introduction to Cybercrime and Environmental Protection (CDI 9)

FACILITIES:
- SHS Rooms (Senior High School building)
- Chemistry Lab (chem la)
- Lab 1, Lab 2
- EXT RO (Extension Room)
- Field for ROTC
        """,
        'metadata': {
            'title': 'Criminology Class Schedule',
            'category': 'Class Schedules',
            'department': 'Criminology',
            'semester': '1st Sem 2025-2026'
        }
    },

    # ==================== NURSING ====================
    {
        'content': """
PCDS NURSING DEPARTMENT
1st Semester, School Year 2025-2026

YEAR 1 - FIRST SEMESTER:
Subjects:
- Theoretical Foundations of Nursing (NCM 100)
- Purposive Communication (GEC 1)
- Mathematics in Modern World (GEC 2)
- Human Anatomy and Physiology (MC 1)
- Biochemistry (MC 2)
- Readings in Philippine History (GEC 3)
- Foundation of Service 1 (NSTP-CWTS 1)
- Physical Activity Towards Health and Fitness - Wellness (PHAT-FIT 1)
- Personality Development with Gender and Development (PD1)
- Classrooms: Room 129, 130, SL 1, SL 2, CAP, ANA LAE, TESDA 1/2
- Instructors: MOSQUEDA, PETER JULES; DUMAGUIT, IRISH; JIMENEZ; HERMOSURA; CLAROS, BENJIE

YEAR 2 - FIRST SEMESTER:
Subjects:
- Community Health Nursing 1 - Individual and Family (NCM 104)
- Related Learning Experience 102 hours (NCM RLE 104)
- Nutrition and Diet Therapy (NCM 105)
- Pharmacology (NCM 106)
- Care of Mother, Child, Adolescent - Well Clients (NCM 107)
- Related Learning Experience 255 hours (NCM RLE 107)
- Health Care Ethics - Bioethics (NCM 108)
- Art Appreciation (GEC 5)
- Physical Activity Towards Health and Fitness - Aquatics (PHAT-FIT 3)
- Personal Development with Drug Education Peace and Order (PD3)
- RLE (Related Learning Experience): Clinical hours at hospital/community

YEAR 3 - FIRST SEMESTER:
Subjects:
- Nursing Research (NMC 11 / NCM 111)
- Related Learning Experience 51 hours (NCM RLE 111)
- Care of Client with Problems in Oxygen - Acute and Chronic (NCM 112)
- Related Learning Experience 306 hours (NCM RLE 112)
- Community Health Nursing 2 (NCM 113)
- Related Learning Experience (NCM RLE 113)
- Care of the Older Person (NCM 114)
- Related Learning Experience 51 hours (NCM RLE 114)
- People and the Earth Ecosystem (GEC E3)
- Personality Development with Social Graces (PD)
- Instructors: GALACIO, FERDINAND; MAGAÑAN, SABRINA; BRAGA, ALBERT JAY; ORTUOSTE, SHEIKH

YEAR 4 - FIRST SEMESTER:
Subjects:
- Competency Appraisal (CA 1)
- Nursing Care of Clients with Life Threatening Conditions, Acute (NCM 118)
- Related Learning Experience (NCM RLE 118)
- Nursing Leadership and Management (NCM 119)
- Related Learning Experience (NCM RLE 119)
- Decent Work Employment and Transcultural Nursing (NCM 120)
- Life and Works of Rizal
- Personality Development with Career Orientation (PD 5)

IMPORTANT NOTES:
- RLE (Related Learning Experience) involves clinical duty hours
- Competency Appraisal prepares students for nursing board exam
- Various sections A, B, C, D, E, F, G, H, I available
        """,
        'metadata': {
            'title': 'Nursing Class Schedule',
            'category': 'Class Schedules',
            'department': 'Nursing',
            'semester': '1st Sem 2025-2026'
        }
    },

    # ==================== COMMON SUBJECTS REFERENCE ====================
    {
        'content': """
PCDS COMMON SUBJECTS REFERENCE

GENERAL EDUCATION (GEC) SUBJECTS:
- GEC 1: Purposive Communication
- GEC 2: Mathematics in the Modern World
- GEC 3: Readings in Philippine History
- GEC 4: Understanding the Self
- GEC 5: Art Appreciation
- GEC 6: Science, Technology and Society
- GEC 8: The Contemporary World
- GEC E1: Living in the IT Era
- GEC E3: People and the Earth Ecosystem / Philippine Popular Culture

PE (PHYSICAL EDUCATION):
- PE 1: Wellness and Fitness
- PE 3: Swimming / Aquatics
- PE (CRIM): Fundamentals of Martial Arts / First Aid and Water Safety

NSTP (NATIONAL SERVICE TRAINING PROGRAM):
- NSTP 1 / NSTP-CWTS 1: Foundation of Service 1
- ROTC 1: Military Science 11 and 12

PD (PERSONALITY DEVELOPMENT):
- PD1: Personality Development with Gender and Development (GAD)
- PD3: Personality Development with Drug Education Peace and Order
- PD5: Personality Development with Career Orientation
- Personality Development with Social Graces

ROOMS REFERENCE:
- SL 1, SL 2: Speech Laboratories
- SH, SHS: Senior High School rooms
- Gym: Physical Education classes
- CAP: Capstone / Conference room
- ANA LAE: Anatomy Laboratory
- COMLAE: Computer Laboratory
- RT Room: Radiologic Technology lab
- FBS Room: Food and Beverage Service lab
- HM Lab: Hospitality Management lab
- Chem La: Chemistry Laboratory
- Lab 1, Lab 2: General laboratories
- EXT RO: Extension Room
- TESDA 1, 2: TESDA laboratories
- Room 101, 102, 103: General classrooms
- Room 128, 129, 130: General classrooms
        """,
        'metadata': {
            'title': 'Common Subjects Reference',
            'category': 'Reference',
            'department': 'All'
        }
    },

    # ==================== GENERAL FAQ ====================
    {
        'content': """
PCDS FREQUENTLY ASKED QUESTIONS (Based on Class Schedules)

Q: What are the class schedules for 1st Sem 2025-2026?
A: Class schedules vary by department and year level. Each department (RadTech, HM, IT, Criminology, Nursing) has specific schedules for each year level with subjects, rooms, and instructors.

Q: What time do classes usually start?
A: Classes typically start as early as 7:00 AM. Some classes run until 9:00 PM, especially for working students and special programs.

Q: Where can I find my room assignment?
A: Room assignments are listed per subject. Common rooms include: SL1/SL2 (Speech Labs), Gym (PE), RT Room (RadTech), COMLAE (IT Lab), FBS Room/HM Lab (Hospitality), Chem La (Chemistry), and numbered rooms 101-130.

Q: What is Related Learning Experience (RLE)?
A: RLE is clinical duty hours for Nursing students - can be 51, 102, 255, or 306 hours per subject.

Q: What TESDA courses are offered?
A: PCDS offers TESDA courses in Food & Beverage, Housekeeping, Front Office, Bartending, Caregiving, Bread & Pastry, Cookery, Computer Programming, Computer Servicing, Automotive Servicing, and SMAW Welding.

Q: Is there a program for working students?
A: Yes! The Modified Work and Study Program (MWSP) - Sunday High School for Grades 7-10.

Q: Who are the academic officials?
A: VPAA: LIGAYA N. GOHITING, RN; VP Finance: CHRISTIAAN DAVE B. RAMOS, RN; Registrar: PRINCESS HAZEL L. FAGARAGAN
        """,
        'metadata': {
            'title': 'Frequently Asked Questions - Schedules',
            'category': 'FAQs',
            'department': 'All'
        }
    },

    # ==================== SCHOOL HISTORY ====================
    {
        'content': """
BRIEF HISTORY OF POLYTECHNIC COLLEGE OF DAVAO DEL SUR, INC. (PCDS)

FOUNDING:
Originally named Polytechnic School of Davao del Sur (PSDS), Inc., the school is a private, non-stock corporation conceptualized by 12 educators and entrepreneurs from Digos, Davao, and General Santos cities.

KEY HISTORICAL MILESTONES:
- September 23, 1986: Registered with the SEC to offer technical vocational programs in Digos City, Davao del Sur, and nearby provinces.
- First Semester SY 1987-1988: Started operations, initially offering technical programs at Nerosa Building (Rizal Avenue corner Roxas Street).
- Following school year: Added Midwifery and Physiotherapy; expanded to Legaspi Building for more classrooms.
- 1992: Opened BS in Nursing and transferred to Vinzon Street (Boy Scout of the Philippines building).
- 1994: Officially changed name from PSDS to Polytechnic College of Davao del Sur (PCDS), Inc., including expansion of tertiary programs.
- 1996: Opened BS in Criminology and BS in Computer Science (now BS Information Technology), with facilities in Caños/Llanos Medical Center compound.
- Later years: Operations were integrated at present campus along MacArthur Highway, Brgy. Kiagot, Digos City. Sunday High School was also opened.
- 2004: Constructed a 2-storey building for Audio-Visual Hall (upper level) and air-conditioned library (ground level).
- 2007: Constructed a 4-storey building for Nursing Fundamental Skills Laboratory, Lecture-Demo Room, classrooms, Speech Laboratory, and Computer Laboratory.
- Same period: Opened Hotel and Restaurant Management, later BS Hospitality Management.
- Afterward: Another 4-storey building was added for HRM Mini Hotel and BSHM laboratories, Criminology Defense Tactics Room, executive offices, and administrative offices.
- 2014: Constructed PCDS Event Centre for sports and school activities.
- 2015: Constructed SMAW building adjacent to PCDS Event Centre in preparation for Senior High School.
- September 2016: Celebrated 30th Foundation Day.
- 2017: Constructed another 4-storey Senior High School building near the Event Centre with canteen at ground floor.

CURRENT OFFERINGS:
PCDS currently serves junior high school, senior high school, and MWSP (Modified Work Study Program).
        """,
        'metadata': {
            'title': 'PCDS History and Milestones',
            'category': 'School Info',
            'department': 'All',
            'type': 'history'
        }
    },

    # ==================== CORE VALUES ====================
    {
        'content': """
PCDS CORE VALUES (SPIRIT)

The six core values of Polytechnic College of Davao del Sur, Inc. are Service, Patriotism, Integrity, Respect, Innovation, and Transcendence (SPIRIT).

SERVICE:
The school promotes generous service where work and studies are directed toward helping others and the community. Teachers impart knowledge unselfishly. Students are trained to become productive professionals willing to cooperate for the common good. Employees and administrators recognize service to others as their reason for being.

PATRIOTISM:
The school believes members must love the country and uphold national pride as Filipinos. School activities promote Filipino culture and positive values to build nationalism, cultural pride, and strong Filipino identity amid global challenges.

INTEGRITY:
The school advocates moral uprightness and exemplary values. Members are expected to follow the code of conduct and demonstrate honesty, strong character, and consistency in personal, professional, academic, social, and sports matters.

RESPECT:
Respect is expected from all members of the school community. The school practices tolerance and respect for cultural, environmental, religious, and social diversity. Respect for people, rights, the school, the community, and the environment is required. Bullying, littering, ostracism, discrimination, and other disrespectful behaviors are discouraged and disciplined.

INNOVATION:
The school promotes creativity and forward-thinking through new ideas, critical thinking, and adaptability. Faculty are encouraged to use innovative teaching and modern technologies. Students are challenged to become resourceful, curious, and solution-oriented through research and collaboration.

TRANSCENDENCE:
The school promotes excellence and continuous self-improvement. Transcendence means going beyond limitations to reach full potential academically, morally, and spiritually. Members are encouraged to overcome challenges with resilience, uphold noble ideals, and live with purpose in service to society.
        """,
        'metadata': {
            'title': 'PCDS Core Values SPIRIT',
            'category': 'School Info',
            'department': 'All',
            'type': 'core_values'
        }
    },

    # ==================== VISION, MISSION, GOALS ====================
    {
        'content': """
VISION, MISSION, AND GOALS OF POLYTECHNIC COLLEGE OF DAVAO DEL SUR

VISION:
"A leading educational institution in Southern Philippines maximizing human potentials."

MISSION:
"Polytechnic College of Davao del Sur, Inc. is committed to educational excellence through research, instruction, and community extension that is accessible to all and responsive to global trends. It endeavors to promote socio-cultural development through programs in Basic Education, Science, Technology and Entrepreneurship."

GOALS:
1. To produce globally competent graduates with knowledge and skills in science, technology, and entrepreneurship responsive to the trends of the times.
2. To advocate and implement research to provide for the evolving needs of the community.
3. To provide a physical environment conducive to learning while maximizing student potential.
4. To establish partnerships with stakeholders in building a strong and empowered region, accelerating social and economic progress while safeguarding the environment and preserving cultural heritage.
5. To instill moral and ethical values in the spirit of nationalism in the context of cultural diversity in a global community.
        """,
        'metadata': {
            'title': 'PCDS Vision Mission Goals',
            'category': 'School Info',
            'department': 'All',
            'type': 'vmg'
        }
    },

    # ==================== ADMINISTRATION ====================
    {
        'content': """
PCDS ADMINISTRATION

EXECUTIVE OFFICERS:
- Dr. Marina L. Ledesma, RN, MAN - Chairperson
- Dr. Jose J. Adlawan - President and CEO
- Marjufe Ramos-Tan, RN - Executive Vice President and COO
- Maryjoy M. Vasquez, MBA - Corporate Secretary
- Dr. Fe Corazon B. Ramos, RN - Vice President for Finance/Treasurer
- Col. Modesto L. Defiesta Jr. - Auditor
- Ligaya N. Gohiting - VP for Physical Facilities
- Lilia G. Gabor, RN - VP for Academic Affairs
- Atty. John Paul B. Cubero - VP for External Affairs
- Jennifer P. Ybanez, RN, MAN - VP for Internal Affairs
- Florencia T. Pascual, CPA - VP for Basic Education and Human Resource

BOARD OF TRUSTEES:
- Dr. Marina L. Ledesma, RN, MAN - Chairperson
- Atty. John Paul B. Cubero - Member
- Col. Modesto L. Defiesta Jr. - Member
- Dr. Fe Corazon B. Ramos, RN - Member
- Dr. Jose J. Adlawan - Member
- Florencia T. Pascual, CPA - Member
- Jennifer P. Ybanez, RN, MAN - Member
- Lilia G. Gabor, RN - Member
- Marjufe Ramos-Tan, RN - Member
- Maryjoy M. Vasquez, MBA - Member
        """,
        'metadata': {
            'title': 'PCDS Administration and Board',
            'category': 'School Info',
            'department': 'All',
            'type': 'administration'
        }
    },

    # ==================== ADMISSION POLICIES AND PROCEDURES ====================
    {
        'content': """
PCDS ADMISSION POLICIES

GENERAL POLICIES:
1. No student is allowed to enroll in any advanced subject unless prerequisite subjects are passed.
2. A student may be temporarily enrolled if they accomplish a waiver of requirement form. Lacking requirements must be submitted before Preliminary Examination.
3. A student is officially enrolled if admission/transfer credentials are submitted, fees are paid or payment is arranged, and class attendance is authorized.
4. Students should attend only classes where officially enrolled and in assigned section.
5. For requested subjects, graduating students or incoming interns must submit a request letter to Registrar, noted by Department Dean; status is evaluated by Registrar, recommended by VP for Academic Affairs, then approved by VP for Finance.
6. Late enrollees are charged a late enrollment fee.
7. Students enrolling after the late enrollment schedule are no longer accepted.
8. Request to open a subject requires at least 30 students for semestral courses and 20 students for summer courses.

ADMISSION PROCEDURES:
Step 1: Get and fill out Pre-enrollment Form from Registrar's Office.
Step 2: Have Program Head validate and sign based on enrolled degree/program.
Step 3: Return to Registrar to submit Pre-enrollment Form and get Enrollment Form (blue form), then fill it out.
Step 4: Prepare entrance fee payment and get a Priority Number from cashier attendant.
Step 5: When called, submit Enrollment Form and entrance fee payment to cashier.
Step 6: Wait for your family name to be called.
Step 7: Receive receipt, assessment, and pre-enrollment form from cashier, then submit validated pre-enrollment form to Registrar for enrolled stamp.
Step 8: Proceed to Enrollment Encoder Section for subject encoding and enrollment finalization.
        """,
        'metadata': {
            'title': 'PCDS Admission Policies and Procedures',
            'category': 'Admissions',
            'department': 'All',
            'type': 'admission_policies'
        }
    },

    # ==================== ADMISSION REQUIREMENTS ====================
    {
        'content': """
PCDS ADMISSION REQUIREMENTS

NEW STUDENT REQUIREMENTS:
- Form 138 (High School Report Card)
- Certificate of Good Moral Character
- 2 recent passport size photos
- Photocopy of PSA Birth Certificate
- Photocopy of Marriage Contract (for married female enrollees)
- Other requirements as may be provided by MORPHE, CHED, and TESDA

TRANSFEREE REQUIREMENTS:
- Certificate of Transfer (Honorable Dismissal)
- Transcript of Records
- Certificate of Good Moral Character
- 2 recent passport size photos
- Photocopy of PSA Birth Certificate
- Photocopy of Marriage Contract (for married female enrollees)
- Other requirements as may be provided by MORPHE, CHED, and TESDA
        """,
        'metadata': {
            'title': 'PCDS Admission Requirements',
            'category': 'Admissions',
            'department': 'All',
            'type': 'admission_requirements'
        }
    },

    # ==================== OFFICIAL WEBSITE QUICK FACTS ====================
    {
        'content': """
PCDS OFFICIAL WEBSITE QUICK FACTS

SOURCE:
- Official website: https://pcds.edu.ph/

PRIMARY CONTACT DETAILS:
- Landline: (082) 553 1662
- Email: digospcds@pcds.edu.ph

MAIN WEBSITE NAVIGATION SECTIONS:
- Home
- About PCDS
- Admission
- Offices
- Programs
- Alumni
- Bulletin
- Gallery / Photo Gallery
- Facilities
- Contact

ABOUT PCDS WEBSITE SUBSECTIONS:
- History
- Core Values
- Vision Mission Goals
- Administration
- Organization Structure
- PCDS Logo

ADMISSION WEBSITE SUBSECTIONS:
- Admission Policies
- Admission Procedure
- Admission Requirements

IMPORTANT NOTE FOR CHATBOT RESPONSES:
For official information, users can be guided to the website or to the Registrar/Office concerned when they need document-specific confirmation.
        """,
        'metadata': {
            'title': 'PCDS Official Website Quick Facts',
            'category': 'Official Site',
            'department': 'All',
            'type': 'official_site_facts',
            'source': 'https://pcds.edu.ph/'
        }
    },

    # ==================== OFFICES AND ACADEMIC UNITS ====================
    {
        'content': """
PCDS OFFICES AND ACADEMIC UNITS (OFFICIAL WEBSITE LISTING)

OFFICES:
- Assistant Vice President for Academic Affairs
- Finance Department
- Human Resources Department
- Learning Resources and Information Center
- Office of Student Affairs
- President's Office
- Registrar's Office

EDUCATIONAL DEPARTMENTS:
- Criminology Department
- Hospitality Management Department
- Information Technology Department
- Nursing Department
- Radiologic Technology Department
- TESDA Department
- Research and Development

CHATBOT REFERENCE INTENT:
When users ask where to process records, enrollment concerns, or student services:
- Registrar's Office: enrollment and records concerns
- Office of Student Affairs: student activities/services concerns
- Academic departments: program-specific academic concerns
        """,
        'metadata': {
            'title': 'PCDS Offices and Academic Units',
            'category': 'Official Site',
            'department': 'All',
            'type': 'offices_and_units',
            'source': 'https://pcds.edu.ph/'
        }
    },

    # ==================== OFFICIAL PROGRAMS AND BULLETIN HIGHLIGHTS ====================
    {
        'content': """
PCDS OFFICIAL PROGRAMS AND RECENT BULLETIN HIGHLIGHTS

DEGREE AND DIPLOMA PROGRAMS (WEBSITE LISTING):
- Bachelor of Science in Criminology
- Bachelor of Science in Hospitality Management
- Bachelor of Science in Information Technology
- Bachelor of Science in Nursing
- Bachelor of Science in Radiologic Technology
- Diploma in Hotel and Restaurant Technology

TESDA / SKILLS OFFERINGS (WEBSITE LISTING):
- Housekeeping NC II
- Bartending NC II
- F and B Servicing NC II
- Front Office NC II
- SMAW (Shielded Metal Arc Welding) NC II
- Automotive Servicing NC II

LATEST UPDATE TOPICS ON WEBSITE (2024):
- Psychiatric Nursing (May 24, 2024)
- Nursing's Mock Board Examination (May 19, 2024)
- 3rd Recognition Day (May 9, 2024)
- CHED 30th Anniversary (May 9, 2024)

ARTICLE FEATURES SHOWN:
- "Navigating the Nursing Maze: Reflections on PCDS's Midterm Examination" (May 3, 2024)
- "A Nurse's Odyssey: Navigating the Pandemic's Challenges and Triumphs" (April 24, 2024)
        """,
        'metadata': {
            'title': 'PCDS Official Programs and Bulletin Highlights',
            'category': 'Official Site',
            'department': 'All',
            'type': 'programs_and_bulletin',
            'source': 'https://pcds.edu.ph/'
        }
    },

    # ==================== TUITION FEES ====================
    {
        'content': """
PCDS TUITION FEES INFORMATION

ESTIMATED TUITION FEES PER SEMESTER:
- College Programs: PHP 20,000 to PHP 30,000+ per semester
- This is an estimated range and may vary depending on the program, year level, and number of units enrolled
- Actual fees are determined during enrollment assessment at the Cashier's Office

ADDITIONAL FEES TO CONSIDER:
- Registration fees (one-time upon enrollment)
- Laboratory fees (for courses with laboratory components)
- Miscellaneous fees (library, student handbook, ID, etc.)
- Special fees (for specific programs or activities)

PAYMENT OPTIONS:
- Full payment at enrollment
- Installment plans (subject to Finance Department approval)
- Scholarship programs may be available for qualified students
- Government financial assistance programs may apply

FOR ACCURATE FEE ASSESSMENT:
Students are advised to visit the Finance Department or Registrar's Office for an official assessment of tuition and other fees based on their specific program, year level, and enrolled units. The estimated range of PHP 20,000 to PHP 30,000+ per semester serves as a general guide for budgeting purposes.

CONTACT FOR FEE INQUIRIES:
- Finance Department: (082) 553 1662
- Email: digospcds@pcds.edu.ph
- Visit: PCDS Campus, MacArthur Highway, Brgy. Kiagot, Digos City
        """,
        'metadata': {
            'title': 'PCDS Tuition Fees Information',
            'category': 'Fees',
            'department': 'All',
            'type': 'tuition_fees'
        }
    }
]

def load_pcds_documents(rag_system):
    """Load all PCDS documents including schedules and school info into the RAG system"""
    count = rag_system.add_documents_batch(PCDS_DOCUMENTS)
    print(f"Loaded {count} PCDS documents into RAG system")
    print(f"\nDOCUMENTS LOADED:")
    print(f"   - School history and timeline")
    print(f"   - Vision, Mission, and Goals")
    print(f"   - Core Values (SPIRIT)")
    print(f"   - Administration and Board of Trustees")
    print(f"   - Admission policies, procedures, and requirements")
    print(f"   - Official website quick facts, contacts, and navigation")
    print(f"   - Offices and academic unit directory")
    print(f"   - Official program list and bulletin highlights")
    print(f"   - Tuition fees information (estimated PHP 20,000-30,000+ per semester)")
    print(f"   - RadTech Department - Full curriculum Years 1-4")
    print(f"   - Hospitality Management - Full curriculum Years 1-4")
    print(f"   - Information Technology - Full curriculum Years 1-4")
    print(f"   - Criminology - Full curriculum Years 1-4")
    print(f"   - Nursing - Full curriculum Years 1-4 with RLE details")
    print(f"   - Common Subjects Reference (GEC, PE, NSTP, PD)")
    print(f"   - Room codes and locations")
    print(f"   - Academic officials and contacts")

    return count
