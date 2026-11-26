from django.urls import path
from .views import InitiatePaymentView, PaymentWebhookView, CheckPaymentStatusView

urlpatterns = [
    path('initiate/', InitiatePaymentView.as_view(), name='initiate_payment'),
    path('webhook/', PaymentWebhookView.as_view(), name='payment_webhook'),
    path('status/<str:prn>/', CheckPaymentStatusView.as_view(), name='check_payment_status'),
]
