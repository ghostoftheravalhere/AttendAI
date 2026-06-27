from django.test import TestCase

from students.models import Department
from .models import Teacher


class TeacherModelTests(TestCase):
    def test_full_name(self):
        department = Department.objects.create(name="Computer Science", code="CSE")
        teacher = Teacher.objects.create(
            first_name="Asha",
            last_name="Patel",
            employee_id="T1",
            department=department,
            phone="+91 9000000000",
            email="asha@example.com",
            qualification="M.Tech",
            address="Campus",
        )
        self.assertEqual(teacher.full_name, "Asha Patel")

# Create your tests here.
