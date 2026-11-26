from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'phone_number', 'role', 'is_under_18', 'parent_consent_given', 'is_staff')
    list_filter = ('role', 'is_under_18', 'parent_consent_given', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'phone_number', 'guardian_name', 'guardian_phone')
    ordering = ('username',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Role & Parental Consent Details', {
            'fields': (
                'role',
                'phone_number',
                'is_under_18',
                'parent_consent_given',
                'guardian_name',
                'guardian_phone',
            )
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Role & Parental Consent Details', {
            'fields': (
                'role',
                'phone_number',
                'is_under_18',
                'parent_consent_given',
                'guardian_name',
                'guardian_phone',
            )
        }),
    )
