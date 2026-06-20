"""
Views for the Student Exam Preparation System.
GC exam practice platform: organized by exam_year and subject only.
Flow: Login -> See past GC exam years -> Select year -> See subjects -> Start exam
"""
import random
from rest_framework import viewsets, status, permissions, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Q
from django.utils import timezone

from .models import (
    City, School, Subject, Question, Exam, ExamQuestion, Result,
    Badge, University, Scholarship, Application, Notification,
)
from .serializers import (
    RegisterSerializer, UserSerializer, ChangePasswordSerializer,
    PendingStudentSerializer,
    CitySerializer, SchoolSerializer, SchoolListSerializer,
    SubjectSerializer, QuestionSerializer, QuestionListSerializer,
    ExamListSerializer, ExamDetailSerializer, ExamSubmitSerializer,
    ResultSerializer, ResultDetailSerializer,
    RankingSerializer, BadgeSerializer,
    UniversitySerializer, ScholarshipSerializer, ApplicationSerializer,
    NotificationSerializer,
)

User = get_user_model()


# ──────────────────────────────────────────────
# Custom Permissions
# ──────────────────────────────────────────────
class IsAdminOrReadOnly(permissions.BasePermission):
    """Admin can write, everyone else read-only"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_staff


class IsSchoolManager(permissions.BasePermission):
    """Only school managers can access"""
    def has_permission(self, request, view):
        return (request.user and request.user.is_authenticated
                and request.user.role == User.Role.SCHOOL_MANAGER)


class IsApprovedStudent(permissions.BasePermission):
    """Only approved users can access system features"""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role in [User.Role.ADMIN, User.Role.SCHOOL_MANAGER]:
            return True
        return request.user.approval_status == User.ApprovalStatus.APPROVED


class IsApprovedOrReadOnly(permissions.BasePermission):
    """Approved users can do everything; unapproved can only read public data"""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role in [User.Role.ADMIN, User.Role.SCHOOL_MANAGER]:
            return True
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.approval_status == User.ApprovalStatus.APPROVED


# ──────────────────────────────────────────────
# Auth Views
# ──────────────────────────────────────────────
@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.create(serializer.validated_data)
    return Response({
        "user": UserSerializer(user).data,
        "message": "Registration successful. Your account is pending approval by your school manager."
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def profile_view(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(['PUT'])
def update_profile_view(request):
    serializer = UserSerializer(request.user, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@api_view(['POST'])
def change_password_view(request):
    serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
    serializer.is_valid(raise_exception=True)
    request.user.set_password(serializer.validated_data['new_password'])
    request.user.save()
    return Response({"message": "Password changed successfully."})


# ──────────────────────────────────────────────
# Approval System
# ──────────────────────────────────────────────
@api_view(['GET'])
@permission_classes([IsSchoolManager])
def pending_students(request):
    """School Manager: View pending students from their school"""
    manager = request.user
    school = manager.managed_school.first()
    if not school:
        return Response({"error": "You are not assigned to any school."},
                        status=status.HTTP_403_FORBIDDEN)
    pending = User.objects.filter(
        school=school,
        approval_status=User.ApprovalStatus.PENDING,
        role=User.Role.STUDENT,
    ).order_by('-date_joined')
    serializer = PendingStudentSerializer(pending, many=True)
    return Response({'results': serializer.data})


@api_view(['POST'])
@permission_classes([IsSchoolManager])
def approve_student(request, pk):
    """School Manager: Approve a pending student from their school"""
    manager = request.user
    school = manager.managed_school.first()
    if not school:
        return Response({"error": "You are not assigned to any school."},
                        status=status.HTTP_403_FORBIDDEN)

    try:
        student = User.objects.get(pk=pk, school=school, role=User.Role.STUDENT)
    except User.DoesNotExist:
        return Response({"error": "Student not found in your school."},
                        status=status.HTTP_404_NOT_FOUND)

    action = request.data.get('action', 'approve')
    if action == 'reject':
        student.approval_status = User.ApprovalStatus.REJECTED
        student.save()
        Notification.objects.create(
            user=student,
            title="Application Rejected",
            message=f"Your registration at {school.name} has been rejected.",
            notification_type=Notification.Type.APPROVAL_UPDATE,
        )
        return Response({"message": f"Student {student.username} has been rejected."})
    else:
        student.approval_status = User.ApprovalStatus.APPROVED
        student.save()
        Notification.objects.create(
            user=student,
            title="Application Approved",
            message=f"Your registration at {school.name} has been approved! You can now access the system.",
            notification_type=Notification.Type.APPROVAL_UPDATE,
        )
        return Response({"message": f"Student {student.username} has been approved."})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def approval_status_view(request):
    """Check current user's approval status"""
    user = request.user
    return Response({
        'approval_status': user.approval_status,
        'approval_status_display': user.get_approval_status_display(),
        'role': user.role,
        'is_approved': user.is_approved,
    })


# ──────────────────────────────────────────────
# City & School Views
# ──────────────────────────────────────────────
class CityViewSet(viewsets.ModelViewSet):
    queryset = City.objects.all()
    serializer_class = CitySerializer
    pagination_class = None  # Small list, no pagination (needed for dropdowns)

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [AllowAny()]


class SchoolViewSet(viewsets.ModelViewSet):
    queryset = School.objects.select_related('city', 'manager').all()
    filterset_fields = ['city', 'is_active']
    search_fields = ['name']
    pagination_class = None  # Small list, no pagination (needed for dropdowns)

    def get_serializer_class(self):
        if self.action == 'list':
            return SchoolListSerializer
        return SchoolSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        # List/retrieve allowed without auth (needed for registration dropdown)
        return [AllowAny()]

# ──────────────────────────────────────────────
# Exam Year Browsing (main navigation flow)
# ──────────────────────────────────────────────
@api_view(['GET'])
@permission_classes([AllowAny])
def exam_year_list(request):
    """List all available GC exam years with subject/exam counts.
    This is the main entry point: Login -> See past GC exam years.
    """
    exams = Exam.objects.filter(is_active=True)
    years = exams.values_list('exam_year', flat=True).distinct().order_by('-exam_year')

    result = []
    for yr in years:
        year_exams = exams.filter(exam_year=yr)
        subject_names = list(year_exams.values_list('subject__name', flat=True).distinct().order_by('subject__name'))
        result.append({
            'exam_year': yr,
            'exam_count': year_exams.count(),
            'subject_count': len(subject_names),
            'subjects': subject_names,
        })

    return Response(result)


@api_view(['GET'])
@permission_classes([AllowAny])
def exam_year_subjects(request, exam_year):
    """Get all subjects and their exams for a specific GC exam year.
    Flow: Select year -> See subjects for that exam year.
    """
    exams = Exam.objects.filter(exam_year=exam_year, is_active=True).select_related('subject')

    if not exams.exists():
        return Response({"error": f"No exams found for year {exam_year}."},
                        status=status.HTTP_404_NOT_FOUND)

    # Group by subject
    subjects = exams.values('subject__id', 'subject__name').annotate(
        exam_count=Count('id')
    ).order_by('subject__name')

    result = []
    for s in subjects:
        subject_exams = exams.filter(subject_id=s['subject__id'])
        result.append({
            'subject_id': s['subject__id'],
            'subject_name': s['subject__name'],
            'exam_count': s['exam_count'],
            'exams': ExamListSerializer(subject_exams, many=True).data,
        })

    return Response({
        'exam_year': exam_year,
        'subjects': result,
    })


# ──────────────────────────────────────────────
# Subject Views
# ──────────────────────────────────────────────
class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    filterset_fields = []
    search_fields = ['name']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        # List/retrieve allowed without auth (needed for registration dropdown)
        return [AllowAny()]

# ──────────────────────────────────────────────
# Question Views
# ──────────────────────────────────────────────
class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.select_related('subject', 'created_by').all()
    filterset_fields = ['subject', 'difficulty']
    search_fields = ['question_text']

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve'] and not (self.request.user.is_authenticated and self.request.user.is_staff):
            return QuestionListSerializer
        return QuestionSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        # List/retrieve allowed without auth (needed for registration dropdown)
        return [AllowAny()]

# ──────────────────────────────────────────────
# Exam Views
# ──────────────────────────────────────────────
class ExamViewSet(viewsets.ModelViewSet):
    queryset = Exam.objects.select_related('subject', 'created_by').all()
    filterset_fields = ['exam_year', 'subject', 'is_mock', 'is_active']
    search_fields = ['title']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ExamDetailSerializer
        return ExamListSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        # List/retrieve allowed without auth (needed for registration dropdown)
        return [AllowAny()]
    @action(detail=True, methods=['get'], url_path='start')
    def start_exam(self, request, pk=None):
        """Get exam questions - randomized for mock exams"""
        exam = self.get_object()
        if not exam.is_active:
            return Response({"error": "This exam is not available."},
                            status=status.HTTP_400_BAD_REQUEST)

        if request.user.role == User.Role.STUDENT and not request.user.is_approved:
            return Response({"error": "Your account must be approved to take exams."},
                            status=status.HTTP_403_FORBIDDEN)

        exam_questions = ExamQuestion.objects.filter(exam=exam).select_related('question')

        if exam.is_mock:
            eq_list = list(exam_questions)
            random.shuffle(eq_list)
            from .serializers import ExamQuestionSerializer as EQSer
            serializer = ExamDetailSerializer(exam, context={'request': request})
            data = serializer.data
            data['exam_questions'] = EQSer(eq_list, many=True).data
            return Response(data)

        serializer = ExamDetailSerializer(exam, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='submit')
    def submit_exam(self, request, pk=None):
        """Submit exam answers and auto-score"""
        exam = self.get_object()
        student = request.user

        if student.role == User.Role.STUDENT and not student.is_approved:
            return Response({"error": "Your account must be approved to submit exams."},
                            status=status.HTTP_403_FORBIDDEN)

        if Result.objects.filter(student=student, exam=exam).exists():
            return Response({"error": "You have already submitted this exam."},
                            status=status.HTTP_400_BAD_REQUEST)

        serializer = ExamSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        answers = {str(a['question_id']): a['answer'] for a in serializer.validated_data['answers']}
        time_taken = serializer.validated_data.get('time_taken_seconds', 0)

        exam_question_ids = set(
            ExamQuestion.objects.filter(exam=exam).values_list('question_id', flat=True)
        )
        correct = 0
        total = len(exam_question_ids)

        for qid in exam_question_ids:
            if answers.get(str(qid), '').upper() == Question.objects.get(id=qid).correct_answer:
                correct += 1

        score = (correct / total * 100) if total > 0 else 0

        result = Result.objects.create(
            student=student,
            exam=exam,
            score=score,
            total_questions=total,
            correct_answers=correct,
            time_taken_seconds=time_taken,
            answers=answers,
        )

        student.exams_taken += 1
        student.total_score = Result.objects.filter(student=student).aggregate(
            avg=Avg('score')
        )['avg'] or 0
        student.save(update_fields=['exams_taken', 'total_score'])

        _award_badge_if_earned(student)

        return Response(ResultDetailSerializer(result).data, status=status.HTTP_201_CREATED)


# ──────────────────────────────────────────────
# Result Views
# ──────────────────────────────────────────────
class ResultViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ResultSerializer
    filterset_fields = ['exam']
    ordering_fields = ['score', 'completed_at']

    def get_queryset(self):
        return Result.objects.filter(student=self.request.user).select_related('exam')

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ResultDetailSerializer
        return ResultSerializer

    @action(detail=False, methods=['get'], url_path='analytics')
    def analytics(self, request):
        """Get performance analytics for the current student"""
        student = request.user
        results = Result.objects.filter(student=student).select_related('exam__subject')

        if not results.exists():
            return Response({
                "total_exams": 0, "average_score": 0,
                "subject_performance": [], "weak_subjects": [], "score_trend": [],
            })

        total_exams = results.count()
        average_score = results.aggregate(avg=Avg('score'))['avg']
        subject_perf = results.values('exam__subject__name').annotate(
            avg_score=Avg('score'), count=Count('id')
        ).order_by('-avg_score')
        weak = [s for s in subject_perf if s['avg_score'] < 50]
        trend = results.order_by('completed_at').values('completed_at', 'score')[:10]

        return Response({
            "total_exams": total_exams,
            "average_score": round(average_score, 1),
            "subject_performance": list(subject_perf),
            "weak_subjects": weak,
            "score_trend": list(trend),
        })


# ──────────────────────────────────────────────
# Ranking Views
# ──────────────────────────────────────────────
@api_view(['GET'])
def national_ranking(request):
    students = User.objects.filter(role='student', approval_status='approved', exams_taken__gt=0).order_by('-total_score')
    return _paginate_and_rank(request, students)


@api_view(['GET'])
def school_ranking(request):
    school_id = request.query_params.get('school')
    if school_id:
        students = User.objects.filter(role='student', approval_status='approved', school_id=school_id, exams_taken__gt=0).order_by('-total_score')
    else:
        school = request.user.school
        students = User.objects.filter(role='student', approval_status='approved', school=school, exams_taken__gt=0).order_by('-total_score')
    return _paginate_and_rank(request, students)


@api_view(['GET'])
def city_ranking(request):
    city_id = request.query_params.get('city')
    if city_id:
        students = User.objects.filter(role='student', approval_status='approved', school__city_id=city_id, exams_taken__gt=0).order_by('-total_score')
    else:
        city = request.user.school.city if request.user.school else None
        if not city:
            return Response({"error": "No city associated with your account."},
                            status=status.HTTP_400_BAD_REQUEST)
        students = User.objects.filter(role='student', approval_status='approved', school__city=city, exams_taken__gt=0).order_by('-total_score')
    return _paginate_and_rank(request, students)


@api_view(['GET'])
def leaderboard(request):
    """Top 10 students nationally"""
    students = User.objects.filter(role='student', approval_status='approved', exams_taken__gt=0).order_by('-total_score')[:10]
    serializer = RankingSerializer(students, many=True)
    data = serializer.data
    for i, item in enumerate(data):
        item['rank'] = i + 1
    return Response(data)


def _paginate_and_rank(request, queryset):
    from rest_framework.pagination import PageNumberPagination
    paginator = PageNumberPagination()
    page = paginator.paginate_queryset(queryset, request)
    start_rank = (paginator.page.number - 1) * paginator.page_size + 1 if paginator.page else 1
    serializer = RankingSerializer(page, many=True)
    data = serializer.data
    for i, item in enumerate(data):
        item['rank'] = start_rank + i
    return paginator.get_paginated_response(data)


# ──────────────────────────────────────────────
# Badge Views
# ──────────────────────────────────────────────
class BadgeViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = BadgeSerializer

    def get_queryset(self):
        return Badge.objects.filter(student=self.request.user)


# ──────────────────────────────────────────────
# University Views
# ──────────────────────────────────────────────
class UniversityViewSet(viewsets.ModelViewSet):
    queryset = University.objects.all()
    serializer_class = UniversitySerializer
    filterset_fields = ['location', 'is_active']
    search_fields = ['name']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        # List/retrieve allowed without auth (needed for registration dropdown)
        return [AllowAny()]

# ──────────────────────────────────────────────
# Scholarship Views
# ──────────────────────────────────────────────
class ScholarshipViewSet(viewsets.ModelViewSet):
    queryset = Scholarship.objects.all()
    serializer_class = ScholarshipSerializer
    filterset_fields = ['university', 'is_active']
    search_fields = ['title']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        # List/retrieve allowed without auth (needed for registration dropdown)
        return [AllowAny()]

# ──────────────────────────────────────────────
# Application Views
# ──────────────────────────────────────────────
class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    filterset_fields = ['status', 'university', 'scholarship']

    def get_queryset(self):
        if self.request.user.is_staff:
            return Application.objects.all()
        return Application.objects.filter(student=self.request.user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [IsAuthenticated()]


# ──────────────────────────────────────────────
# Notification Views
# ──────────────────────────────────────────────
class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    filterset_fields = ['notification_type', 'is_read']

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'], url_path='mark-read')
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({"message": "Notification marked as read."})

    @action(detail=False, methods=['post'], url_path='mark-all-read')
    def mark_all_read(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({"message": "All notifications marked as read."})


# ──────────────────────────────────────────────
# Dashboard View
# ──────────────────────────────────────────────
@api_view(['GET'])
def dashboard(request):
    """Student dashboard: summary stats, recent results, notifications, available exam years"""
    student = request.user

    if student.role == User.Role.STUDENT and not student.is_approved:
        return Response({
            "error": "Your account is pending approval.",
            "approval_status": student.approval_status,
        }, status=status.HTTP_403_FORBIDDEN)

    recent_results = Result.objects.filter(student=student).select_related('exam')[:5]
    unread_notifications = Notification.objects.filter(user=student, is_read=False).count()

    subject_perf = Result.objects.filter(student=student).values(
        'exam__subject__name'
    ).annotate(avg_score=Avg('score')).order_by('-avg_score')[:5]

    # Available exam years for the dashboard
    available_years = list(
        Exam.objects.filter(is_active=True)
        .values_list('exam_year', flat=True)
        .distinct()
        .order_by('-exam_year')
    )

    return Response({
        "user": UserSerializer(student).data,
        "exams_taken": student.exams_taken,
        "average_score": round(student.total_score, 1),
        "recent_results": ResultSerializer(recent_results, many=True).data,
        "unread_notifications": unread_notifications,
        "subject_performance": list(subject_perf),
        "available_exam_years": available_years,
    })


# ──────────────────────────────────────────────
# Helper: Award badges
# ──────────────────────────────────────────────
def _award_badge_if_earned(student):
    """Award badges based on performance thresholds"""
    avg = student.total_score

    if student.exams_taken < 3:
        return

    existing_tiers = set(student.badges.values_list('tier', flat=True))

    if avg >= 90 and 'gold' not in existing_tiers:
        Badge.objects.create(student=student, tier='gold', reason=f"Average score {avg:.0f}%")
    elif avg >= 75 and 'silver' not in existing_tiers:
        Badge.objects.create(student=student, tier='silver', reason=f"Average score {avg:.0f}%")
    elif avg >= 60 and 'bronze' not in existing_tiers:
        Badge.objects.create(student=student, tier='bronze', reason=f"Average score {avg:.0f}%")


# ──────────────────────────────────────────────
# AI Recommendations
# ──────────────────────────────────────────────
@api_view(['GET'])
def ai_recommendations(request):
    """Simple rule-based study recommendations"""
    student = request.user
    results = Result.objects.filter(student=student).select_related('exam__subject')

    if not results.exists():
        return Response({"recommendations": ["Take some exams to get personalized recommendations!"]})

    weak = results.values('exam__subject__name').annotate(
        avg_score=Avg('score')
    ).filter(avg_score__lt=60).order_by('avg_score')

    recommendations = []
    for w in weak:
        recommendations.append(
            f"Focus on {w['exam__subject__name']}: your average is {w['avg_score']:.0f}%. "
            f"Try practicing more questions in this subject."
        )

    if student.total_score >= 80:
        recommendations.append("Your performance is strong! Consider applying to top-tier universities.")
    elif student.total_score >= 60:
        recommendations.append("Good progress! Look into universities that match your current performance level.")

    if not recommendations:
        recommendations.append("Great job! Keep up the consistent performance.")

    return Response({"recommendations": recommendations})
