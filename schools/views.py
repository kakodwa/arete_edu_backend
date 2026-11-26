from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import models
from django.utils import timezone
from .models import School, EnrolledStudent, StudentGrade, GradeScaleRule
from .serializers import SchoolSerializer, EnrolledStudentSerializer, StudentGradeSerializer, GradeScaleRuleSerializer
from accounts.permissions import IsPlatformAdmin, IsSchoolAdmin


class SchoolViewSet(viewsets.ModelViewSet):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'city', 'curriculum']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        elif self.action == 'create':
            return [IsSchoolAdmin()]
        elif self.action in ['update', 'partial_update', 'destroy', 'subscribe']:
            return [IsSchoolAdmin() or IsPlatformAdmin()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(admin_user=self.request.user)

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.is_authenticated:
            if user.role == 'ADMIN':
                return qs
            elif user.role == 'SCHOOL':
                return qs.filter(admin_user=user)
        return qs.filter(is_verified=True)

    @action(detail=True, methods=['post'], permission_classes=[IsSchoolAdmin])
    def subscribe(self, request, pk=None):
        school = self.get_object()
        school.activate_subscription_one_month()
        return Response({
            'message': 'Subscription renewed for 30 days (MWK 5,000 / month). Student Gradebook portal unlocked!',
            'subscription_active': school.subscription_active,
            'subscription_expires_at': school.subscription_expires_at,
        }, status=status.HTTP_200_OK)


class EnrolledStudentViewSet(viewsets.ModelViewSet):
    serializer_class = EnrolledStudentSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['first_name', 'last_name', 'student_id_number', 'current_grade_level']
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return EnrolledStudent.objects.none()
        
        if user.role == 'ADMIN':
            return EnrolledStudent.objects.all()

        if user.role == 'SCHOOL':
            return EnrolledStudent.objects.filter(school__admin_user=user)

        return EnrolledStudent.objects.filter(
            models.Q(user_account=user) | models.Q(guardian_phone=user.phone_number)
        )

    def perform_create(self, serializer):
        school = serializer.validated_data.get('school')
        if self.request.user.role == 'SCHOOL' and school.admin_user != self.request.user:
            raise permissions.exceptions.PermissionDenied("You do not administer this school.")
        
        if not school.is_subscription_valid():
            raise permissions.exceptions.PermissionDenied(
                "Subscription required: Your school must have an active MWK 5,000/month subscription to use the Student Database & Gradebook module."
            )
        serializer.save()

    @action(
        detail=False,
        methods=['post'],
        authentication_classes=[],
        permission_classes=[permissions.AllowAny]
    )
    def check_results_by_id(self, request):
        raw_id = request.data.get('student_id_number', '').strip()
        name_query = request.data.get('last_name', '').strip()

        if not raw_id or not name_query:
            return Response(
                {'error': 'Both Student ID Number and Name are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        clean_id = raw_id.replace('-', '').replace(' ', '').upper()

        # Match Student ID case-insensitively with or without dashes/spaces
        student = None
        for s in EnrolledStudent.objects.all():
            db_id = (s.student_id_number or '').replace('-', '').replace(' ', '').upper()
            if db_id == clean_id:
                student = s
                break

        if not student:
            return Response(
                {'error': f'No student found with ID "{raw_id}". Check the ID given by your school.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Verify against last_name, first_name, or linked username
        valid_names = [
            (student.last_name or '').strip().lower(),
            (student.first_name or '').strip().lower(),
        ]
        if student.user_account:
            valid_names.append((student.user_account.username or '').strip().lower())

        if name_query.lower() in valid_names:
            serializer = self.get_serializer(student)
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(
            {'error': 'Student ID found, but the name does not match our records.'},
            status=status.HTTP_404_NOT_FOUND
        )


class StudentGradeViewSet(viewsets.ModelViewSet):
    serializer_class = StudentGradeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return StudentGrade.objects.none()
        
        if user.role == 'ADMIN':
            return StudentGrade.objects.all()
        
        if user.role == 'SCHOOL':
            return StudentGrade.objects.filter(student__school__admin_user=user)

        return StudentGrade.objects.filter(
            models.Q(student__user_account=user) | models.Q(student__guardian_phone=user.phone_number)
        )

    def perform_create(self, serializer):
        student = serializer.validated_data.get('student')
        if not student.school.is_subscription_valid():
            raise permissions.exceptions.PermissionDenied(
                "Subscription required: School subscription has expired. Please renew the MWK 5,000 monthly subscription to post grades."
            )
        serializer.save()


class GradeScaleRuleViewSet(viewsets.ModelViewSet):
    serializer_class = GradeScaleRuleSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'ADMIN':
            return GradeScaleRule.objects.all()
        if user.role == 'SCHOOL':
            return GradeScaleRule.objects.filter(school__admin_user=user)
        return GradeScaleRule.objects.none()

    def perform_create(self, serializer):
        school = serializer.validated_data.get('school')
        if self.request.user.role == 'SCHOOL' and school.admin_user != self.request.user:
            raise permissions.exceptions.PermissionDenied("You do not administer this school.")
        serializer.save()