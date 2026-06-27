from dataclasses import dataclass


@dataclass(frozen=True)
class FaceAttendanceCandidate:
    enrollment: str
    confidence: float


class FaceAttendanceService:
    """Extension point for future OpenCV-backed face attendance."""

    def identify_students(self, image_path: str) -> list[FaceAttendanceCandidate]:
        return []

    def is_ready(self) -> bool:
        return False
