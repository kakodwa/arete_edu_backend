import uuid
from django.db import models
from django.conf import settings
from schools.models import School

class Application(models.Model):
    STATUS_CHOICES = (
        ('PENDING_FEE', 'Pending Application Fee'),
        ('FEE_PAID', 'Application Fee Paid'),
        ('EXAM_READY', 'Ready for Entrance Exam'),
        ('EXAM_COMPLETED', 'Exam Completed & Submitted'),
        ('UNDER_REVIEW', 'Under Review by School Admin'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications')
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='applications')
    desired_grade = models.CharField(max_length=50)
    previous_school = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='PENDING_FEE')
    submission_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.applicant.username} -> {self.school.name} ({self.status})"
