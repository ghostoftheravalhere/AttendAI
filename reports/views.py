import csv
from datetime import timedelta
from io import BytesIO

from django.contrib.auth.decorators import login_required
from django.http import FileResponse, HttpResponse
from django.shortcuts import render
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from accounts.mixins import is_student
from accounts.utils import student_for_user
from attendance.models import AttendanceRecord
from students.models import Department, Student
from teachers.models import Teacher


REPORT_LABELS = {
    "daily": "Daily",
    "weekly": "Weekly",
    "monthly": "Monthly",
    "student": "Student-wise",
}


def filtered_records(request):
    records = AttendanceRecord.objects.select_related(
        "student", "session", "session__department", "session__semester", "session__division", "session__subject", "session__teacher"
    ).order_by("-session__date", "student__first_name", "student__last_name")
    report_type = request.GET.get("type", "daily")
    today = timezone.localdate()
    if report_type == "daily":
        records = records.filter(session__date=today)
    elif report_type == "weekly":
        records = records.filter(session__date__gte=today - timedelta(days=7))
    elif report_type == "monthly":
        records = records.filter(session__date__year=today.year, session__date__month=today.month)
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
    current_student = student_for_user(request.user) if is_student(request.user) else None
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
        "students": Student.objects.filter(pk=current_student.pk) if current_student else Student.objects.none() if is_student(request.user) else Student.objects.select_related("department", "semester", "division"),
        "teachers": Teacher.objects.none() if is_student(request.user) else Teacher.objects.all(),
        "total": total,
        "present": present,
        "absent": records.filter(status=AttendanceRecord.Status.ABSENT).count(),
        "rate": round((present / total) * 100, 2) if total else 0,
        "report_type": request.GET.get("type", "daily"),
        "report_label": REPORT_LABELS.get(request.GET.get("type", "daily"), "Daily"),
        "selected_department": request.GET.get("department", ""),
        "selected_student": request.GET.get("student", ""),
        "selected_teacher": request.GET.get("teacher", ""),
    }
    return render(request, "reports/index.html", context)


@login_required
def export_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="attendance-report.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(["AttendAI Attendance Report"])
    writer.writerow(["Generated At", timezone.localtime(timezone.now()).strftime("%Y-%m-%d %H:%M")])
    writer.writerow(["Report Type", REPORT_LABELS.get(request.GET.get("type", "daily"), "Daily")])
    writer.writerow([])
    writer.writerow(["Date", "Student", "Enrollment", "Department", "Semester", "Division", "Subject", "Teacher", "Status", "Marked At"])
    for record in filtered_records(request):
        writer.writerow([
            record.session.date, record.student.full_name, record.student.enrollment,
            record.session.department.name, record.session.semester,
            record.session.division, record.session.subject.name,
            record.session.teacher.full_name, record.get_status_display(),
            timezone.localtime(record.marked_at).strftime("%Y-%m-%d %H:%M") if record.marked_at else "",
        ])
    return response


@login_required
def export_pdf(request):
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=.45 * inch,
        leftMargin=.45 * inch,
        topMargin=.55 * inch,
        bottomMargin=.5 * inch,
        title="AttendAI Attendance Report",
    )
    styles = getSampleStyleSheet()
    elements = [
        Paragraph("AttendAI Attendance Report", styles["Title"]),
        Paragraph(
            f"{REPORT_LABELS.get(request.GET.get('type', 'daily'), 'Daily')} report generated "
            f"{timezone.localtime(timezone.now()):%Y-%m-%d %H:%M}",
            styles["Normal"],
        ),
        Spacer(1, 12),
    ]
    data = [["Date", "Student", "Department", "Subject", "Teacher", "Status"]]
    for record in filtered_records(request)[:120]:
        data.append([
            str(record.session.date),
            record.student.full_name,
            record.session.department.code,
            record.session.subject.name,
            record.session.teacher.full_name,
            record.get_status_display(),
        ])
    if len(data) == 1:
        data.append(["No records found", "", "", "", "", ""])
    table = Table(data, repeatRows=1, colWidths=[.82 * inch, 1.35 * inch, .9 * inch, 1.35 * inch, 1.25 * inch, .8 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563eb")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), .25, colors.HexColor("#d9e1ec")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(table)
    document.build(elements)
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename="attendance-report.pdf")

# Create your views here.
