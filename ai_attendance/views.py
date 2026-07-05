from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.mixins import is_admin_or_teacher
from attendance.models import AttendanceSession
from students.models import Student
from teachers.models import Teacher

from .config import default_confidence_threshold, get_confidence_threshold, reset_confidence_threshold, save_confidence_threshold
from .forms import AIRecognitionSettingsForm, FaceRegistrationForm, RecognitionSessionForm
from .models import RecognitionLog, StudentEmbedding, StudentImage
from .services import AIAttendanceService, CameraService, EmbeddingService, RecognitionService
from .services.utils import (
    FaceProcessingError,
    MultipleFacesFound,
    NoFaceFound,
    PoorLighting,
    data_url_to_content_file,
    image_file_to_array,
)


def _teacher_for_user(user):
    return Teacher.objects.filter(user=user).first()


def _require_teacher_or_admin(user):
    if not is_admin_or_teacher(user):
        raise PermissionDenied


def _require_super_admin(user):
    if not user.is_superuser:
        raise PermissionDenied


def _available_sessions(user):
    queryset = AttendanceSession.objects.select_related("subject", "teacher", "department", "semester", "division").filter(date=timezone.localdate())
    teacher = _teacher_for_user(user)
    if teacher and not user.is_superuser:
        queryset = queryset.filter(teacher=teacher)
    return queryset


@login_required
def register_faces(request):
    _require_teacher_or_admin(request.user)
    form = FaceRegistrationForm(request.POST or None, request.FILES or None, max_images=settings.MAX_IMAGES_PER_STUDENT)
    if request.method == "POST" and form.is_valid():
        student = form.cleaned_data["student"]
        files = request.FILES.getlist("images")
        service = EmbeddingService()
        created = 0
        failed = 0
        for image_file in files:
            student_image = StudentImage.objects.create(student=student, image=image_file)
            try:
                vector, quality = service.generate_from_upload(student_image.image)
                StudentEmbedding.objects.create(
                    student=student,
                    image=student_image,
                    vector=vector,
                    model_name=service.model_name,
                    quality_score=quality,
                )
                created += 1
            except FaceProcessingError as exc:
                failed += 1
                student_image.delete()
                messages.warning(request, f"{image_file.name}: {exc}")
            except Exception as exc:
                failed += 1
                student_image.delete()
                messages.warning(request, f"{image_file.name}: embedding failed ({exc}).")
        RecognitionService.clear_cache()
        if created:
            messages.success(request, f"Registered {created} face image(s) for {student.full_name}.")
        if failed:
            messages.warning(request, f"{failed} image(s) could not be registered.")
    return render(request, "ai_attendance/register.html", {"form": form})


@login_required
def camera_status(request):
    _require_teacher_or_admin(request.user)
    available = CameraService().is_available()
    if not available:
        RecognitionLog.objects.create(result=RecognitionLog.Result.CAMERA_ERROR, message="No camera found or permission denied.")
    return render(request, "ai_attendance/camera.html", {"available": available, "camera_index": settings.CAMERA_INDEX})


@login_required
def start_recognition(request):
    _require_teacher_or_admin(request.user)
    queryset = _available_sessions(request.user)
    form = RecognitionSessionForm(request.GET or None, queryset=queryset)
    session_count = queryset.count()
    threshold = get_confidence_threshold()
    return render(
        request,
        "ai_attendance/start.html",
        {
            "form": form,
            "threshold": round(threshold * 100, 2),
            "has_embeddings": StudentEmbedding.objects.exists(),
            "session_count": session_count,
        },
    )


@login_required
def recognition_history(request):
    _require_teacher_or_admin(request.user)
    logs = RecognitionLog.objects.select_related("student")[:100]
    return render(request, "ai_attendance/history.html", {"logs": logs})


@login_required
def recognition_settings(request):
    _require_super_admin(request.user)
    current_threshold = get_confidence_threshold()
    if request.method == "POST" and request.POST.get("action") == "reset":
        reset_confidence_threshold()
        messages.success(request, "AI confidence threshold reset to the project default.")
        return redirect("ai_attendance:settings")

    form = AIRecognitionSettingsForm(
        request.POST or None,
        initial={"confidence_threshold": current_threshold},
    )
    if request.method == "POST" and form.is_valid():
        threshold = save_confidence_threshold(form.cleaned_data["confidence_threshold"])
        messages.success(request, f"AI confidence threshold saved at {threshold:.2f}.")
        return redirect("ai_attendance:settings")

    return render(
        request,
        "ai_attendance/settings.html",
        {
            "form": form,
            "current_threshold": current_threshold,
            "default_threshold": default_confidence_threshold(),
        },
    )


@login_required
def test_recognition(request):
    _require_teacher_or_admin(request.user)
    if request.method == "GET":
        return JsonResponse({
            "camera_available": CameraService().is_available(),
            "registered_embeddings": StudentEmbedding.objects.count(),
            "threshold": get_confidence_threshold(),
        })
    session = get_object_or_404(_available_sessions(request.user), pk=request.POST.get("session"))
    frame_data = request.POST.get("frame", "")
    frame_file = None
    try:
        frame_file = data_url_to_content_file(frame_data, name=f"recognition-{timezone.now():%Y%m%d%H%M%S}.jpg")
        image = image_file_to_array(frame_file)
        result = RecognitionService().recognize_array(image)
        if not result.accepted or result.student_id is None:
            log = RecognitionLog.objects.create(
                result=RecognitionLog.Result.UNKNOWN,
                confidence=result.confidence,
                message="Unknown face ignored.",
                frame=frame_file,
            )
            return JsonResponse({"status": log.result, "message": log.message, "confidence": result.confidence, "name": "Unknown Person"})
        student = Student.objects.get(pk=result.student_id)
        teacher = _teacher_for_user(request.user) or session.teacher
        marked = AIAttendanceService().mark_present(
            student=student,
            teacher=teacher,
            session=session,
            confidence=result.confidence,
            frame=frame_file,
        )
        return JsonResponse({
            "status": marked.log.result,
            "message": marked.log.message,
            "confidence": result.confidence,
            "name": student.full_name,
        })
    except NoFaceFound as exc:
        log = RecognitionLog.objects.create(result=RecognitionLog.Result.NO_FACE, message=str(exc), frame=frame_file)
    except MultipleFacesFound as exc:
        log = RecognitionLog.objects.create(result=RecognitionLog.Result.MULTIPLE_FACES, message=str(exc), frame=frame_file)
    except PoorLighting as exc:
        log = RecognitionLog.objects.create(result=RecognitionLog.Result.ERROR, message=str(exc), frame=frame_file)
    except FaceProcessingError as exc:
        log = RecognitionLog.objects.create(result=RecognitionLog.Result.ERROR, message=str(exc), frame=frame_file)
    except Exception as exc:
        log = RecognitionLog.objects.create(result=RecognitionLog.Result.ERROR, message="Recognition failed.", frame=frame_file)
        return JsonResponse({"status": log.result, "message": f"{log.message} {exc}", "confidence": 0}, status=400)
    return JsonResponse({"status": log.result, "message": log.message, "confidence": 0}, status=400)

# Create your views here.
