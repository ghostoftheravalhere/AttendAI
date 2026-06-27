from dataclasses import dataclass

from django.conf import settings

from ai_attendance.models import StudentEmbedding

from .embedding_service import EmbeddingService
from .utils import cosine_similarity


@dataclass(frozen=True)
class RecognitionResult:
    student_id: int | None
    student_name: str
    confidence: float
    accepted: bool
    message: str


class RecognitionService:
    def __init__(self, threshold: float | None = None) -> None:
        self.threshold = settings.FACE_THRESHOLD if threshold is None else threshold
        self.embedding_service = EmbeddingService()

    def recognize_array(self, image) -> RecognitionResult:
        vector, _quality = self.embedding_service.generate_from_array(image)
        best_embedding = None
        best_score = 0.0
        for embedding in StudentEmbedding.objects.select_related("student"):
            score = cosine_similarity(vector, embedding.vector) * 100
            if score > best_score:
                best_score = score
                best_embedding = embedding
        if best_embedding and best_score >= self.threshold:
            student = best_embedding.student
            return RecognitionResult(student.pk, student.full_name, round(best_score, 2), True, "Recognized")
        return RecognitionResult(None, "Unknown Person", round(best_score, 2), False, "Unknown Person")
