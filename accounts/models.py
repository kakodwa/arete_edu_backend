from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Platform Superadmin'
        SCHOOL = 'SCHOOL', 'School Administrator'
        CLIENT = 'CLIENT', 'Client (Parent/Student)'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CLIENT)
    phone_number = models.CharField(max_length=20, unique=True)
    is_under_18 = models.BooleanField(default=False)
    parent_consent_given = models.BooleanField(default=False)
    guardian_name = models.CharField(max_length=255, blank=True, null=True)
    guardian_phone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"
