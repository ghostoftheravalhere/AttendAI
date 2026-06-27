from django.db import models
from django.urls import reverse

from students.models import Student


class StudentImage(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="face_images")
    image = models.ImageField(upload_to="students/faces/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.student.full_name} face image"


class StudentEmbedding(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="face_embeddings")
    image = models.OneToOneField(StudentImage, on_delete=models.CASCADE, related_name="embedding")
    vector = models.JSONField()
    model_name = models.CharField(max_length=80, default="opencv-histogram")
    quality_score = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["student__first_name", "student__last_name"]

    def __str__(self) -> str:
        return f"{self.student.full_name} embedding"


class RecognitionLog(models.Model):
    class Result(models.TextChoices):
        MARKED = "MARKED", "Attendance Marked"
        DUPLICATE = "DUPLICATE", "Attendance Already Marked"
        UNKNOWN = "UNKNOWN", "Unknown Person"
        NO_FACE = "NO_FACE", "No Face Found"
        MULTIPLE_FACES = "MULTIPLE_FACES", "Multiple Faces"
        CAMERA_ERROR = "CAMERA_ERROR", "Camera Error"
        ERROR = "ERROR", "Error"

    student = models.ForeignKey(Student, on_delete=models.SET_NULL, blank=True, null=True, related_name="recognition_logs")
    result = models.CharField(max_length=30, choices=Result.choices)
    confidence = models.FloatField(default=0)
    message = models.CharField(max_length=255)
    frame = models.ImageField(upload_to="students/recognition/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def get_absolute_url(self):
        return reverse("ai_attendance:history")

    def __str__(self) -> str:
        return f"{self.get_result_display()} - {self.created_at:%Y-%m-%d %H:%M}"

# Create your models here.
