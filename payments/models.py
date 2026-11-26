import secrets
from django.db import models
from admissions.models import Application

class PaymentTransaction(models.Model):
    METHOD_CHOICES = (
        ('AIRTEL_MONEY', 'Airtel Money'),
        ('TNM_MPAMBA', 'TNM Mpamba'),
        ('BANK_PRN', 'Bank Deposit via PRN'),
    )
    STATUS_CHOICES = (
        ('PENDING', 'Pending Payment'),
        ('SUCCESSFUL', 'Successful'),
        ('FAILED', 'Failed'),
    )
    prn = models.CharField(max_length=32, unique=True, db_index=True)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='payments')
    phone_number = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=12, decimal_places=2) # in MWK
    convenience_fee = models.DecimalField(max_digits=8, decimal_places=2, default=500.0) # Platform convenience fee
    total_payable = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    gateway_reference = models.CharField(max_length=120, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @classmethod
    def generate_prn(cls):
        return f"ART-{secrets.token_hex(4).upper()}"
