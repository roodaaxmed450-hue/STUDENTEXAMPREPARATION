"""
Serializers for the Student Exam Preparation System.
GC exam practice platform: organized by exam_year and subject only.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from .models import (
    City, School, Subject, Question, Exam, ExamQuestion, Result,
    Badge, University, Scholarship, Application, Notification,
)

User = get_user_model()


# ──────────────────────────────────────────────
# City & School
# ──────────────────────────────────────────────
class CitySerializer(serializers.ModelSerializer):
    school_count = serializers.IntegerField(source='schools.count', read_only=True)

    class Meta:
        model = City
        fields = ['id', 'name', 'school_count']


class SchoolSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source='city.name', read_only=True)
    manager_name = serializers.SerializerMethodField()
    student_count = serializers.IntegerField(source='students.count', read_only=True)

    class Meta:
        model = School
        fields = ['id', 'name', 'city', 'city_name', 'manager', 'manager_name',
                  'student_count', 'is_active']

    def get_manager_name(self, obj):
        if obj.manager:
            return obj.manager.get_full_name() or obj.manager.username
        return None


class SchoolListSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source='city.name', read_only=True)

    class Meta:
        model = School
        fields = ['id', 'name', 'city', 'city_name']


# ──────────────────────────────────────────────
# Auth & User
# ──────────────────────────────────────────────
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm',
                   'first_name', 'last_name', 'school']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        if not data.get('school'):
            raise serializers.ValidationError({"school": "Please select a school."})
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm', None)
        # Remove 'role' if passed by client — server always sets it to student
        validated_data.pop('role', None)
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.role = User.Role.STUDENT
        user.approval_status = User.ApprovalStatus.PENDING
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    badges = serializers.StringRelatedField(many=True, read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    approval_status_display = serializers.CharField(source='get_approval_status_display', read_only=True)
    school_name = serializers.CharField(source='school.name', read_only=True, default='')
    city_name = serializers.CharField(source='school.city.name', read_only=True, default='')
    city_id = serializers.IntegerField(source='school.city.id', read_only=True, default=None)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
'role', 'role_display', 'approval_status', 'approval_status_display',
'school', 'school_name', 'city_name', 'city_id',
                   'bio', 'avatar_url', 'total_score', 'exams_taken', 'badges']
        read_only_fields = ['total_score', 'exams_taken', 'approval_status']


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value


class PendingStudentSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source='school.name', read_only=True, default='')

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
                   'school', 'school_name', 'approval_status', 'date_joined']


# ──────────────────────────────────────────────
# Subject & Question
# ──────────────────────────────────────────────
class SubjectSerializer(serializers.ModelSerializer):
    question_count = serializers.IntegerField(source='questions.count', read_only=True)
    exam_count = serializers.SerializerMethodField()

    class Meta:
        model = Subject
        fields = ['id', 'name', 'description', 'question_count', 'exam_count']

    def get_exam_count(self, obj):
        return obj.exams.filter(is_active=True).count()


class QuestionSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)

    class Meta:
        model = Question
        fields = ['id', 'subject', 'subject_name', 'question_text',
                   'option_a', 'option_b', 'option_c', 'option_d',
                   'correct_answer', 'explanation', 'difficulty', 'created_at']


class QuestionListSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)

    class Meta:
        model = Question
        fields = ['id', 'subject', 'subject_name', 'question_text',
                   'option_a', 'option_b', 'option_c', 'option_d', 'difficulty']


class QuestionAnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    answer = serializers.CharField(max_length=1)


# ──────────────────────────────────────────────
# Exam
# ──────────────────────────────────────────────
class ExamQuestionSerializer(serializers.ModelSerializer):
    question = QuestionListSerializer(read_only=True)

    class Meta:
        model = ExamQuestion
        fields = ['order', 'question']


class ExamListSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    question_count = serializers.SerializerMethodField()

    class Meta:
        model = Exam
        fields = ['id', 'title', 'description', 'exam_year',
                   'subject', 'subject_name', 'duration_minutes', 'is_mock',
                   'is_active', 'question_count', 'created_at']

    def get_question_count(self, obj):
        return obj.questions.count()


class ExamDetailSerializer(ExamListSerializer):
    exam_questions = ExamQuestionSerializer(source='examquestion_set', many=True, read_only=True)

    class Meta(ExamListSerializer.Meta):
        fields = ExamListSerializer.Meta.fields + ['exam_questions']


class ExamSubmitSerializer(serializers.Serializer):
    answers = QuestionAnswerSerializer(many=True)
    time_taken_seconds = serializers.IntegerField(required=False, default=0)


# ──────────────────────────────────────────────
# Result
# ──────────────────────────────────────────────
class ResultSerializer(serializers.ModelSerializer):
    exam_title = serializers.CharField(source='exam.title', read_only=True)
    exam_year = serializers.IntegerField(source='exam.exam_year', read_only=True)
    subject_name = serializers.CharField(source='exam.subject.name', read_only=True)
    percentage = serializers.FloatField(read_only=True)

    class Meta:
        model = Result
        fields = ['id', 'exam', 'exam_title', 'exam_year', 'subject_name', 'score',
                   'total_questions', 'correct_answers', 'percentage',
                   'time_taken_seconds', 'completed_at']
        read_only_fields = ['student', 'score', 'total_questions', 'correct_answers']


class ResultDetailSerializer(ResultSerializer):
    answers = serializers.JSONField(read_only=True)

    class Meta(ResultSerializer.Meta):
        fields = ResultSerializer.Meta.fields + ['answers']


# ──────────────────────────────────────────────
# Ranking & Badge
# ──────────────────────────────────────────────
class RankingSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    school_name = serializers.CharField(source='school.name', read_only=True, default='')
    city_name = serializers.CharField(source='school.city.name', read_only=True, default='')

    class Meta:
        model = User
        fields = ['id', 'username', 'full_name',
                   'school_name', 'city_name', 'total_score', 'exams_taken']

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username


class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = ['id', 'tier', 'reason', 'awarded_at']


# ──────────────────────────────────────────────
# University & Scholarship
# ──────────────────────────────────────────────
class UniversitySerializer(serializers.ModelSerializer):
    scholarship_count = serializers.IntegerField(source='scholarships.count', read_only=True)

    class Meta:
        model = University
        fields = ['id', 'name', 'location', 'description', 'requirements',
                   'website', 'logo_url', 'is_active', 'scholarship_count']


class ScholarshipSerializer(serializers.ModelSerializer):
    university_name = serializers.CharField(source='university.name', read_only=True, default='')

    class Meta:
        model = Scholarship
        fields = ['id', 'title', 'university', 'university_name', 'description',
                   'eligibility_criteria', 'amount', 'deadline', 'application_url', 'is_active']


class ApplicationSerializer(serializers.ModelSerializer):
    university_name = serializers.CharField(source='university.name', read_only=True, default='')
    scholarship_title = serializers.CharField(source='scholarship.title', read_only=True, default='')

    class Meta:
        model = Application
        fields = ['id', 'university', 'university_name', 'scholarship', 'scholarship_title',
                   'status', 'message', 'applied_at', 'updated_at']
        read_only_fields = ['student', 'status']


# ──────────────────────────────────────────────
# Notification
# ──────────────────────────────────────────────
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'title', 'message', 'notification_type', 'is_read', 'created_at']
        read_only_fields = ['user', 'title', 'message', 'notification_type']
