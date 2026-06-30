from django.contrib import admin
from django.utils.html import format_html

from .models import Department, Division, Semester, Student, Subject


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("photo_preview", "full_name", "enrollment", "roll_number", "department", "semester", "division", "status")
    list_filter = ("department", "semester", "division", "status", "gender")
    search_fields = ("first_name", "last_name", "enrollment", "roll_number", "email", "phone")
    autocomplete_fields = ("user",)

    def photo_preview(self, obj: Student) -> str:
        if obj.photo:
            return format_html('<img src="{}" style="height:42px;width:42px;border-radius:50%;object-fit:cover;">', obj.photo.url)
        return "-"


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ("number",)


@admin.register(Division)
class DivisionAdmin(admin.ModelAdmin):
    list_display = ("name",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "department", "semester")
    list_filter = ("department", "semester")
    search_fields = ("code", "name")

# Register your models here.
