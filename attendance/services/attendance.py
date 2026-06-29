from django.db.models import Count, Q

from attendance.models import AttendanceRecord, AttendanceSession
from students.models import Student


class AttendanceBulkService:
    def create_missing_records(self, session: AttendanceSession) -> int:
        students = Student.objects.filter(
            department=session.department,
            semester=session.semester,
            division=session.division,
            status=Student.Status.ACTIVE,
        )
        created = 0
        for student in students:
            _, was_created = AttendanceRecord.objects.get_or_create(
                session=session,
                student=student,
                defaults={"status": AttendanceRecord.Status.ABSENT},
            )
            created += int(was_created)
        return created


class AttendanceAnalyticsService:
    present_filter = Q(status__in=[
        AttendanceRecord.Status.PRESENT,
        AttendanceRecord.Status.LATE,
        AttendanceRecord.Status.EXCUSED,
    ])

    def percentage_for_student(self, student: Student) -> float:
        records = AttendanceRecord.objects.filter(student=student)
        total = records.count()
        if total == 0:
            return 0.0
        present = records.filter(self.present_filter).count()
        return round((present / total) * 100, 2)

    def session_summary(self, session: AttendanceSession) -> dict[str, int]:
        aggregate = session.records.aggregate(
            total=Count("id"),
            present=Count("id", filter=self.present_filter),
            absent=Count("id", filter=Q(status=AttendanceRecord.Status.ABSENT)),
        )
        return {key: value or 0 for key, value in aggregate.items()}
