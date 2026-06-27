from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse

from students.models import Department, Subject


class Teacher(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"

    phone_validator = RegexValidator(r"^[0-9+\-\s]{7,20}$", "Enter a valid phone number.")

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True)
    photo = models.ImageField(upload_to="teachers/", blank=True, null=True)
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    employee_id = models.CharField(max_length=40, unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="teachers")
    subjects = models.ManyToManyField(Subject, blank=True, related_name="teachers")
    phone = models.CharField(max_length=20, validators=[phone_validator])
    email = models.EmailField(unique=True)
    qualification = models.CharField(max_length=160)
    address = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["first_name", "last_name"]

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def get_absolute_url(self):
        return reverse("teachers:detail", kwargs={"pk": self.pk})

    def __str__(self) -> str:
        return f"{self.full_name} ({self.employee_id})"

# Create your models here.
