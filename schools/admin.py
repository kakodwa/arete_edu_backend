from django.contrib import admin
from .models import School, EnrolledStudent, StudentGrade, GradeScaleRule

class StudentGradeInline(admin.TabularInline):
    model = StudentGrade
    extra = 1

class GradeScaleRuleInline(admin.TabularInline):
    model = GradeScaleRule
    extra = 2

@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'curriculum', 'admin_user', 'application_fee', 'subscription_active', 'subscription_expires_at', 'is_verified')
    list_filter = ('city', 'curriculum', 'subscription_active', 'is_verified')
    search_fields = ('name', 'slug', 'city', 'admin_user__username', 'admin_user__phone_number')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('subscription_active', 'is_verified')
    inlines = [GradeScaleRuleInline]
    ordering = ('-created_at',)

@admin.register(GradeScaleRule)
class GradeScaleRuleAdmin(admin.ModelAdmin):
    list_display = ('school', 'min_score', 'max_score', 'grade_label', 'remarks')
    list_filter = ('school',)

@admin.register(EnrolledStudent)
class EnrolledStudentAdmin(admin.ModelAdmin):
    list_display = ('student_id_number', 'first_name', 'last_name', 'school', 'current_grade_level', 'academic_year', 'guardian_phone')
    list_filter = ('school', 'current_grade_level', 'academic_year')
    search_fields = ('first_name', 'last_name', 'student_id_number', 'guardian_phone')
    inlines = [StudentGradeInline]

@admin.register(StudentGrade)
class StudentGradeAdmin(admin.ModelAdmin):
    list_display = ('student', 'class_level', 'subject', 'term', 'academic_year', 'score', 'grade_letter')
    list_filter = ('class_level', 'term', 'academic_year', 'subject')
    search_fields = ('student__first_name', 'student__last_name', 'subject')
