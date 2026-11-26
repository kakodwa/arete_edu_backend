from rest_framework import serializers
from .models import School, EnrolledStudent, StudentGrade, GradeScaleRule

class GradeScaleRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeScaleRule
        fields = '__all__'

class StudentGradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentGrade
        fields = '__all__'

class EnrolledStudentSerializer(serializers.ModelSerializer):
    grades = StudentGradeSerializer(many=True, read_only=True)
    school_name = serializers.ReadOnlyField(source='school.name')
    curriculum = serializers.ReadOnlyField(source='school.curriculum')

    class Meta:
        model = EnrolledStudent
        fields = '__all__'
        read_only_fields = ('student_id_number',)

class SchoolSerializer(serializers.ModelSerializer):
    is_subscription_valid = serializers.BooleanField(read_only=True)
    grade_scales = GradeScaleRuleSerializer(many=True, read_only=True)

    class Meta:
        model = School
        fields = '__all__'
        read_only_fields = ('is_verified', 'subscription_active', 'admin_user', 'subscription_expires_at')
