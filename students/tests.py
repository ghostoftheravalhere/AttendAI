from datetime import date

from django.test import TestCase

from .models import Department, Division, Semester, Student, Subject


class StudentModelTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Computer Science", code="CSE")
        self.semester = Semester.objects.create(number=1)
        self.division = Division.objects.create(name="A")

    def test_student_full_name(self):
        student = Student.objects.create(
            first_name="Mira",
            last_name="Joshi",
            enrollment="EN001",
            roll_number="1",
            department=self.department,
            semester=self.semester,
            division=self.division,
            phone="+91 9000000000",
            email="mira@example.com",
            dob=date(2005, 5, 1),
            gender=Student.Gender.FEMALE,
            guardian="Parent",
            address="Campus",
        )
        self.assertEqual(student.full_name, "Mira Joshi")

    def test_subject_string(self):
        subject = Subject.objects.create(department=self.department, semester=self.semester, name="Math", code="M101")
        self.assertIn("M101", str(subject))

# Create your tests here.
