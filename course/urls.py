from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CourseViewSet, ModuleViewSet, TaskViewSet, 
    SubmissionViewSet, CourseRatingViewSet, DailyActivityViewSet, TestCaseViewSet, EnrollmentViewSet,
    CommentViewSet
)

router = DefaultRouter()
router.register(r'courses', CourseViewSet)
router.register(r'modules', ModuleViewSet)
router.register(r'tasks', TaskViewSet)
router.register(r'submissions', SubmissionViewSet)
router.register(r'ratings', CourseRatingViewSet, basename='ratings')
router.register(r'activities', DailyActivityViewSet, basename='activities')
router.register(r'test-cases', TestCaseViewSet)
router.register(r'enrollments', EnrollmentViewSet, basename='enrollment')
router.register(r'comments', CommentViewSet)


urlpatterns = [
    path('', include(router.urls)),
]
