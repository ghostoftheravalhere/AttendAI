from django.contrib import admin
from django.utils.html import format_html

from .models import RecognitionLog, StudentEmbedding, StudentImage


@admin.register(StudentImage)
class StudentImageAdmin(admin.ModelAdmin):
    list_display = ("preview", "student", "created_at")
    list_filter = ("created_at",)
    search_fields = ("student__first_name", "student__last_name", "student__enrollment")

    def preview(self, obj: StudentImage) -> str:
        if obj.image:
            return format_html('<img src="{}" style="height:42px;width:42px;border-radius:50%;object-fit:cover;">', obj.image.url)
        return "-"


@admin.register(StudentEmbedding)
class StudentEmbeddingAdmin(admin.ModelAdmin):
    list_display = ("student", "model_name", "quality_score", "created_at")
    list_filter = ("model_name", "created_at")
    search_fields = ("student__first_name", "student__last_name", "student__enrollment")


@admin.register(RecognitionLog)
class RecognitionLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "result", "student", "confidence", "message", "frame_preview")
    list_filter = ("result", "created_at")
    search_fields = ("student__first_name", "student__last_name", "student__enrollment", "message")

    def frame_preview(self, obj: RecognitionLog) -> str:
        if obj.frame:
            return format_html('<img src="{}" style="height:42px;width:42px;border-radius:6px;object-fit:cover;">', obj.frame.url)
        return "-"

# Register your models here.
