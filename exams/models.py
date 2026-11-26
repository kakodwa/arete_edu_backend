from django.db import models
from django.conf import settings
from schools.models import School
from admissions.models import Application

class QuestionBank(models.Model):
    QUESTION_TYPES = (
        ('MCQ', 'Multiple Choice'),
        ('ESSAY', 'Short Written Essay'),
    )
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='questions')
    grade_level = models.CharField(max_length=50)
    subject = models.CharField(max_length=100) # Mathematics, English, General Science
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES, default='MCQ')
    text = models.TextField()
    option_a = models.CharField(max_length=255, blank=True, null=True)
    option_b = models.CharField(max_length=255, blank=True, null=True)
    option_c = models.CharField(max_length=255, blank=True, null=True)
    option_d = models.CharField(max_length=255, blank=True, null=True)
    correct_option = models.CharField(max_length=1, blank=True, null=True) # A, B, C, or D
    points = models.IntegerField(default=1)

class ExamSession(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='exam_session')
    is_started = models.BooleanField(default=False)
    is_submitted = models.BooleanField(default=False)
    started_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    total_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    tamper_event_count = models.IntegerField(default=0) # Tab switches, backgrounding events
    created_at = models.DateTimeField(auto_now_add=True)

class ExamResponse(models.Model):
    session = models.ForeignKey(ExamSession, on_delete=models.CASCADE, related_name='responses')
    question = models.ForeignKey(QuestionBank, on_delete=models.CASCADE)
    selected_option = models.CharField(max_length=10, blank=True, null=True)
    essay_text = models.TextField(blank=True, null=True)
    is_correct = models.BooleanField(default=False)
    manual_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
