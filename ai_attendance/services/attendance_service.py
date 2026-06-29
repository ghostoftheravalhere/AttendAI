from dataclasses import dataclass

from django.utils import timezone

from ai_attendance.models import RecognitionLog
from attendance.models import AttendanceRecord, AttendanceSession
from students.models import Student
from teachers.models import Teacher


@dataclass(frozen=True)
class MarkAttendanceResult:
    log: RecognitionLog
    created: bool


class AIAttendanceService:
    def mark_present(self, *, student: Student, teacher: Teacher, session: AttendanceSession, confidence: float, frame=None) -> MarkAttendanceResult:
        existing = AttendanceRecord.objects.filter(
            student=student,
            session=session,
            status__in=[
                AttendanceRecord.Status.PRESENT,
                AttendanceRecord.Status.LATE,
                AttendanceRecord.Status.EXCUSED,
            ],
        ).first()
        if existing:
            log = RecognitionLog.objects.create(
                student=student,
                result=RecognitionLog.Result.DUPLICATE,
                confidence=confidence,
                message="Attendance Already Marked",
                frame=frame,
            )
            return MarkAttendanceResult(log=log, created=False)
        record, created = AttendanceRecord.objects.get_or_create(
            session=session,
            student=student,
            defaults={"status": AttendanceRecord.Status.PRESENT, "marked_at": timezone.now()},
        )
        if not created:
            record.status = AttendanceRecord.Status.PRESENT
            record.marked_at = timezone.now()
            record.save(update_fields=["status", "marked_at", "updated_at"])
        log = RecognitionLog.objects.create(
            student=student,
            result=RecognitionLog.Result.MARKED,
            confidence=confidence,
            message="Attendance Marked",
            frame=frame,
        )
        return MarkAttendanceResult(log=log, created=True)
