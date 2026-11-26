from django.contrib import admin
from .models import PaymentTransaction

@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ('prn', 'application', 'phone_number', 'amount', 'convenience_fee', 'total_payable', 'method', 'status', 'created_at')
    list_filter = ('status', 'method', 'created_at')
    search_fields = ('prn', 'phone_number', 'gateway_reference', 'application__id', 'application__applicant__username')
    list_editable = ('status',)
    readonly_fields = ('prn', 'created_at', 'updated_at')
    ordering = ('-created_at',)
