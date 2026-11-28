from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from arete_core.flutter_views import flutter_web
from django.views.generic import RedirectView
from .admin_portal_views import (
    admin_login_view,
    admin_logout_view,
    admin_dashboard_view,
    toggle_school_verify,
    extend_school_subscription,
    confirm_payment_prn,
)

urlpatterns = [
    path('', RedirectView.as_view(url='/portal/login/', permanent=False)),
    path('portal/login/', admin_login_view, name='portal_login'),
    path('portal/logout/', admin_logout_view, name='portal_logout'),
    path('portal/dashboard/', admin_dashboard_view, name='portal_dashboard'),
    path('portal/schools/<int:school_id>/toggle-verify/', toggle_school_verify, name='portal_toggle_verify'),
    path('portal/schools/<int:school_id>/extend-sub/', extend_school_subscription, name='portal_extend_sub'),
    path('portal/payments/<int:tx_id>/confirm/', confirm_payment_prn, name='portal_confirm_payment'),
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/schools/', include('schools.urls')),
    path('api/admissions/', include('admissions.urls')),
    path('api/exams/', include('exams.urls')),
    path('api/payments/', include('payments.urls')),

      path("app/", flutter_web, name="flutter_web"),
      path("app/<path:path>", flutter_web),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)