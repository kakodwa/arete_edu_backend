from rest_framework.routers import DefaultRouter
from .views import SchoolViewSet, EnrolledStudentViewSet, StudentGradeViewSet, GradeScaleRuleViewSet

router = DefaultRouter()
router.register(r'students', EnrolledStudentViewSet, basename='enrolled_students')
router.register(r'grades', StudentGradeViewSet, basename='student_grades')
router.register(r'scale-rules', GradeScaleRuleViewSet, basename='grade_scale_rules')
router.register(r'', SchoolViewSet, basename='schools')

urlpatterns = router.urls
