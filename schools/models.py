from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import secrets


class School(models.Model):
    admin_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='administered_schools')
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    city = models.CharField(max_length=100) # Lilongwe, Blantyre, Zomba, Mzuzu
    address = models.TextField(blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    curriculum = models.CharField(max_length=100) # MANEB, Cambridge, IB
    overview = models.TextField()
    exam_performance_summary = models.TextField(blank=True)
    annual_tuition_min = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    annual_tuition_max = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    application_fee = models.DecimalField(max_digits=10, decimal_places=2, default=15000.0) # in MWK
    logo = models.ImageField(upload_to='school_logos/', blank=True, null=True)
    is_verified = models.BooleanField(default=False)

    # Monthly Subscription Feature (MWK 5,000 / month)
    subscription_active = models.BooleanField(default=False)
    monthly_subscription_fee = models.DecimalField(max_digits=10, decimal_places=2, default=5000.0) # MWK 5,000 / mo
    subscription_expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_subscription_valid(self):
        if self.subscription_active and self.subscription_expires_at:
            return self.subscription_expires_at >= timezone.now()
        return False

    def activate_subscription_one_month(self):
        now = timezone.now()
        if self.subscription_expires_at and self.subscription_expires_at > now:
            self.subscription_expires_at += timedelta(days=30)
        else:
            self.subscription_expires_at = now + timedelta(days=30)
        self.subscription_active = True
        self.save()

    def __str__(self):
        return self.name


class GradeScaleRule(models.Model):
    # School Admin custom grading settings (e.g. 80-100% -> '1' or 'A*', 70-79% -> '2' or 'A', etc.)
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='grade_scales')
    min_score = models.DecimalField(max_digits=5, decimal_places=2, help_text="e.g. 80.00")
    max_score = models.DecimalField(max_digits=5, decimal_places=2, help_text="e.g. 100.00")
    grade_label = models.CharField(max_length=10, help_text="e.g. 1, A*, Distinction")
    remarks = models.CharField(max_length=100, blank=True, help_text="e.g. Excellent")

    class Meta:
        ordering = ['-min_score']

    def __str__(self):
        return f"{self.school.name}: {self.min_score}% - {self.max_score}% => {self.grade_label}"



class EnrolledStudent(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='enrolled_students')
    user_account = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='enrolments')
    student_id_number = models.CharField(max_length=50, blank=True, help_text="Auto-generated if left blank")
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    current_grade_level = models.CharField(max_length=50)
    academic_year = models.CharField(max_length=20, default="2026/2027")
    guardian_name = models.CharField(max_length=255, blank=True)
    guardian_phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('school', 'student_id_number')

    def save(self, *args, **kwargs):
        if not self.student_id_number:
            year = timezone.now().year
            self.student_id_number = f"STU-{year}-{secrets.token_hex(3).upper()}"
        super().save(*args, **kwargs)


class StudentGrade(models.Model):
    TERM_CHOICES = (
        ('TERM_1', 'Term 1'),
        ('TERM_2', 'Term 2'),
        ('TERM_3', 'Term 3'),
        ('SEMESTER_1', 'Semester 1'),
        ('SEMESTER_2', 'Semester 2'),
        ('MOCK', 'National Mock Exams'),
        ('FINAL', 'Final Promotional Exam'),
    )

    student = models.ForeignKey(EnrolledStudent, on_delete=models.CASCADE, related_name='grades')
    class_level = models.CharField(max_length=50, default="Form 1", help_text="e.g. Form 1, Form 2, Standard 8")
    subject = models.CharField(max_length=100, help_text="e.g., Mathematics, English, Biology, Physical Science")
    term = models.CharField(max_length=20, choices=TERM_CHOICES, default='TERM_1')
    academic_year = models.CharField(max_length=20, default="2026/2027")
    score = models.DecimalField(max_digits=5, decimal_places=2, help_text="Score out of 100")
    grade_letter = models.CharField(max_length=10, blank=True)
    teacher_remarks = models.CharField(max_length=255, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # 1. First check if School has custom grading scale rules configured
        rules = GradeScaleRule.objects.filter(school=self.student.school)
        matched_rule = False
        s = float(self.score)

        if rules.exists():
            for r in rules:
                if float(r.min_score) <= s <= float(r.max_score):
                    self.grade_letter = r.grade_label
                    if not self.teacher_remarks and r.remarks:
                        self.teacher_remarks = r.remarks
                    matched_rule = True
                    break

        # 2. Fallback to default curriculum grading if no custom rule matched
        if not matched_rule and not self.grade_letter:
            if s >= 80:
                self.grade_letter = '1' if 'MANEB' in self.student.school.curriculum else 'A*'
            elif s >= 70:
                self.grade_letter = '2' if 'MANEB' in self.student.school.curriculum else 'A'
            elif s >= 60:
                self.grade_letter = '3' if 'MANEB' in self.student.school.curriculum else 'B'
            elif s >= 50:
                self.grade_letter = '5' if 'MANEB' in self.student.school.curriculum else 'C'
            else:
                self.grade_letter = '9' if 'MANEB' in self.student.school.curriculum else 'F'
                
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.first_name} - {self.class_level} - {self.term} - {self.subject}: {self.score}% ({self.grade_letter})"
