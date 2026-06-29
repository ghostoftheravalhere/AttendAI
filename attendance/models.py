from django.db import models
from django.urls import reverse

from students.models import Department, Division, Semester, Student, Subject
from teachers.models import Teacher


class AttendanceSession(models.Model):
    date = models.DateField()
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="attendance_sessions")
    semester = models.ForeignKey(Semester, on_delete=models.PROTECT, related_name="attendance_sessions")
    division = models.ForeignKey(Division, on_delete=models.PROTECT, related_name="attendance_sessions")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="attendance_sessions")
    teacher = models.ForeignKey(Teacher, on_delete=models.PROTECT, related_name="attendance_sessions")
    remarks = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["date", "department", "semester", "division", "subject"],
                name="unique_attendance_session_per_subject_date",
            )
        ]

    def get_absolute_url(self):
        return reverse("attendance:detail", kwargs={"pk": self.pk})

    def __str__(self) -> str:
        return f"{self.subject} - {self.date}"


class AttendanceRecord(models.Model):
    class Status(models.TextChoices):
        PRESENT = "PRESENT", "Present"
        ABSENT = "ABSENT", "Absent"
        LATE = "LATE", "Late"
        EXCUSED = "EXCUSED", "Excused"

    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, related_name="records")
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="attendance_records")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PRESENT)
    note = models.CharField(max_length=255, blank=True)
    marked_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["student__roll_number"]
        constraints = [
            models.UniqueConstraint(fields=["session", "student"], name="unique_student_per_session")
        ]

    @property
    def counts_as_present(self) -> bool:
        return self.status in {self.Status.PRESENT, self.Status.LATE, self.Status.EXCUSED}

    def __str__(self) -> str:
        return f"{self.student} - {self.get_status_display()}"

# Create your models here.
