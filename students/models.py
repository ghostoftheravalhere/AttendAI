from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse


class Department(models.Model):
    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=12, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Semester(models.Model):
    number = models.PositiveSmallIntegerField(unique=True)

    class Meta:
        ordering = ["number"]

    def __str__(self) -> str:
        return f"Semester {self.number}"


class Division(models.Model):
    name = models.CharField(max_length=20, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Subject(models.Model):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="subjects")
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name="subjects")
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=20, unique=True)

    class Meta:
        ordering = ["department__name", "semester__number", "name"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Student(models.Model):
    class Gender(models.TextChoices):
        FEMALE = "F", "Female"
        MALE = "M", "Male"
        OTHER = "O", "Other"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"

    phone_validator = RegexValidator(r"^[0-9+\-\s]{7,20}$", "Enter a valid phone number.")

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True, related_name="student_profile")
    photo = models.ImageField(upload_to="students/", blank=True, null=True)
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    enrollment = models.CharField(max_length=40, unique=True)
    roll_number = models.CharField(max_length=40)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="students")
    semester = models.ForeignKey(Semester, on_delete=models.PROTECT, related_name="students")
    division = models.ForeignKey(Division, on_delete=models.PROTECT, related_name="students")
    phone = models.CharField(max_length=20, validators=[phone_validator])
    email = models.EmailField(unique=True)
    dob = models.DateField("date of birth")
    gender = models.CharField(max_length=1, choices=Gender.choices)
    guardian = models.CharField(max_length=120)
    address = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["department__name", "semester__number", "division__name", "roll_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["department", "semester", "division", "roll_number"],
                name="unique_roll_per_class",
            )
        ]

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def get_absolute_url(self):
        return reverse("students:detail", kwargs={"pk": self.pk})

    def __str__(self) -> str:
        return f"{self.full_name} ({self.enrollment})"

# Create your models here.
