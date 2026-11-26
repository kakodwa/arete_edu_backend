import secrets
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Application
from .serializers import ApplicationSerializer
from schools.models import EnrolledStudent
from accounts.permissions import IsSchoolAdmin, IsClient

class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Application.objects.none()
        if user.role == 'ADMIN':
            return Application.objects.all()
        if user.role == 'SCHOOL':
            return Application.objects.filter(school__admin_user=user)
        return Application.objects.filter(applicant=user)

    def perform_create(self, serializer):
        serializer.save(applicant=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsSchoolAdmin])
    def update_admission_status(self, request, pk=None):
        application = self.get_object()
        new_status = request.data.get('status')
        if new_status in ['ACCEPTED', 'REJECTED', 'UNDER_REVIEW']:
            application.status = new_status
            application.save()

            # AUTOMATIC PROVISIONING:
            # If the applicant was accepted, automatically enroll them into the School's EnrolledStudent database
            # so their profile is instantly available for grade posting!
            if new_status == 'ACCEPTED':
                user = application.applicant
                # Check if already enrolled in this school
                student, created = EnrolledStudent.objects.get_or_create(
                    school=application.school,
                    user_account=user,
                    defaults={
                        'student_id_number': f"APP-{secrets.token_hex(3).upper()}",
                        'first_name': user.first_name or user.username,
                        'last_name': user.last_name or "Applicant",
                        'current_grade_level': application.desired_grade,
                        'guardian_phone': user.phone_number,
                        'guardian_name': user.guardian_name or user.username,
                        'academic_year': "2026/2027",
                    }
                )

            return Response({
                'status': application.status,
                'message': f"Application marked as {new_status}. " + ("Student record auto-created in Enrolled Student database." if new_status == 'ACCEPTED' else "")
            })
        return Response({'error': 'Invalid status choice'}, status=status.HTTP_400_BAD_REQUEST)
