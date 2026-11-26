from rest_framework import serializers
from .models import QuestionBank, ExamSession, ExamResponse

class QuestionBankSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionBank
        fields = '__all__'

class ClientQuestionSerializer(serializers.ModelSerializer):
    # Omit correct option for student app security
    class Meta:
        model = QuestionBank
        fields = ('id', 'grade_level', 'subject', 'question_type', 'text', 'option_a', 'option_b', 'option_c', 'option_d', 'points')

class ExamResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamResponse
        fields = '__all__'

class ExamSessionSerializer(serializers.ModelSerializer):
    responses = ExamResponseSerializer(many=True, read_only=True)
    class Meta:
        model = ExamSession
        fields = '__all__'
