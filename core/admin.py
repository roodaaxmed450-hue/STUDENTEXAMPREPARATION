"""
Admin configuration for the Student Exam Preparation System.
GC exam practice platform: organized by exam_year and subject only.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, City, School, Subject, Question, Exam, ExamQuestion, Result,
    Badge, University, Scholarship, Application, Notification,
)


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


class StudentInline(admin.TabularInline):
    model = User
    fk_name = 'school'
    extra = 0
    fields = ['username', 'first_name', 'last_name', 'approval_status']
    readonly_fields = ['username', 'first_name', 'last_name']
    can_delete = False
    verbose_name = 'Student'
    verbose_name_plural = 'Students at this school'


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'manager', 'student_count', 'is_active']
    list_filter = ['city', 'is_active']
    search_fields = ['name']
    raw_id_fields = ['manager']
    inlines = [StudentInline]

    def student_count(self, obj):
        return obj.students.count()
    student_count.short_description = 'Students'


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'approval_status', 'school', 'total_score']
    list_filter = ['role', 'approval_status', 'school__city']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Student Info', {
            'fields': ('role', 'approval_status', 'school', 'bio', 'avatar_url', 'total_score', 'exams_taken')
        }),
    )
    actions = ['approve_users', 'reject_users']

    @admin.action(description='Approve selected users')
    def approve_users(self, request, queryset):
        queryset.update(approval_status=User.ApprovalStatus.APPROVED)

    @admin.action(description='Reject selected users')
    def reject_users(self, request, queryset):
        queryset.update(approval_status=User.ApprovalStatus.REJECTED)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['question_text_preview', 'subject', 'difficulty', 'correct_answer', 'created_at']
    list_filter = ['subject', 'difficulty']
    search_fields = ['question_text']
    raw_id_fields = ['created_by']

    def question_text_preview(self, obj):
        return obj.question_text[:80] + '...' if len(obj.question_text) > 80 else obj.question_text
    question_text_preview.short_description = 'Question'


class ExamQuestionInline(admin.TabularInline):
    model = ExamQuestion
    extra = 1
    ordering = ['order']


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'exam_year', 'duration_minutes', 'is_mock', 'is_active']
    list_filter = ['exam_year', 'is_mock', 'is_active', 'subject']
    search_fields = ['title']
    inlines = [ExamQuestionInline]
    raw_id_fields = ['created_by']


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ['student', 'exam', 'score', 'total_questions', 'correct_answers', 'percentage', 'completed_at']
    list_filter = ['exam__exam_year']
    raw_id_fields = ['student', 'exam']
    readonly_fields = ['completed_at']


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ['student', 'tier', 'reason', 'awarded_at']
    list_filter = ['tier']


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'location']


@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display = ['title', 'university', 'amount', 'deadline', 'is_active']
    list_filter = ['is_active', 'university']
    search_fields = ['title']


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['student', 'university', 'scholarship', 'status', 'applied_at']
    list_filter = ['status']
    raw_id_fields = ['student', 'university', 'scholarship']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'notification_type', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read']
    search_fields = ['title', 'message']
    raw_id_fields = ['user']
