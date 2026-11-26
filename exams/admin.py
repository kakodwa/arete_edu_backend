from django.contrib import admin
from .models import QuestionBank, ExamSession, ExamResponse

class ExamResponseInline(admin.TabularInline):
    model = ExamResponse
    extra = 0
    readonly_fields = ('question', 'selected_option', 'essay_text', 'is_correct', 'manual_score')
    can_delete = False

@admin.register(QuestionBank)
class QuestionBankAdmin(admin.ModelAdmin):
    list_display = ('school', 'subject', 'grade_level', 'question_type', 'correct_option', 'points')
    list_filter = ('school', 'subject', 'grade_level', 'question_type')
    search_fields = ('text', 'school__name', 'subject')
    ordering = ('school', 'subject', 'grade_level')

@admin.register(ExamSession)
class ExamSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'application', 'is_started', 'is_submitted', 'total_score', 'tamper_event_count', 'started_at', 'submitted_at')
    list_filter = ('is_started', 'is_submitted', 'application__school')
    search_fields = ('application__id', 'application__applicant__username', 'application__school__name')
    readonly_fields = ('created_at', 'started_at', 'submitted_at')
    inlines = [ExamResponseInline]
    ordering = ('-created_at',)

@admin.register(ExamResponse)
class ExamResponseAdmin(admin.ModelAdmin):
    list_display = ('session', 'question', 'selected_option', 'is_correct', 'manual_score')
    list_filter = ('is_correct', 'question__school', 'question__subject')
    search_fields = ('session__application__applicant__username', 'question__text')
