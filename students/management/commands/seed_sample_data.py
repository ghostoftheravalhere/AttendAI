from datetime import date

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from accounts.models import Profile
from attendance.models import AttendanceRecord, AttendanceSession
from attendance.services import AttendanceBulkService
from students.models import Department, Division, Semester, Student, Subject
from teachers.models import Teacher


class Command(BaseCommand):
    help = "Create sample users, academics, students, teachers, and attendance."

    def handle(self, *args, **options):
        user_model = get_user_model()
        admin, _ = user_model.objects.get_or_create(username="admin", defaults={"email": "admin@example.com", "is_staff": True, "is_superuser": True})
        admin.set_password("Admin@12345")
        admin.is_staff = True
        admin.is_superuser = True
        admin.save()
        admin.profile.role = Profile.Role.ADMIN
        admin.profile.save()

        teacher_user, _ = user_model.objects.get_or_create(username="teacher", defaults={"email": "teacher@example.com"})
        teacher_user.set_password(teacher_user.username)
        teacher_user.save()
        teacher_user.profile.role = Profile.Role.TEACHER
        teacher_user.profile.save()

        student_user, _ = user_model.objects.get_or_create(username="student", defaults={"email": "student@example.com"})
        student_user.set_password(student_user.username)
        student_user.save()
        student_user.profile.role = Profile.Role.STUDENT
        student_user.profile.save()

        department, _ = Department.objects.get_or_create(code="CSE", defaults={"name": "Computer Science"})
        semester, _ = Semester.objects.get_or_create(number=5)
        division, _ = Division.objects.get_or_create(name="A")
        subject, _ = Subject.objects.get_or_create(code="CS501", defaults={"name": "Software Engineering", "department": department, "semester": semester})

        teacher, _ = Teacher.objects.get_or_create(
            employee_id="T1001",
            defaults={
                "user": teacher_user,
                "first_name": "Asha",
                "last_name": "Patel",
                "department": department,
                "phone": "+91 9876543210",
                "email": "asha.patel@example.com",
                "qualification": "M.Tech",
                "address": "Faculty Block",
            },
        )
        teacher.subjects.add(subject)

        students = [
            ("ENR001", "R01", "Meet", "Raval", "meet.student@example.com"),
            ("ENR002", "R02", "Nisha", "Shah", "nisha.student@example.com"),
            ("ENR003", "R03", "Rohan", "Mehta", "rohan.student@example.com"),
        ]
        first_student = None
        for enrollment, roll, first, last, email in students:
            student, _ = Student.objects.get_or_create(
                enrollment=enrollment,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "roll_number": roll,
                    "department": department,
                    "semester": semester,
                    "division": division,
                    "phone": "+91 9000000000",
                    "email": email,
                    "dob": date(2004, 1, 1),
                    "gender": Student.Gender.OTHER,
                    "guardian": "Guardian",
                    "address": "Sample address",
                },
            )
            if first_student is None:
                first_student = student
        if first_student and not first_student.user_id:
            first_student.user = student_user
            first_student.save(update_fields=["user"])

        session, _ = AttendanceSession.objects.get_or_create(
            date=date.today(),
            department=department,
            semester=semester,
            division=division,
            subject=subject,
            defaults={"teacher": teacher, "remarks": "Sample session"},
        )
        AttendanceBulkService().create_missing_records(session)
        AttendanceRecord.objects.filter(session=session).update(status=AttendanceRecord.Status.PRESENT)
        self.stdout.write(self.style.SUCCESS("Sample data created."))
