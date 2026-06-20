"""
URL configuration for the core app.
Exam browsing flow: exam-years/ -> exam-years/<year>/subjects/ -> exams/
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views

router = DefaultRouter()
router.register(r'cities', views.CityViewSet)
router.register(r'schools', views.SchoolViewSet)
router.register(r'subjects', views.SubjectViewSet)
router.register(r'questions', views.QuestionViewSet)
router.register(r'exams', views.ExamViewSet, basename='exam')
router.register(r'results', views.ResultViewSet, basename='result')
router.register(r'badges', views.BadgeViewSet, basename='badge')
router.register(r'universities', views.UniversityViewSet)
router.register(r'scholarships', views.ScholarshipViewSet)
router.register(r'applications', views.ApplicationViewSet, basename='application')
router.register(r'notifications', views.NotificationViewSet, basename='notification')

urlpatterns = [
    # Auth
    path('auth/register/', views.register_view, name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/profile/', views.profile_view, name='profile'),
    path('auth/profile/update/', views.update_profile_view, name='profile_update'),
    path('auth/change-password/', views.change_password_view, name='change_password'),
    path('auth/approval-status/', views.approval_status_view, name='approval_status'),

    # Approval System (School Manager)
    path('approval/pending-students/', views.pending_students, name='pending_students'),
    path('approval/approve-student/<int:pk>/', views.approve_student, name='approve_student'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Exam Year Browsing (main navigation flow)
    path('exam-years/', views.exam_year_list, name='exam_year_list'),
    path('exam-years/<int:exam_year>/subjects/', views.exam_year_subjects, name='exam_year_subjects'),

    # Rankings
    path('rankings/national/', views.national_ranking, name='national_ranking'),
    path('rankings/school/', views.school_ranking, name='school_ranking'),
    path('rankings/city/', views.city_ranking, name='city_ranking'),
    path('rankings/leaderboard/', views.leaderboard, name='leaderboard'),

    # AI Recommendations
    path('ai/recommendations/', views.ai_recommendations, name='ai_recommendations'),

    # Router (CRUD endpoints)
    path('', include(router.urls)),
]
