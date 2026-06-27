from datetime import date

from django.test import TestCase

from attendance.models import AttendanceRecord, AttendanceSession
from attendance.services import AttendanceAnalyticsService, AttendanceBulkService, FaceAttendanceService
from students.models import Department, Division, Semester, Student, Subject
from teachers.models import Teacher


class AttendanceServiceTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Computer Science", code="CSE")
        self.semester = Semester.objects.create(number=1)
        self.division = Division.objects.create(name="A")
        self.subject = Subject.objects.create(department=self.department, semester=self.semester, name="Math", code="M101")
        self.teacher = Teacher.objects.create(
            first_name="Asha", last_name="Patel", employee_id="T1", department=self.department,
            phone="+91 9000000000", email="asha@example.com", qualification="M.Tech", address="Campus",
        )
        self.student = Student.objects.create(
            first_name="Mira", last_name="Joshi", enrollment="EN001", roll_number="1",
            department=self.department, semester=self.semester, division=self.division,
            phone="+91 9000000001", email="mira@example.com", dob=date(2005, 5, 1),
            gender=Student.Gender.FEMALE, guardian="Parent", address="Campus",
        )
        self.session = AttendanceSession.objects.create(
            date=date.today(), department=self.department, semester=self.semester,
            division=self.division, subject=self.subject, teacher=self.teacher,
        )

    def test_bulk_service_creates_records(self):
        created = AttendanceBulkService().create_missing_records(self.session)
        self.assertEqual(created, 1)
        self.assertEqual(self.session.records.count(), 1)

    def test_percentage_for_student(self):
        AttendanceRecord.objects.create(session=self.session, student=self.student, status=AttendanceRecord.Status.PRESENT)
        self.assertEqual(AttendanceAnalyticsService().percentage_for_student(self.student), 100)

    def test_ai_service_is_not_ready_before_opencv_integration(self):
        self.assertFalse(FaceAttendanceService().is_ready())

# Create your tests here.
