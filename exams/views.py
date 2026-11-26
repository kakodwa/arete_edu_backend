import random
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import QuestionBank, ExamSession, ExamResponse
from .serializers import QuestionBankSerializer, ClientQuestionSerializer, ExamSessionSerializer
from admissions.models import Application
from accounts.permissions import IsSchoolAdmin, IsClient

class QuestionBankViewSet(viewsets.ModelViewSet):
    serializer_class = QuestionBankSerializer
    permission_classes = [IsSchoolAdmin]

    def get_queryset(self):
        return QuestionBank.objects.filter(school__admin_user=self.request.user)

class ExamTakeAPIView(APIView):
    permission_classes = [IsClient]

    def get(self, request, application_id):
        try:
            app = Application.objects.get(id=application_id, applicant=request.user)
        except Application.DoesNotExist:
            return Response({'error': 'Application not found'}, status=404)

        if app.status not in ['EXAM_READY', 'FEE_PAID']:
            return Response({'error': 'Application not eligible to sit exam yet.'}, status=400)

        session, created = ExamSession.objects.get_or_create(application=app)
        if session.is_submitted:
            return Response({'error': 'Exam has already been submitted.'}, status=400)

        if not session.is_started:
            session.is_started = True
            session.started_at = timezone.now()
            session.save()

        # Fetch questions for the school & grade
        questions = list(QuestionBank.objects.filter(school=app.school, grade_level=app.desired_grade))
        if not questions:
            # Fallback to general school questions
            questions = list(QuestionBank.objects.filter(school=app.school))
        
        # Randomize items
        random.shuffle(questions)
        serializer = ClientQuestionSerializer(questions[:25], many=True)
        return Response({
            'session_id': session.id,
            'started_at': session.started_at,
            'duration_minutes': 45,
            'questions': serializer.data
        })

    def post(self, request, application_id):
        # Submit single answer or complete exam batch
        session = ExamSession.objects.get(application__id=application_id, application__applicant=request.user)
        if session.is_submitted:
            return Response({'error': 'Already submitted'}, status=400)

        answers = request.data.get('answers', []) # List of {question_id: 1, selected_option: 'A', essay: ''}
        tamper_events = request.data.get('tamper_count', 0)
        session.tamper_event_count += int(tamper_events)

        total_score = 0
        for ans in answers:
            q_id = ans.get('question_id')
            choice = ans.get('selected_option')
            try:
                question = QuestionBank.objects.get(id=q_id)
                is_correct = (question.question_type == 'MCQ' and question.correct_option == choice)
                pts = question.points if is_correct else 0
                total_score += pts
                ExamResponse.objects.update_or_create(
                    session=session,
                    question=question,
                    defaults={'selected_option': choice, 'essay_text': ans.get('essay', ''), 'is_correct': is_correct, 'manual_score': pts}
                )
            except QuestionBank.DoesNotExist:
                continue

        if request.data.get('finalize', False):
            session.is_submitted = True
            session.submitted_at = timezone.now()
            session.total_score = total_score
            session.save()
            app = session.application
            app.status = 'EXAM_COMPLETED'
            app.save()

        return Response({'message': 'Progress saved', 'submitted': session.is_submitted, 'score': total_score})
