"""
Seed the database with sample data for testing.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db.models import Avg
from core.models import (
    Subject, Question, Exam, ExamQuestion, Result,
    Badge, University, Scholarship, Notification,
)

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write("Seeding data...")

        # Create admin
        admin, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        admin.set_password('admin123')
        admin.save()

        # Create sample students
        students = []
        student_data = [
            ('john', 'John', 'Doe', 'secondary', 'Lincoln High', 'New York'),
            ('jane', 'Jane', 'Smith', 'secondary', 'Lincoln High', 'New York'),
            ('bob', 'Bob', 'Wilson', 'primary', 'Oak Elementary', 'Chicago'),
            ('alice', 'Alice', 'Brown', 'university', 'State University', 'Boston'),
            ('mike', 'Mike', 'Davis', 'secondary', 'Washington Prep', 'New York'),
        ]
        for username, first, last, grade, school, city in student_data:
            student, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@example.com',
                    'first_name': first,
                    'last_name': last,
                    'role': 'student',
                    'grade': grade,
                    'school': school,
                    'city': city,
                }
            )
            student.set_password('student123')
            student.save()
            students.append(student)

        # Create subjects
        subjects = {}
        subject_data = [
            ('Mathematics', 'primary'),
            ('Mathematics', 'secondary'),
            ('English', 'primary'),
            ('English', 'secondary'),
            ('Science', 'primary'),
            ('Science', 'secondary'),
            ('Physics', 'university'),
        ]
        for name, grade in subject_data:
            subject, _ = Subject.objects.get_or_create(
                name=name, grade=grade,
                defaults={'description': f'{name} for {grade} level'}
            )
            subjects[(name, grade)] = subject

        # Create questions for each subject
        questions_map = {}
        for (name, grade), subject in subjects.items():
            questions = []
            q_data = [
                (f"What is 2+2?", "3", "4", "5", "6", "B", "Basic addition"),
                (f"What is 10/2?", "3", "4", "5", "6", "C", "Basic division"),
                (f"What is the square root of 16?", "2", "3", "4", "5", "C", "Square roots"),
                (f"What is 7 x 8?", "54", "56", "58", "64", "B", "Multiplication"),
                (f"What is 100 - 37?", "53", "63", "67", "73", "B", "Subtraction"),
            ]
            for q_text, a, b, c, d, correct, explanation in q_data:
                q, _ = Question.objects.get_or_create(
                    subject=subject, question_text=f"[{grade}] {q_text}",
                    defaults={
                        'option_a': a, 'option_b': b, 'option_c': c, 'option_d': d,
                        'correct_answer': correct, 'explanation': explanation,
                        'difficulty': 'easy', 'created_by': admin,
                    }
                )
                questions.append(q)
            questions_map[(name, grade)] = questions

        # Create exams
        exams = []
        exam_data = [
            ('Math Practice Test', 'Mathematics', 'secondary', False),
            ('Math Mock Exam', 'Mathematics', 'secondary', True),
            ('English Practice Test', 'English', 'primary', False),
            ('Science Mock Exam', 'Science', 'secondary', True),
        ]
        for title, subj_name, grade, is_mock in exam_data:
            subject = subjects.get((subj_name, grade))
            if not subject:
                continue
            exam, _ = Exam.objects.get_or_create(
                title=title,
                defaults={
                    'grade': grade,
                    'subject': subject,
                    'duration_minutes': 30 if is_mock else 60,
                    'is_mock': is_mock,
                    'created_by': admin,
                }
            )
            # Add questions to exam
            qs = questions_map.get((subj_name, grade), [])
            for i, q in enumerate(qs):
                ExamQuestion.objects.get_or_create(
                    exam=exam, question=q, defaults={'order': i}
                )
            exams.append(exam)

        # Create sample results for some students
        for student in students[:3]:
            for exam in exams[:2]:
                if not Result.objects.filter(student=student, exam=exam).exists():
                    total = exam.questions.count()
                    correct = total // 2 + 1  # Random-ish score
                    Result.objects.create(
                        student=student,
                        exam=exam,
                        score=(correct / total * 100) if total > 0 else 0,
                        total_questions=total,
                        correct_answers=correct,
                        time_taken_seconds=1200,
                        answers={},
                    )
                    student.exams_taken += 1
                    student.total_score = Result.objects.filter(student=student).aggregate(
                        avg=Avg('score')
                    )['avg'] or 0
                    student.save()

        # Create universities
        uni_data = [
            ('Harvard University', 'Cambridge, MA', 'GPA 3.8+, SAT 1500+'),
            ('MIT', 'Cambridge, MA', 'GPA 3.9+, SAT 1550+'),
            ('State University', 'Boston, MA', 'GPA 3.0+, SAT 1200+'),
        ]
        universities = []
        for name, location, reqs in uni_data:
            uni, _ = University.objects.get_or_create(
                name=name,
                defaults={'location': location, 'requirements': reqs}
            )
            universities.append(uni)

        # Create scholarships
        for uni in universities[:2]:
            Scholarship.objects.get_or_create(
                title=f"{uni.name} Merit Scholarship",
                defaults={
                    'university': uni,
                    'description': 'Full tuition merit scholarship',
                    'eligibility_criteria': 'GPA 3.5+',
                    'amount': 50000,
                    'is_active': True,
                }
            )

        # Create sample notifications
        for student in students[:2]:
            Notification.objects.get_or_create(
                user=student,
                title='Welcome to Exam Prep!',
                defaults={
                    'message': 'Start taking practice exams to improve your scores.',
                    'notification_type': 'system',
                }
            )

        self.stdout.write(self.style.SUCCESS(
            f"Seeded: 1 admin, {len(students)} students, {len(subjects)} subjects, "
            f"{sum(len(qs) for qs in questions_map.values())} questions, "
            f"{len(exams)} exams, {len(universities)} universities"
        ))
