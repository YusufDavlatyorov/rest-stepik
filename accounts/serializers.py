from rest_framework import serializers
from .models import Users,Profile

class RegisterUser(serializers.ModelSerializer):
    class Meta:
        model=Users
        fields=['username','password']
        extra_kwargs={
            'password':{'write_only':True}
        }
    def create(self, validated_data):
        return Users.objects.create_user(**validated_data)
    


from rest_framework import serializers
from django.utils import timezone
from course.models import Submission, Course, DailyActivity

class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')
    full_name = serializers.SerializerMethodField()
    solved_tasks_count = serializers.SerializerMethodField()
    active_courses = serializers.SerializerMethodField() 
    total_days_active = serializers.SerializerMethodField()
    current_streak = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = [
            'username', 'full_name', 'avatar', 'bio', 
            'solved_tasks_count', 'active_courses', 
            'total_days_active', 'current_streak'
        ]

        read_only_fields = [
            'username', 'full_name', 'solved_tasks_count', 
            'active_courses', 'total_days_active', 'current_streak'
        ]

    def get_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username

    def get_solved_tasks_count(self, obj):
        return Submission.objects.filter(
            user=obj.user, 
            status='Correct'
        ).values('task').distinct().count()

    def get_active_courses(self, obj):
        return Course.objects.filter(
            modules__tasks__submission__user=obj.user
        ).distinct().values_list('title', flat=True)

    def get_total_days_active(self, obj):
        return DailyActivity.objects.filter(user=obj.user).count()

    def get_current_streak(self, obj):
        today = timezone.now().date()
        activities = list(DailyActivity.objects.filter(
            user=obj.user
        ).order_by('-date').values_list('date', flat=True))
        
        if not activities:
            return 0
        
        if (today - activities[0]).days > 1:
            return 0
            
        streak = 0
        current_check_date = activities[0]
        
        for activity_date in activities:
            if (current_check_date - activity_date).days <= 1:
                streak += 1
                current_check_date = activity_date 
            else:
                break 
        return streak


