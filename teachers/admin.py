from django.contrib import admin
from django.utils.html import format_html

from .models import Teacher


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("photo_preview", "full_name", "employee_id", "department", "email", "status")
    list_filter = ("department", "status")
    search_fields = ("first_name", "last_name", "employee_id", "email", "phone")
    filter_horizontal = ("subjects",)

    def photo_preview(self, obj: Teacher) -> str:
        if obj.photo:
            return format_html('<img src="{}" style="height:42px;width:42px;border-radius:50%;object-fit:cover;">', obj.photo.url)
        return "-"

# Register your models here.
