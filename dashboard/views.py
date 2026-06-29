from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from attendance.models import AttendanceRecord, AttendanceSession
from attendance.services import AttendanceAnalyticsService
from ai_attendance.models import RecognitionLog, StudentEmbedding
from students.models import Department, Student
from teachers.models import Teacher


@login_required
def home(request):
    today = timezone.localdate()
    records = AttendanceRecord.objects.all()
    today_records = records.filter(session__date=today)
    present_statuses = [
        AttendanceRecord.Status.PRESENT,
        AttendanceRecord.Status.LATE,
        AttendanceRecord.Status.EXCUSED,
    ]
    total_records = today_records.count()
    present_records = today_records.filter(status__in=present_statuses).count()
    attendance_rate = round((present_records / total_records) * 100, 2) if total_records else 0
    department_stats = list(
        Department.objects.annotate(student_count=Count("students"))
        .values("name", "student_count")
        .order_by("name")
    )
    status_stats = list(records.values("status").annotate(count=Count("id")).order_by("status"))
    analytics = AttendanceAnalyticsService()
    low_attendance_count = sum(
        1 for student in Student.objects.all()
        if student.attendance_records.exists() and analytics.percentage_for_student(student) < 75
    )
    context = {
        "student_count": Student.objects.count(),
        "teacher_count": Teacher.objects.count(),
        "today_sessions": AttendanceSession.objects.filter(date=today).count(),
        "present_today": present_records,
        "absent_today": today_records.filter(status=AttendanceRecord.Status.ABSENT).count(),
        "ai_recognitions_today": RecognitionLog.objects.filter(created_at__date=today).count(),
        "attendance_rate": attendance_rate,
        "recent_sessions": AttendanceSession.objects.select_related("subject", "teacher", "department")[:8],
        "face_embedding_count": StudentEmbedding.objects.count(),
        "recent_ai_logs": RecognitionLog.objects.select_related("student")[:5],
        "department_labels": [item["name"] for item in department_stats],
        "department_counts": [item["student_count"] for item in department_stats],
        "status_labels": [item["status"].title() for item in status_stats],
        "status_counts": [item["count"] for item in status_stats],
        "low_attendance_count": low_attendance_count,
    }
    return render(request, "dashboard/home.html", context)

# Create your views here.
