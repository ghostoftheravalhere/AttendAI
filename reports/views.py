import csv
from datetime import timedelta
from io import BytesIO

from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import FileResponse, HttpResponse
from django.shortcuts import render
from django.utils import timezone
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from accounts.mixins import is_student
from accounts.utils import student_for_user
from attendance.models import AttendanceRecord
from students.models import Department, Student
from teachers.models import Teacher


def filtered_records(request):
    records = AttendanceRecord.objects.select_related(
        "student", "session", "session__department", "session__subject", "session__teacher"
    )
    report_type = request.GET.get("type", "daily")
    today = timezone.localdate()
    if report_type == "daily":
        records = records.filter(session__date=today)
    elif report_type == "weekly":
        records = records.filter(session__date__gte=today - timedelta(days=7))
    elif report_type == "monthly":
        records = records.filter(session__date__year=today.year, session__date__month=today.month)
    elif report_type == "student":
        records = records.order_by("student__first_name", "student__last_name", "-session__date")
    department = request.GET.get("department")
    student = request.GET.get("student")
    teacher = request.GET.get("teacher")
    current_student = student_for_user(request.user) if is_student(request.user) else None
    if current_student:
        records = records.filter(student=current_student)
    elif is_student(request.user):
        records = records.none()
    if department and not is_student(request.user):
        records = records.filter(session__department_id=department)
    if student and not is_student(request.user):
        records = records.filter(student_id=student)
    if teacher and not is_student(request.user):
        records = records.filter(session__teacher_id=teacher)
    return records


@login_required
def report_index(request):
    records = filtered_records(request)
    present_statuses = [
        AttendanceRecord.Status.PRESENT,
        AttendanceRecord.Status.LATE,
        AttendanceRecord.Status.EXCUSED,
    ]
    total = records.count()
    present = records.filter(status__in=present_statuses).count()
    context = {
        "records": records[:100],
        "departments": Department.objects.none() if is_student(request.user) else Department.objects.all(),
        "students": Student.objects.filter(pk=student_for_user(request.user).pk) if is_student(request.user) and student_for_user(request.user) else Student.objects.all(),
        "teachers": Teacher.objects.none() if is_student(request.user) else Teacher.objects.all(),
        "total": total,
        "present": present,
        "absent": records.filter(status=AttendanceRecord.Status.ABSENT).count(),
        "rate": round((present / total) * 100, 2) if total else 0,
        "report_type": request.GET.get("type", "daily"),
        "selected_department": request.GET.get("department", ""),
        "selected_student": request.GET.get("student", ""),
        "selected_teacher": request.GET.get("teacher", ""),
    }
    return render(request, "reports/index.html", context)


@login_required
def export_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="attendance-report.csv"'
    writer = csv.writer(response)
    writer.writerow(["Date", "Student", "Enrollment", "Department", "Subject", "Teacher", "Status"])
    for record in filtered_records(request):
        writer.writerow([
            record.session.date, record.student.full_name, record.student.enrollment,
            record.session.department.name, record.session.subject.name,
            record.session.teacher.full_name, record.get_status_display(),
        ])
    return response


@login_required
def export_pdf(request):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 48
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, y, "Attendance Report")
    y -= 28
    pdf.setFont("Helvetica", 9)
    for record in filtered_records(request)[:45]:
        line = f"{record.session.date} | {record.student.full_name} | {record.session.subject.name} | {record.get_status_display()}"
        pdf.drawString(40, y, line[:110])
        y -= 16
        if y < 40:
            pdf.showPage()
            y = height - 48
            pdf.setFont("Helvetica", 9)
    pdf.save()
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename="attendance-report.pdf")

# Create your views here.
