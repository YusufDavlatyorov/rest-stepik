import subprocess
from rest_framework import viewsets, permissions, status
from django.shortcuts import get_object_or_404
from .pagination import CustomPagination

from .models import Course, Module, Task, Submission, CourseRating, DailyActivity, TestCase, Enrollment, Comment
from .serializers import (
    CourseSerializer, ModuleSerializer, TaskSerializer, 
    SubmissionSerializer, CourseRatingSerializer, DailyActivitySerializer, EnrollmentSerializer
)
from .permission import IsOwnerOrAdmin, IsCourseOwnerOrAdmin

from .serializers import TestCaseSerializer, CommentSerializer

class TestCaseViewSet(viewsets.ModelViewSet):
    queryset = TestCase.objects.all()
    serializer_class = TestCaseSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsCourseOwnerOrAdmin]

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrAdmin]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class ModuleViewSet(viewsets.ModelViewSet):
    queryset = Module.objects.all()
    serializer_class = ModuleSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsCourseOwnerOrAdmin]

class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsCourseOwnerOrAdmin]

import subprocess
from rest_framework.exceptions import PermissionDenied


class SubmissionViewSet(viewsets.ModelViewSet):
    queryset = Submission.objects.all()
    serializer_class = SubmissionSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    pagination_class = CustomPagination

    def get_queryset(self):
        if self.request.user.is_staff:
            return Submission.objects.all()
        return Submission.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        task = serializer.validated_data.get('task')
        course = task.module.course

        is_enrolled = Enrollment.objects.filter(
            user=self.request.user,
            course=course,
            status='active'
        ).exists()

        if not is_enrolled:
            raise PermissionDenied("Вы не записаны на этот курс")

        submission = serializer.save(user=self.request.user)
        test_cases = task.test_cases.all()
        is_correct = True

        for test in test_cases:
            try:
                if submission.language == 'python':
                    cmd = ['python3', '-c', submission.code]
                elif submission.language == 'js':
                    cmd = ['node', '-e', submission.code]
                else:
                    is_correct = False
                    break

                result = subprocess.run(
                    cmd,
                    input=test.input_data,
                    text=True,
                    capture_output=True,
                    timeout=5
                )

                if result.returncode != 0 or result.stdout.strip() != test.expected_output.strip():
                    is_correct = False
                    break

            except subprocess.TimeoutExpired:
                is_correct = False
                break

        submission.status = "Correct" if is_correct else "Wrong"
        submission.save()

        if is_correct:
            self._update_stats(submission)

    def _update_stats(self, submission):
        user = submission.user
        course = submission.task.module.course

        already_solved = Submission.objects.filter(
            user=user, task=submission.task, status="Correct"
        ).exclude(id=submission.id).exists()

        if not already_solved:
            rating, _ = CourseRating.objects.get_or_create(course=course, user=user)
            rating.score += 1
            rating.save()

        activity, _ = DailyActivity.objects.get_or_create(
            user=user, date=submission.created_at.date()
        )
        if not activity.is_solved_today:
            activity.is_solved_today = True
            activity.save()



class CourseRatingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CourseRating.objects.all()
    serializer_class = CourseRatingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        course_id = self.request.query_params.get('course_id')
        if course_id:
            return self.queryset.filter(course_id=course_id).order_by('-score')
        return self.queryset

class DailyActivityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DailyActivity.objects.all()
    serializer_class = DailyActivitySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return DailyActivity.objects.filter(user=self.request.user).order_by('-date')
    

class EnrollmentViewSet(viewsets.ModelViewSet):
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Enrollment.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)  



class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

