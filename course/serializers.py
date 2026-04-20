from rest_framework import serializers
from .models import Course, Module, Task, TestCase, Submission, CourseRating, DailyActivity, Enrollment, Comment
from accounts.models import Users

class TestCaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCase
        fields = ['id','task','input_data', 'expected_output']

class CommentSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source='author.username')

    class Meta:
        model = Comment
        fields = ['id', 'task', 'author', 'text', 'created_at']


class TaskSerializer(serializers.ModelSerializer):
    test_cases = TestCaseSerializer(many=True, read_only=True)
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'module', 'title', 'description', 'task_lang', 'test_cases', 'comments']

class ModuleSerializer(serializers.ModelSerializer):
    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Module
        fields = ['id','course', 'title', 'order', 'tasks']

class CourseSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source='owner.username') 
    modules = ModuleSerializer(many=True, read_only=True) 

    class Meta:
        model = Course
        fields = ['id', 'title', 'owner', 'description','price', 'default_lang', 'created_at', 'modules']

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError('price cant be negative')
        return value  



class SubmissionSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Submission
        fields = ['id', 'task', 'user', 'code', 'language', 'status', 'created_at']
        read_only_fields = ['status', 'user'] 

class CourseRatingSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = CourseRating
        fields = ['user', 'score', 'updated_at']

class DailyActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyActivity
        fields = ['date', 'is_solved_today']

class EnrollmentSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)  

    class Meta:
        model = Enrollment
        fields = ['id', 'course', 'course_title', 'user', 'status', 'enrolled_at']
        read_only_fields = ['user', 'enrolled_at']

    def validate(self, attrs):
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            user = request.user
            course = attrs.get('course')
            if Enrollment.objects.filter(user=user, course=course).exists():
                raise serializers.ValidationError("Вы уже записаны на этот курс")
        return attrs
    

