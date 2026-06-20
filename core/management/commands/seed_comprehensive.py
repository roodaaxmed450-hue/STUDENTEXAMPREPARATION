e sog the """
Seed command for the Student Exam Preparation System.
GC exam practice platform: organized by exam_year and subject only.
Flow: Login -> See past GC exam years -> Select year -> See subjects -> Start exam
"""
import random
from datetime import date
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db.models import Avg
from core.models import (
    City, School, Subject, Question, Exam, ExamQuestion, Result,
    Badge, University, Scholarship, Application, Notification,
)

User = get_user_model()

GC_YEARS = [2021, 2022, 2023, 2024, 2025]

# Simple flat list of GC subjects (no year levels)
SUBJECT_NAMES = [
    'Mathematics', 'English', 'Physics', 'Chemistry', 'Biology',
    'History', 'Geography', 'Economics', 'Entrepreneurship',
]

CITY_NAMES = ['Mogadishu', 'Hargeisa', 'Kismayo', 'Baidoa', 'Garowe', 'Galkayo']

SCHOOL_DATA = [
    ('HIRA', 'Mogadishu'),
    ('FAARAX OMAR', 'Mogadishu'),
    ('NUURADIIN', 'Mogadishu'),
    ('SALLAAMA', 'Hargeisa'),
    ('SHEEKHADA', 'Hargeisa'),
    ('AABDICAIIS SCHOOL', 'Kismayo'),
]


class Command(BaseCommand):
    help = 'Seed the database with GC exam preparation data (exam_year + subject only)'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...\n')

        # 1. Create super admin
        admin = User.objects.create_superuser(
            username='admin', email='admin@example.com',
            password='Admin@1234', first_name='System', last_name='Admin',
            role='admin', approval_status='approved',
        )
        self.stdout.write('  Super Admin created')

        # 2. Create cities
        cities = {}
        for name in CITY_NAMES:
            city = City.objects.create(name=name)
            cities[name] = city
        self.stdout.write(f'  Created {len(cities)} cities')

        # 3. Create schools
        schools = []
        for school_name, city_name in SCHOOL_DATA:
            school = School.objects.create(
                name=school_name,
                city=cities[city_name],
            )
            schools.append(school)
        self.stdout.write(f'  Created {len(schools)} schools')

        # 4. Create school managers
        managers = []
        for i, school in enumerate(schools):
            manager = User.objects.create_user(
                username=f'manager{i+1}',
                email=f'manager{i+1}@example.com',
                password='Manager@1234',
                first_name=random.choice(['Ahmed', 'Fatima', 'Mohamed', 'Hodan', 'Amina',
                'Hassan', 'Fadumo', 'Omar', 'Halimo', 'Yusuf']),
                last_name=random.choice(['Ali', 'Abdi', 'Mohamed', 'Hassan', 'Ibrahim']),
                role='school_manager',
                approval_status='approved',
                school=school,
            )
            school.manager = manager
            school.save()
            managers.append(manager)
        self.stdout.write(f'  Created {len(managers)} school managers')

        # 5. Create students
        students = []
        for i in range(30):
            school = random.choice(schools)
            student = User.objects.create_user(
                username=f'student{i+1}',
                email=f'student{i+1}@example.com',
                password='Student@1234',
                first_name=random.choice(['Ahmed', 'Fatima', 'Mohamed', 'Hodan', 'Amina',
                            Hassan', 'Fadumo', 'Omar', 'Halimo', 'Yusuf']),
                last_name=random.choice(['Ali', 'Abdi', 'Mohamed', 'Hassan', 'Ibrahim',
                Warsame', 'Jama', 'Adan', 'Isse', 'Nor']),
                role='student',
                approval_status='approved',
                school=school,
            )
            students.append(student)

        # Make first 3 students pending (for demo)
        for s in students[:3]:
            s.approval_status = 'pending'
            s.save()
        self.stdout.write(f'  Created {len(students)} students (3 pending)')

        # 6. Create subjects (flat list, no year levels)
        subjects = {}
        for name in SUBJECT_NAMES:
            subj = Subject.objects.create(
                name=name,
                description=f'{name} - GC National Exam Practice',
            )
            subjects[name] = subj
        self.stdout.write(f'  Created {len(subjects)} subjects')

        # 7. Create questions
        QUESTION_TEMPLATES = {
            'Mathematics': [
                ('What is the value of x if 2x + 5 = 15?', '3', '5', '7', '10', 'B', '2x = 10, x = 5'),
                ('Simplify: 3(2x - 4) + x', '6x - 4', '7x - 12', '6x - 12', '7x - 4', 'B', 'Distribute: 6x - 12 + x = 7x - 12'),
                ('Area of circle with radius 7 cm?', '44 cm2', '154 cm2', '49 cm2', '22 cm2', 'B', 'A = pi*r^2 = 154'),
                ('If f(x) = 2x^2 - 3x + 1, find f(2)', '3', '5', '7', '11', 'A', 'f(2) = 8-6+1 = 3'),
                ('Solve: x^2 - 5x + 6 = 0', 'x=1,2', 'x=2,3', 'x=-2,-3', 'x=1,6', 'B', '(x-2)(x-3)=0'),
                ('Sum of interior angles of hexagon?', '540', '720', '900', '360', 'B', '(6-2)*180 = 720'),
                ('Gradient of line (1,3) to (4,9)?', '1', '2', '3', '6', 'B', 'm = 6/3 = 2'),
                ('0.375 as fraction?', '3/8', '3/4', '1/3', '3/10', 'A', '0.375 = 3/8'),
                ('Median of 3,7,1,9,5?', '3', '5', '7', '1', 'B', 'Sorted: 1,3,5,7,9 -> 5'),
                ('If log10(x) = 2, find x', '10', '20', '100', '1000', 'C', 'x = 10^2 = 100'),
            ],
            'English': [
                ('She ___ to school every day.', 'go', 'goes', 'going', 'gone', 'B', '3rd person singular'),
                ('Past tense of "bring"?', 'Bringed', 'Brought', 'Brang', 'Brung', 'B', 'Irregular verb'),
                ('Noun in: "The cat sat on the mat."', 'sat', 'on', 'cat', 'the', 'C', 'Cat is the noun'),
                ('"Wind whispered" is:', 'Simile', 'Metaphor', 'Personification', 'Alliteration', 'C', 'Human quality to wind'),
                ('Correct spelling:', 'Accomodate', 'Accommodate', 'Acommodate', 'Acomodate', 'B', 'Double c, double m'),
                ('Plural of "child"?', 'Childs', 'Childrens', 'Children', 'Childes', 'C', 'Irregular plural'),
                ('"Brave as a lion" is:', 'Metaphor', 'Simile', 'Onomatopoeia', 'Irony', 'B', 'as...as comparison'),
                ('Correct sentence:', 'They was happy.', 'They were happy.', 'They is happy.', 'They am happy.', 'B', 'They takes were'),
                ('"Quickly" in "ran quickly" is:', 'Adjective', 'Adverb', 'Noun', 'Verb', 'B', 'Modifies verb'),
                ('"un-" in "unhappy" means:', 'very', 'before', 'not', 'again', 'C', 'Negation prefix'),
            ],
            'Physics': [
                ('SI unit of force?', 'Joule', 'Newton', 'Watt', 'Pascal', 'B', 'Force = Newtons'),
                ('Speed: 100km in 2 hours?', '25 km/h', '50 km/h', '100 km/h', '200 km/h', 'B', '100/2 = 50'),
                ('Scalar quantity?', 'Velocity', 'Force', 'Temperature', 'Displacement', 'C', 'Magnitude only'),
                ('Acceleration due to gravity?', '8.9 m/s2', '9.8 m/s2', '10.8 m/s2', '11.8 m/s2', 'B', 'g = 9.8'),
                ('Ohms law: V = ?', 'IR', 'I/R', 'R/I', 'I2R', 'A', 'V = IR'),
                ('Sound wave type?', 'Transverse', 'Longitudinal', 'EM', 'Standing', 'B', 'Longitudinal'),
                ('Refractive index of glass?', '1.0', '1.5', '2.0', '2.5', 'B', 'n = 1.5'),
                ('Resistance with temperature in metal?', 'Decreases', 'Same', 'Increases', 'Zero', 'C', 'Increases'),
                ('Lens for short-sightedness?', 'Convex', 'Concave', 'Bifocal', 'Cylindrical', 'B', 'Concave for myopia'),
                ('Power unit?', 'Joules', 'Newtons', 'yWatts', 'Volts', 'C', 'Watts'),
            ],
            'Chemistry': [
                ('Chemical formula for water?', 'H2O', 'CO2', 'NaCl', 'O2', 'A', '2H + O'),
                ('pH of neutral solution?', '0', '7', '14', '1', 'B', 'pH 7 = neutral'),
                ('Symbol "Fe"?', 'Fluorine', 'Iron', 'Fermium', 'Francium', 'B', 'Ferrum = iron'),
                ('Bond sharing electrons?', 'Ionic', 'Covalent', 'Metallic', 'Hydrogen', 'B', 'Covalent'),
                ('Acid + metal produces?', 'Oxygen', 'CO2', 'Hydrogen', 'Nitrogen', 'C', 'H2 gas'),
                ('Atomic number of Carbon?', '4', '6', '8', '12', 'B', '6 protons'),
                ('Alkali metal?', 'Calcium', 'Sodium', 'Aluminium', 'Iron', 'B', 'Na = Group 1'),
                ('Exothermic reaction?', 'Absorbs heat', 'Releases heat', 'No change', 'Temp drops', 'B', 'Exo = out'),
                ('Formula for methane?', 'CH4', 'C2H6', 'CO2', 'H2CO3', 'A', '1C + 4H'),
                ('Rusting needs?', 'Only water', 'Only oxygen', 'Both H2O and O2', 'Neither', 'C', 'Both required'),
            ],
            'Biology': [
                ('Basic unit of life?', 'Atom', 'Cell', 'Organ', 'Molecule', 'B', 'The cell'),
                ('"Powerhouse" organelle?', 'Nucleus', 'Ribosome', 'Mitochondria', 'Golgi', 'C', 'ATP production'),
                ('Plants make food by?', 'Respiration', 'Photosynthesis', 'Digestion', 'Fermentation', 'B', 'Sunlight -> glucose'),
                ('DNA stands for?', 'Deoxyribose NA', 'Deoxyribonucleic Acid', 'Diribo NA', 'Dinitro NA', 'B', 'Deoxyribonucleic Acid'),
                ('Blood cells fight infection?', 'RBC', 'WBC', 'Platelets', 'Plasma', 'B', 'Leukocytes'),
                ('Largest human organ?', 'Liver', 'Brain', 'Skin', 'Heart', 'C', 'Skin'),
                ('Photosynthesis organelle?', 'Mitochondria', 'Chloroplast', 'Nucleus', 'Ribosome', 'B', 'Chloroplasts'),
                ('Vitamin from sunlight?', 'Vitamin A', 'Vitamin C', 'Vitamin D', 'Vitamin E', 'C', 'UV -> Vit D'),
                ('Fungi nutrition?', 'Autotrophic', 'Saprophytic', 'Parasitic only', 'Photosynthetic', 'B', 'Dead matter'),
                ('Pepsin works in?', 'Mouth', 'Stomach', 'Small intestine', 'Liver', 'B', 'Stomach acid'),
            ],
            'History': [
                ('Rwanda independence year?', '1960', '1961', '1962', '1963', 'C', 'July 1, 1962'),
                ('Berlin Conference year?', '1844', '1884', '1894', '1904', 'B', '1884-85'),
                ('First Rwanda President?', 'Kayibanda', 'Habyarimana', 'Bizimungu', 'Kagame', 'A', 'Kayibanda 1962'),
                ('WWI ended in?', '1916', '1917', '1918', '1919', 'C', 'Nov 11, 1918'),
                ('UN founded in?', '1942', '1944', '1945', '1948', 'C', 'Oct 24, 1945'),
                ('WWI main cause?', 'Religion', 'Imperialism & alliances', 'Nukes', 'Depression', 'B', 'Alliance system'),
                ('RPF stopped genocide in?', 'April 1994', 'June 1994', 'July 1994', 'Aug 1994', 'C', 'July 1994'),
                ('Slave trade affected?', 'North Africa', 'West Africa', 'East Africa', 'South Africa', 'B', 'West Africa'),
                ('OAU founded in?', '1953', '1960', '1963', '1970', 'C', 'May 25, 1963'),
                ('Colonized Rwanda?', 'Britain', 'Germany then Belgium', 'France', 'Portugal', 'B', 'Germany -> Belgium'),
            ],
            'Geography': [
                ('Capital of Rwanda?', 'Butare', 'Kigali', 'Ruhengeri', 'Gitarama', 'B', 'Kigali'),
                ('Longest African river?', 'Congo', 'Niger', 'Nile', 'Zambezi', 'C', 'Nile ~ 6650km'),
                ('Rwanda climate?', 'Desert', 'Tropical', 'Arctic', 'Mediterranean', 'B', 'Tropical'),
                ('Karisimbi mountain range?', 'Andes', 'Alps', 'Virunga', 'Himalayas', 'C', 'Virunga'),
                ('Lake: Rwanda, DRC, Burundi?', 'Kivu', 'Tanganyika', 'Victoria', 'Edward', 'B', 'Tanganyika'),
                ('Rwanda population?', '5M', '8M', '13M', '20M', 'C', '~13 million'),
                ('Rwanda is "Land of..."', 'Pearl of Africa', 'Thousand Hills', 'Dark Continent', 'Heart of Darkness', 'B', 'Mille Collines'),
                ('Great Rift Valley cause?', 'Erosion', 'Volcano', 'Plate divergence', 'Glaciation', 'C', 'Plates apart'),
                ('Main Rwanda export?', 'Cotton', 'Coffee & Tea', 'Cocoa', 'Rubber', 'B', 'Coffee/tea'),
                ('Largest African country?', 'Sudan', 'Algeria', 'DRC', 'Libya', 'B', 'Algeria by area'),
            ],
            'Economics': [
                ('GDP stands for?', 'General Domestic Price', 'Gross Domestic Product', 'Global Dev Plan', 'Govt Debt Policy', 'B', 'Gross Domestic Product'),
                ('Public good example?', 'Car', 'National defense', 'Clothing', 'Restaurant', 'B', 'Non-excludable'),
                ('Inflation is?', 'Price decrease', 'Price level increase', 'Production increase', 'Unemployment decrease', 'B', 'Rising prices'),
                ('Supply/demand intersect at?', 'Surplus', 'Shortage', 'Equilibrium', 'Maximum', 'C', 'Qs = Qd'),
                ('Factor of production?', 'Money', 'Entrepreneurship', 'Government', 'Taxes', 'B', 'Land, Labor, Capital, Enterprise'),
                ('Opportunity cost?', 'Price of goods', 'Next best alternative', 'Total cost', 'Raw materials', 'B', 'What you give up'),
                ('Progressive tax means?', 'Same for all', 'Higher income = higher rate', 'Only rich pay', 'Only poor pay', 'B', 'Rate increases'),
                ('Monopoly means?', 'Many sellers', 'One seller', 'Few sellers', 'Govt control', 'B', 'Single seller'),
                ('Balance of trade?', 'Exports - Imports', 'Total trade', 'Govt budget', 'Foreign debt', 'A', 'X - M'),
                ('WTO stands for?', 'World Tax Org', 'World Trade Organization', 'Western Trade Office', 'World Transport Office', 'B', 'World Trade Org'),
            ],
            'Entrepreneurship': [
                ('Entrepreneur is?', 'Govt worker', 'Business starter', 'Bank manager', 'Teacher', 'B', 'Creates businesses'),
                ('Good entrepreneur is?', 'Risk-averse', 'Innovative', 'Passive', 'Follower', 'B', 'Innovation key'),
                ('Business plan is?', 'Tax document', 'Written business goals', 'Employee contract', 'Marketing flyer', 'B', 'Goals + strategy'),
                ('Break-even means?', 'Profit', 'Revenue = costs', 'Loss', 'Max sales', 'B', 'R = TC'),
                ('Internal finance source?', 'Bank loan', 'Retained profits', 'Share capital', 'Grant', 'B', 'From within'),
                ('Market research helps?', 'Avoid taxes', 'Understand customers', 'Hire staff', 'Build factories', 'B', 'Customer needs'),
                ('Sole proprietorship?', 'One owner', 'Shareholders', 'Government', 'Partnership', 'A', 'One person'),
                ('Working capital?', 'Fixed assets', 'CA - CL', 'Total profit', 'Long-term debt', 'B', 'Current - Current'),
                ('Low entry price strategy?', 'Skimming', 'Penetration', 'Cost-plus', 'Premium', 'B', 'Penetration'),
                ('SWOT analysis?', 'Financial statement', 'Strengths, Weaknesses, Opportunities, Threats', 'Sales report', 'Tax calc', 'B', 'SWOT'),
            ],
        }

        questions = {}
        for name, subj in subjects.items():
            templates = QUESTION_TEMPLATES.get(name, QUESTION_TEMPLATES['Mathematics'])
            qs = []
            for i, (q_text, a, b, c, d, correct, expl) in enumerate(templates):
                diff = 'easy' if i < 3 else ('medium' if i < 7 else 'hard')
                q = Question.objects.create(
                    subject=subj, question_text=q_text,
                    option_a=a, option_b=b, option_c=c, option_d=d,
                    correct_answer=correct, explanation=expl,
                    difficulty=diff, created_by=admin,
                )
                qs.append(q)
            questions[name] = qs
        self.stdout.write(f'  Created {Question.objects.count()} questions')

        # 8. Create exams (organized by exam_year + subject)
        exams = []
        for gc_year in GC_YEARS:
            for name, subj in subjects.items():
                is_mock = random.random() < 0.3
                exam = Exam.objects.create(
                    title=f'GC {subj.name} {gc_year}',
                    description=f'National GC exam in {subj.name} from {gc_year}',
                    exam_year=gc_year, subject=subj,
                    duration_minutes=60 if not is_mock else 90,
                    is_mock=is_mock, is_active=True, created_by=admin,
                )
                available_qs = questions.get(name, [])
                if available_qs:
                    exam_qs = available_qs if not is_mock else random.sample(available_qs, min(6, len(available_qs)))
                    for idx, q in enumerate(exam_qs):
                        ExamQuestion.objects.create(exam=exam, question=q, order=idx)
                exams.append(exam)
        self.stdout.write(f'  Created {Exam.objects.count()} exams')

        # 9. Create results for approved students
        results = []
        approved_students = [s for s in students if s.approval_status == 'approved']
        for student in approved_students:
            num_exams = random.randint(3, min(8, len(exams)))
            for exam in random.sample(exams, num_exams):
                eq_count = exam.questions.count()
                if eq_count == 0:
                    continue
                correct = random.randint(max(1, eq_count // 4), eq_count)
                score = round((correct / eq_count) * 100, 1)
                r = Result.objects.create(
                    student=student, exam=exam, score=score,
                    total_questions=eq_count, correct_answers=correct,
                    time_taken_seconds=random.randint(300, 3600),
                    answers={str(q.id): random.choice(['A', 'B', 'C', 'D']) for q in exam.questions.all()},
                )
                results.append(r)

        for student in approved_students:
            student_results = Result.objects.filter(student=student)
            student.exams_taken = student_results.count()
            student.total_score = student_results.aggregate(avg=Avg('score'))['avg'] or 0
            student.save(update_fields=['exams_taken', 'total_score'])
        self.stdout.write(f'  Created {len(results)} exam results')

        # 10. Award badges
        for student in approved_students:
            avg = student.total_score
            if student.exams_taken < 3:
                continue
            existing_tiers = set(student.badges.values_list('tier', flat=True))
            if avg >= 90 and 'gold' not in existing_tiers:
                Badge.objects.create(student=student, tier='gold', reason=f"Average score {avg:.0f}%")
            elif avg >= 75 and 'silver' not in existing_tiers:
                Badge.objects.create(student=student, tier='silver', reason=f"Average score {avg:.0f}%")
            elif avg >= 60 and 'bronze' not in existing_tiers:
                Badge.objects.create(student=student, tier='bronze', reason=f"Average score {avg:.0f}%")
        self.stdout.write(f'  Awarded {Badge.objects.count()} badges')

        # 11. Create universities
        universities = []
        uni_data = [
            ('University of Mogadishu', 'Mogadishu', 'Leading public university', '60% GC average', 'https://uom.edu.so'),
            ('Somali National University', 'Mogadishu', 'National university', '50% GC average', 'https://snu.edu.so'),
            ('University of Hargeisa', 'Hargeisa', 'Public university in Hargeisa', '55% GC average', 'https://uoh.edu.so'),
            ('Amoud University', 'Hargeisa', 'Historic university', '65% + strong math', 'https://amoud.edu.so'),
            ('SIMAD University', 'Mogadishu', 'Technology and business', '60% + leadership', 'https://simad.edu.so'),
            ('Kismayo University', 'Kismayo', 'Applied Sciences', '55% in sciences', 'https://ku.edu.so'),
        ]
        for name, loc, desc, req, web in uni_data:
            universities.append(University.objects.create(
                name=name, location=loc, description=desc,
                requirements=req, website=web, is_active=True,
            ))
        self.stdout.write(f'  Created {len(universities)} universities')

        # 12. Create scholarships
        scholarships = []
        sch_data = [
            ('Government Merit', 0, 'Full tuition for top students', '80%+ average', 0, '2026-03-01'),
            ('RDB STEM', 1, 'STEM fields', '75%+ in Math/Science', 500000, '2026-04-15'),
            ('Mastercard Foundation', 3, 'Full for disadvantaged', 'Strong academics + need', 0, '2026-06-01'),
            ('Women in STEM', 2, 'Women in science', '65%+ in sciences', 400000, '2026-07-01'),
            ('ICT Innovation', 3, 'Technology careers', '70%+ in Math', 350000, '2026-08-01'),
        ]
        for title, uni_idx, desc, eligibility, amount, deadline in sch_data:
            scholarships.append(Scholarship.objects.create(
                title=title,
                university=universities[uni_idx] if uni_idx < len(universities) else None,
                description=desc, eligibility_criteria=eligibility,
                amount=amount if amount > 0 else None,
                deadline=date.fromisoformat(deadline), is_active=True,
            ))
        self.stdout.write(f'  Created {len(scholarships)} scholarships')

        # 13. Create applications
        apps = []
        for student in random.sample(approved_students, min(15, len(approved_students))):
            target = random.choice(scholarships + universities)
            if isinstance(target, Scholarship):
                app = Application.objects.create(
                    student=student, scholarship=target,
                    status=random.choice(['pending', 'accepted', 'rejected']),
                    message=f'Application by {student.get_full_name()}',
                )
            else:
                app = Application.objects.create(
                    student=student, university=target,
                    status=random.choice(['pending', 'accepted', 'rejected']),
                    message=f'Application by {student.get_full_name()}',
                )
            apps.append(app)
        self.stdout.write(f'  Created {len(apps)} applications')

        # 14. Create notifications
        notif_templates = [
            ('Exam Available', 'New GC {year} exam available!', 'exam_reminder'),
            ('Ranking Update', 'Your national ranking changed!', 'ranking_update'),
            ('Scholarship Alert', 'New scholarship available!', 'scholarship_alert'),
            ('Study Reminder', "Haven't taken exam this week.", 'system'),
        ]
        for student in approved_students:
            for _ in range(random.randint(1, 3)):
                title, msg, ntype = random.choice(notif_templates)
                Notification.objects.create(
                    user=student,
                    title=title.format(year=random.choice(GC_YEARS)),
                    message=msg,
                    notification_type=ntype,
                    is_read=random.random() < 0.4,
                )
        self.stdout.write(f'  Created {Notification.objects.count()} notifications')

        # Summary
        self.stdout.write('\n' + '=' * 55)
        self.stdout.write('SEED COMPLETE - GC Exam Preparation Platform')
        self.stdout.write('=' * 55)
        self.stdout.write(f'  Cities: {City.objects.count()}')
        self.stdout.write(f'  Schools: {School.objects.count()}')
        self.stdout.write(f'  School Managers: {User.objects.filter(role="school_manager").count()}')
        self.stdout.write(f'  Students (approved): {User.objects.filter(role="student", approval_status="approved").count()}')
        self.stdout.write(f'  Students (pending): {User.objects.filter(role="student", approval_status="pending").count()}')
        self.stdout.write(f'  Subjects: {Subject.objects.count()}')
        self.stdout.write(f'  Exams: {Exam.objects.count()}')
        self.stdout.write(f'  GC Exam Years: {GC_YEARS}')
        self.stdout.write('\nTest Accounts:')
        self.stdout.write('  Super Admin:  admin / Admin@1234')
        self.stdout.write('  Manager:      manager1 / Manager@1234 (HIRA)')
        self.stdout.write('  Manager:      manager2 / Manager@1234 (FAARAX OMAR)')
        self.stdout.write('  Student:      student1 / Student@1234 (PENDING - not approved)')
        self.stdout.write('  Student:      student4 / Student@1234 (APPROVED - full access)')
        self.stdout.write('\nExam Browsing Flow:')
        self.stdout.write('  1. GET /api/exam-years/ -> list of past GC exam years')
        self.stdout.write('  2. GET /api/exam-years/2023/subjects/ -> subjects for that year')
        self.stdout.write('  3. GET /api/exams/<id>/start/ -> start an exam')
