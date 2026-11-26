from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import QuestionBankViewSet, ExamTakeAPIView

router = DefaultRouter()
router.register(r'questions', QuestionBankViewSet, basename='questions')

urlpatterns = [
    path('take/<uuid:application_id>/', ExamTakeAPIView.as_view(), name='take_exam'),
] + router.urls
