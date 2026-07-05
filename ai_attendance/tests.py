from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import Profile
from attendance.models import AttendanceRecord, AttendanceSession
from students.models import Department, Division, Semester, Student, Subject
from teachers.models import Teacher

from .models import RecognitionLog, StudentEmbedding, StudentImage
from .config import get_confidence_threshold
from .services import AIAttendanceService, CameraService, RecognitionService


class AIAttendanceBase(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="teacher", password="pass")
        self.user.profile.role = Profile.Role.TEACHER
        self.user.profile.save()
        self.department = Department.objects.create(name="Computer Science", code="CSE")
        self.semester = Semester.objects.create(number=1)
        self.division = Division.objects.create(name="A")
        self.subject = Subject.objects.create(department=self.department, semester=self.semester, name="Math", code="M101")
        self.teacher = Teacher.objects.create(
            user=self.user,
            first_name="Asha",
            last_name="Patel",
            employee_id="T1",
            department=self.department,
            phone="+91 9000000000",
            email="asha.ai@example.com",
            qualification="M.Tech",
            address="Campus",
        )
        self.student = Student.objects.create(
            first_name="Mira",
            last_name="Joshi",
            enrollment="EN001",
            roll_number="1",
            department=self.department,
            semester=self.semester,
            division=self.division,
            phone="+91 9000000001",
            email="mira.ai@example.com",
            dob=date(2005, 5, 1),
            gender=Student.Gender.FEMALE,
            guardian="Parent",
            address="Campus",
        )
        self.session = AttendanceSession.objects.create(
            date=date.today(),
            department=self.department,
            semester=self.semester,
            division=self.division,
            subject=self.subject,
            teacher=self.teacher,
        )
        self.image = StudentImage.objects.create(
            student=self.student,
            image=ContentFile(b"fake-image-bytes", name="face.jpg"),
        )


class CameraServiceTests(TestCase):
    @patch("ai_attendance.services.camera_service.cv2.VideoCapture")
    def test_camera_opens(self, capture):
        camera = MagicMock()
        camera.isOpened.return_value = True
        capture.return_value = camera
        self.assertTrue(CameraService(camera_index=0).is_available())
        camera.release.assert_called_once()


class RecognitionServiceTests(AIAttendanceBase):
    @patch("ai_attendance.services.recognition_service.EmbeddingService.generate_from_array")
    def test_recognition_matches_registered_embedding(self, generate):
        generate.return_value = ([1.0, 0.0, 0.0], 90)
        StudentEmbedding.objects.create(
            student=self.student,
            image=self.image,
            vector=[1.0, 0.0, 0.0],
            quality_score=90,
        )
        result = RecognitionService(threshold=80).recognize_array(object())
        self.assertTrue(result.accepted)
        self.assertEqual(result.student_id, self.student.pk)

    @patch("ai_attendance.services.recognition_service.EmbeddingService.generate_from_array")
    def test_unknown_face_is_rejected(self, generate):
        generate.return_value = ([0.0, 1.0, 0.0], 90)
        StudentEmbedding.objects.create(
            student=self.student,
            image=self.image,
            vector=[1.0, 0.0, 0.0],
            quality_score=90,
        )
        result = RecognitionService(threshold=80).recognize_array(object())
        self.assertFalse(result.accepted)
        self.assertEqual(result.student_name, "Unknown Person")

    @patch("ai_attendance.services.recognition_service.EmbeddingService.generate_from_array")
    def test_recognition_uses_saved_threshold(self, generate):
        generate.return_value = ([0.5, 0.866, 0.0], 90)
        StudentEmbedding.objects.create(
            student=self.student,
            image=self.image,
            vector=[1.0, 0.0, 0.0],
            quality_score=90,
        )
        with TemporaryDirectory() as temp_dir:
            settings_file = Path(temp_dir) / "ai-settings.json"
            with override_settings(AI_RECOGNITION_SETTINGS_FILE=settings_file):
                self.client.force_login(get_user_model().objects.create_superuser("admin", password="pass"))
                response = self.client.post(reverse("ai_attendance:settings"), {"confidence_threshold": "0.95", "action": "save"})
                self.assertEqual(response.status_code, 302)
                self.assertEqual(get_confidence_threshold(), 0.95)
                self.assertFalse(RecognitionService().recognize_array(object()).accepted)


class AIAttendanceServiceTests(AIAttendanceBase):
    def test_attendance_created(self):
        result = AIAttendanceService().mark_present(
            student=self.student,
            teacher=self.teacher,
            session=self.session,
            confidence=95,
        )
        self.assertTrue(result.created)
        self.assertEqual(AttendanceRecord.objects.get(student=self.student).status, AttendanceRecord.Status.PRESENT)
        self.assertEqual(result.log.result, RecognitionLog.Result.MARKED)

    def test_duplicate_prevention(self):
        AIAttendanceService().mark_present(student=self.student, teacher=self.teacher, session=self.session, confidence=95)
        result = AIAttendanceService().mark_present(student=self.student, teacher=self.teacher, session=self.session, confidence=95)
        self.assertFalse(result.created)
        self.assertEqual(result.log.result, RecognitionLog.Result.DUPLICATE)
        self.assertEqual(AttendanceRecord.objects.filter(student=self.student).count(), 1)


class AIAttendanceViewTests(AIAttendanceBase):
    def test_ai_pages_load(self):
        self.client.force_login(self.user)
        for name in ["ai_attendance:register", "ai_attendance:camera", "ai_attendance:start", "ai_attendance:history"]:
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200)

    @patch("ai_attendance.views.CameraService.is_available")
    def test_test_endpoint_get(self, available):
        available.return_value = True
        self.client.force_login(self.user)
        response = self.client.get(reverse("ai_attendance:test"))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["camera_available"])

    def test_teacher_cannot_access_ai_settings(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("ai_attendance:settings"))
        self.assertEqual(response.status_code, 403)

    def test_superuser_can_update_and_reset_ai_settings(self):
        with TemporaryDirectory() as temp_dir:
            settings_file = Path(temp_dir) / "ai-settings.json"
            with override_settings(AI_RECOGNITION_SETTINGS_FILE=settings_file):
                admin = get_user_model().objects.create_superuser("admin", password="pass")
                self.client.force_login(admin)
                response = self.client.get(reverse("ai_attendance:settings"))
                self.assertEqual(response.status_code, 200)
                response = self.client.post(reverse("ai_attendance:settings"), {"confidence_threshold": "0.35", "action": "save"})
                self.assertEqual(response.status_code, 302)
                self.assertEqual(get_confidence_threshold(), 0.35)
                response = self.client.post(reverse("ai_attendance:settings"), {"action": "reset"})
                self.assertEqual(response.status_code, 302)
                self.assertEqual(get_confidence_threshold(), 0.10)

# Create your tests here.
