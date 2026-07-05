from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from accounts.mixins import is_student
from accounts.utils import student_for_user
from attendance.models import AttendanceRecord, AttendanceSession
from ai_attendance.models import RecognitionLog, StudentEmbedding
from students.models import Department, Student
from teachers.models import Teacher


@login_required
def home(request):
    today = timezone.localdate()
    records = AttendanceRecord.objects.all()
    current_student = student_for_user(request.user) if is_student(request.user) else None
    if is_student(request.user):
        records = records.filter(student=current_student) if current_student else records.none()
    today_records = records.filter(session__date=today)
    present_statuses = [
        AttendanceRecord.Status.PRESENT,
        AttendanceRecord.Status.LATE,
        AttendanceRecord.Status.EXCUSED,
    ]
    total_records = today_records.count()
    present_records = today_records.filter(status__in=present_statuses).count()
    attendance_rate = round((present_records / total_records) * 100, 2) if total_records else 0
    if is_student(request.user):
        department_stats = []
    else:
        department_stats = list(
            Department.objects.annotate(student_count=Count("students"))
            .values("name", "student_count")
            .order_by("name")
        )
    status_stats = list(records.values("status").annotate(count=Count("id")).order_by("status"))
    low_attendance_count = 0
    if is_student(request.user):
        if current_student:
            summary = current_student.attendance_records.aggregate(
                total=Count("id"),
                present=Count("id", filter=Q(status__in=present_statuses)),
            )
            if summary["total"] and (summary["present"] / summary["total"]) * 100 < 75:
                low_attendance_count = 1
    else:
        low_attendance_count = cache.get("dashboard_low_attendance_count")
        if low_attendance_count is None:
            attendance_summaries = Student.objects.annotate(
                total_records=Count("attendance_records"),
                present_records=Count("attendance_records", filter=Q(attendance_records__status__in=present_statuses)),
            ).filter(total_records__gt=0).values("total_records", "present_records")
            low_attendance_count = sum(
                1 for item in attendance_summaries
                if (item["present_records"] / item["total_records"]) * 100 < 75
            )
            cache.set("dashboard_low_attendance_count", low_attendance_count, 120)
    recent_sessions = AttendanceSession.objects.select_related("subject", "teacher", "department")
    if is_student(request.user):
        recent_sessions = recent_sessions.filter(records__student=current_student).distinct() if current_student else recent_sessions.none()
    context = {
        "student_count": 1 if current_student else 0 if is_student(request.user) else Student.objects.count(),
        "teacher_count": 0 if is_student(request.user) else Teacher.objects.count(),
        "today_sessions": recent_sessions.filter(date=today).count(),
        "present_today": present_records,
        "absent_today": today_records.filter(status=AttendanceRecord.Status.ABSENT).count(),
        "ai_recognitions_today": 0 if is_student(request.user) else RecognitionLog.objects.filter(created_at__date=today).count(),
        "attendance_rate": attendance_rate,
        "recent_sessions": recent_sessions[:8],
        "face_embedding_count": 0 if is_student(request.user) else StudentEmbedding.objects.count(),
        "recent_ai_logs": RecognitionLog.objects.none() if is_student(request.user) else RecognitionLog.objects.select_related("student")[:5],
        "department_labels": [item["name"] for item in department_stats],
        "department_counts": [item["student_count"] for item in department_stats],
        "status_labels": [item["status"].title() for item in status_stats],
        "status_counts": [item["count"] for item in status_stats],
        "low_attendance_count": low_attendance_count,
    }
    return render(request, "dashboard/home.html", context)

# Create your views here.
