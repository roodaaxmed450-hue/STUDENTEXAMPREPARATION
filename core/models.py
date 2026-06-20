"""
Core models for the Student Exam Preparation System.
Focused on GC exam practice: exams organized by exam_year and subject only.
No student level/grade categorization.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


# ──────────────────────────────────────────────
# City & School
# ──────────────────────────────────────────────
class City(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'cities'

    def __str__(self):
        return self.name


class School(models.Model):
    name = models.CharField(max_length=200)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='schools')
    manager = models.ForeignKey(
        'User', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='managed_school',
        help_text="School Manager assigned to this school",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['city__name', 'name']
        unique_together = ['name', 'city']

    def __str__(self):
        return f"{self.name} ({self.city.name})"


# ──────────────────────────────────────────────
# User
# ──────────────────────────────────────────────
class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = 'student', 'Student'
        SCHOOL_MANAGER = 'school_manager', 'School Manager'
        ADMIN = 'admin', 'Super Admin'

    class ApprovalStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    role = models.CharField(max_length=15, choices=Role.choices, default=Role.STUDENT)
    approval_status = models.CharField(
        max_length=10, choices=ApprovalStatus.choices, default=ApprovalStatus.PENDING,
        help_text="Students must be approved by their school manager before accessing the system"
    )
    school = models.ForeignKey(
        School, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='students',
        help_text="Student's school (selected from dropdown)"
    )
    avatar_url = models.URLField(blank=True, default='', help_text="URL to avatar image")
    bio = models.TextField(blank=True, default='')

    # Denormalized score for ranking performance
    total_score = models.FloatField(default=0)
    exams_taken = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-total_score']

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"

    @property
    def city(self):
        return self.school.city if self.school else None

    @property
    def is_approved(self):
        return self.approval_status == self.ApprovalStatus.APPROVED

    @property
    def school_name(self):
        return self.school.name if self.school else ''


# ──────────────────────────────────────────────
# Subject & Question
# ──────────────────────────────────────────────
class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Question(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500)
    option_d = models.CharField(max_length=500)
    correct_answer = models.CharField(max_length=1, choices=[
        ('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')
    ])
    explanation = models.TextField(blank=True, default='')
    difficulty = models.CharField(max_length=10, choices=[
        ('easy', 'Easy'), ('medium', 'Medium'), ('hard', 'Hard')
    ], default='medium')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_questions')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.question_text[:60]}..."


# ──────────────────────────────────────────────
# Exam
# ──────────────────────────────────────────────
class Exam(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default='')
    exam_year = models.PositiveIntegerField(
        help_text="The year the GC exam was given (e.g. 2023)"
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='exams')
    duration_minutes = models.PositiveIntegerField(default=60)
    is_mock = models.BooleanField(default=False, help_text="Mock exams are timed and randomized")
    is_active = models.BooleanField(default=True)
    questions = models.ManyToManyField(Question, through='ExamQuestion', related_name='exams')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_exams')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-exam_year', 'subject']

    def __str__(self):
        return f"{self.title} (GC {self.exam_year})"


class ExamQuestion(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        unique_together = ['exam', 'question']


# ──────────────────────────────────────────────
# Result
# ──────────────────────────────────────────────
class Result(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='results')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='results')
    score = models.FloatField(default=0)
    total_questions = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    time_taken_seconds = models.PositiveIntegerField(default=0)
    answers = models.JSONField(default=dict, help_text="Stored as {question_id: 'A'}")
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-completed_at']
        unique_together = ['student', 'exam']

    @property
    def percentage(self):
        if self.total_questions == 0:
            return 0
        return round((self.correct_answers / self.total_questions) * 100, 1)

    def __str__(self):
        return f"{self.student.username} - {self.exam.title} ({self.percentage}%)"


# ──────────────────────────────────────────────
# Badge
# ──────────────────────────────────────────────
class Badge(models.Model):
    class Tier(models.TextChoices):
        GOLD = 'gold', 'Gold'
        SILVER = 'silver', 'Silver'
        BRONZE = 'bronze', 'Bronze'

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='badges')
    tier = models.CharField(max_length=10, choices=Tier.choices)
    reason = models.CharField(max_length=200)
    awarded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-awarded_at']

    def __str__(self):
        return f"{self.student.username} - {self.get_tier_display()}"


# ──────────────────────────────────────────────
# University & Scholarship
# ──────────────────────────────────────────────
class University(models.Model):
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    description = models.TextField(blank=True, default='')
    requirements = models.TextField(blank=True, default='')
    website = models.URLField(blank=True, default='')
    logo_url = models.URLField(blank=True, default='')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'universities'

    def __str__(self):
        return self.name


class Scholarship(models.Model):
    title = models.CharField(max_length=200)
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='scholarships', null=True, blank=True)
    description = models.TextField(blank=True, default='')
    eligibility_criteria = models.TextField(blank=True, default='')
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    deadline = models.DateField(null=True, blank=True)
    application_url = models.URLField(blank=True, default='')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-deadline']

    def __str__(self):
        return self.title


class Application(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        ACCEPTED = 'accepted', 'Accepted'
        REJECTED = 'rejected', 'Rejected'

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='applications', null=True, blank=True)
    scholarship = models.ForeignKey(Scholarship, on_delete=models.CASCADE, related_name='applications', null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    message = models.TextField(blank=True, default='')
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-applied_at']

    def __str__(self):
        target = self.university or self.scholarship
        return f"{self.student.username} -> {target} ({self.status})"


# ──────────────────────────────────────────────
# Notification
# ──────────────────────────────────────────────
class Notification(models.Model):
    class Type(models.TextChoices):
        EXAM_REMINDER = 'exam_reminder', 'Exam Reminder'
        RANKING_UPDATE = 'ranking_update', 'Ranking Update'
        SCHOLARSHIP_ALERT = 'scholarship_alert', 'Scholarship Alert'
        APPROVAL_UPDATE = 'approval_update', 'Approval Update'
        SYSTEM = 'system', 'System'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=Type.choices, default=Type.SYSTEM)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.title}"
