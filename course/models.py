from django.db import models
from accounts.models import Users

class Course(models.Model):
    LANG_CHOICES = [
        ('python', 'Python'),
        ('cpp', 'C++'),
        ('js', 'JavaScript'),
    ]
    title = models.CharField(max_length=200)
    owner = models.ForeignKey(Users, on_delete=models.CASCADE, related_name='owned_courses')
    description = models.TextField()
    price=models.DecimalField(max_digits=8, decimal_places=2)
    default_lang = models.CharField(max_length=20, choices=LANG_CHOICES, default='python')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Enrollment(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    user = models.ForeignKey(Users, on_delete=models.CASCADE, related_name='enrollments')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('course', 'user')  

    def __str__(self):
        return f"{self.user} → {self.course}"
    
class Module(models.Model):
    course = models.ForeignKey(Course, related_name='modules', on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0) 

class Task(models.Model):
    module = models.ForeignKey(Module, related_name='tasks', on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    task_lang = models.CharField(max_length=20, blank=True, null=True) 

class TestCase(models.Model):
    task = models.ForeignKey(Task, related_name='test_cases', on_delete=models.CASCADE)
    input_data = models.TextField(blank=True, default="")
    expected_output = models.TextField()

class Submission(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    user = models.ForeignKey(Users, on_delete=models.CASCADE)
    code = models.TextField()
    language = models.CharField(max_length=20) 
    status = models.CharField(max_length=20, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

class CourseRating(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='rankings')
    user = models.ForeignKey(Users, on_delete=models.CASCADE)
    score = models.IntegerField(default=0)  
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('course', 'user') 
        ordering = ['-score'] 

class DailyActivity(models.Model):
    user = models.ForeignKey(Users, on_delete=models.CASCADE, related_name='daily_stats')
    date = models.DateField(auto_now_add=True) 
    is_solved_today = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'date')

class Comment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(Users, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


