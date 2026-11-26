from django.contrib import admin
from .models import Application

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('id', 'applicant', 'school', 'desired_grade', 'status', 'created_at')
    list_filter = ('status', 'school', 'desired_grade', 'created_at')
    search_fields = ('id', 'applicant__username', 'applicant__phone_number', 'school__name')
    list_editable = ('status',)
    ordering = ('-created_at',)
    readonly_fields = ('id', 'created_at', 'updated_at')
