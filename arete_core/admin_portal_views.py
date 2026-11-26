from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum
from accounts.models import User
from schools.models import School, EnrolledStudent
from admissions.models import Application
from exams.models import ExamSession
from payments.models import PaymentTransaction


def is_platform_admin(user):
    return user.is_authenticated and (user.role == 'ADMIN' or user.is_superuser)


def admin_login_view(request):
    if request.user.is_authenticated and is_platform_admin(request.user):
        return redirect('portal_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)

        if user is not None and is_platform_admin(user):
            login(request, user)
            return redirect('portal_dashboard')
        else:
            messages.error(request, 'Invalid credentials or insufficient platform administrator privileges.')

    return render(request, 'admin_portal/login.html')


@login_required(login_url='/portal/login/')
@user_passes_test(is_platform_admin, login_url='/portal/login/')
def admin_logout_view(request):
    logout(request)
    return redirect('portal_login')


@login_required(login_url='/portal/login/')
@user_passes_test(is_platform_admin, login_url='/portal/login/')
def admin_dashboard_view(request):
    # Aggregate key platform KPIs
    total_schools = School.objects.count()
    verified_schools = School.objects.filter(is_verified=True).count()
    pending_schools = School.objects.filter(is_verified=False).count()
    active_subscriptions = School.objects.filter(subscription_active=True).count()

    total_users = User.objects.count()
    total_clients = User.objects.filter(role='CLIENT').count()
    total_applications = Application.objects.count()
    total_students = EnrolledStudent.objects.count()

    successful_payments = PaymentTransaction.objects.filter(status='SUCCESSFUL')
    total_revenue = successful_payments.aggregate(total=Sum('total_payable'))['total'] or 0
    total_convenience_fees = successful_payments.aggregate(fees=Sum('convenience_fee'))['fees'] or 0

    # Lists for management tables
    schools = School.objects.all().order_by('-created_at')
    recent_payments = PaymentTransaction.objects.select_related('application', 'application__school', 'application__applicant').order_by('-created_at')[:15]
    recent_applications = Application.objects.select_related('school', 'applicant').order_by('-created_at')[:15]
    flagged_exams = ExamSession.objects.select_related('application', 'application__applicant', 'application__school').filter(tamper_event_count__gt=0).order_by('-tamper_event_count')[:10]

    context = {
        'total_schools': total_schools,
        'verified_schools': verified_schools,
        'pending_schools': pending_schools,
        'active_subscriptions': active_subscriptions,
        'total_users': total_users,
        'total_clients': total_clients,
        'total_applications': total_applications,
        'total_students': total_students,
        'total_revenue': total_revenue,
        'total_convenience_fees': total_convenience_fees,
        'schools': schools,
        'recent_payments': recent_payments,
        'recent_applications': recent_applications,
        'flagged_exams': flagged_exams,
    }
    return render(request, 'admin_portal/dashboard.html', context)


@login_required(login_url='/portal/login/')
@user_passes_test(is_platform_admin, login_url='/portal/login/')
def toggle_school_verify(request, school_id):
    if request.method == 'POST':
        school = get_object_or_404(School, id=school_id)
        school.is_verified = not school.is_verified
        school.save()
        status_text = "verified and published" if school.is_verified else "unverified"
        messages.success(request, f"School '{school.name}' has been {status_text}.")
    return redirect('portal_dashboard')


@login_required(login_url='/portal/login/')
@user_passes_test(is_platform_admin, login_url='/portal/login/')
def extend_school_subscription(request, school_id):
    if request.method == 'POST':
        school = get_object_or_404(School, id=school_id)
        school.activate_subscription_one_month()
        messages.success(request, f"Extended 30-day MWK 5,000 subscription for '{school.name}'.")
    return redirect('portal_dashboard')


@login_required(login_url='/portal/login/')
@user_passes_test(is_platform_admin, login_url='/portal/login/')
def confirm_payment_prn(request, tx_id):
    if request.method == 'POST':
        tx = get_object_or_404(PaymentTransaction, id=tx_id)
        if tx.status != 'SUCCESSFUL':
            tx.status = 'SUCCESSFUL'
            tx.gateway_reference = tx.gateway_reference or 'ADMIN-MANUAL-VERIFY'
            tx.save()
            app = tx.application
            app.status = 'EXAM_READY'
            app.save()
            messages.success(request, f"Payment {tx.prn} verified! Student entrance exam is now unlocked.")
    return redirect('portal_dashboard')
