from django.contrib import admin

from .models import AttendanceRecord, AttendanceSession


class AttendanceRecordInline(admin.TabularInline):
    model = AttendanceRecord
    extra = 0
    autocomplete_fields = ("student",)


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ("date", "subject", "teacher", "department", "semester", "division")
    list_filter = ("date", "department", "semester", "division", "subject")
    search_fields = ("subject__name", "subject__code", "teacher__first_name", "teacher__last_name")
    inlines = [AttendanceRecordInline]


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ("session", "student", "status", "marked_at", "updated_at")
    list_filter = ("status", "session__date", "session__department")
    search_fields = ("student__first_name", "student__last_name", "student__enrollment")

# Register your models here.
