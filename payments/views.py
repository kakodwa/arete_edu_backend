from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import PaymentTransaction
from admissions.models import Application

class InitiatePaymentView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        application_id = request.data.get('application_id')
        method = request.data.get('method', 'AIRTEL_MONEY')
        phone_number = request.data.get('phone_number', request.user.phone_number)

        try:
            app = Application.objects.get(id=application_id, applicant=request.user)
        except Application.DoesNotExist:
            return Response({'error': 'Application not found'}, status=404)

        school_fee = app.school.application_fee
        convenience_fee = 500.00 # MWK
        total = school_fee + convenience_fee
        prn_code = PaymentTransaction.generate_prn()

        transaction = PaymentTransaction.objects.create(
            prn=prn_code,
            application=app,
            phone_number=phone_number,
            amount=school_fee,
            convenience_fee=convenience_fee,
            total_payable=total,
            method=method,
            status='PENDING'
        )

        # In production, dispatch USSD Push prompt to Airtel Africa API or TNM Mpamba gateway here.
        # e.g., requests.post('https://openapi.airtel.africa/merchant/v1/payments/', ...)

        return Response({
            'message': 'Payment initiated. Please check your phone for USSD prompt or pay via Bank PRN.',
            'prn': transaction.prn,
            'total_payable': str(transaction.total_payable),
            'method': transaction.method,
            'status': transaction.status
        }, status=status.HTTP_201_CREATED)

class PaymentWebhookView(APIView):
    # Public endpoint called by Malawian Payment Aggregator (PayChangu, Airtel, TNM)
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        data = request.data
        prn = data.get('prn') or data.get('tx_ref')
        status_code = data.get('status') # e.g., 'SUCCESS', 'COMPLETED'
        gateway_tx_id = data.get('transaction_id')

        try:
            transaction = PaymentTransaction.objects.get(prn=prn)
            if status_code in ['SUCCESS', 'successful', 'COMPLETED'] and transaction.status != 'SUCCESSFUL':
                transaction.status = 'SUCCESSFUL'
                transaction.gateway_reference = gateway_tx_id
                transaction.save()

                # Transition student application to EXAM_READY
                app = transaction.application
                app.status = 'EXAM_READY'
                app.save()

            return Response({'status': 'verified'}, status=status.HTTP_200_OK)
        except PaymentTransaction.DoesNotExist:
            return Response({'error': 'Transaction PRN not found'}, status=status.HTTP_404_NOT_FOUND)

class CheckPaymentStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, prn):
        try:
            tx = PaymentTransaction.objects.get(prn=prn, application__applicant=request.user)
            return Response({
                'prn': tx.prn,
                'status': tx.status,
                'application_status': tx.application.status
            })
        except PaymentTransaction.DoesNotExist:
            return Response({'error': 'Transaction not found'}, status=404)
