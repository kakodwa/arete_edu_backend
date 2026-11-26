from rest_framework import serializers
from .models import Application
from schools.serializers import SchoolSerializer

class ApplicationSerializer(serializers.ModelSerializer):
    school_detail = SchoolSerializer(source='school', read_only=True)

    class Meta:
        model = Application
        fields = '__all__'
        read_only_fields = ('applicant', 'status')
