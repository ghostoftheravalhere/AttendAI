from dataclasses import dataclass

from ai_attendance.models import StudentEmbedding
from ai_attendance.config import get_confidence_threshold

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
    _embedding_cache: list[tuple[int, str, list[float]]] | None = None
    _cache_signature: tuple[int, int | None] | None = None

    def __init__(self, threshold: float | None = None) -> None:
        raw_threshold = get_confidence_threshold() if threshold is None else threshold
        self.threshold = raw_threshold / 100 if raw_threshold > 1 else raw_threshold
        self.embedding_service = EmbeddingService()

    @classmethod
    def clear_cache(cls) -> None:
        cls._embedding_cache = None
        cls._cache_signature = None

    @classmethod
    def _registered_embeddings(cls) -> list[tuple[int, str, list[float]]]:
        aggregate = StudentEmbedding.objects.order_by("-id").values_list("id", flat=True).first()
        count = StudentEmbedding.objects.count()
        signature = (count, aggregate)
        if cls._embedding_cache is None or cls._cache_signature != signature:
            cls._embedding_cache = [
                (embedding.student_id, embedding.student.full_name, embedding.vector)
                for embedding in StudentEmbedding.objects.select_related("student").only(
                    "student_id", "student__first_name", "student__last_name", "vector"
                )
            ]
            cls._cache_signature = signature
        return cls._embedding_cache

    def recognize_array(self, image) -> RecognitionResult:
        vector, _quality = self.embedding_service.generate_from_array(image)
        best_student_id = None
        best_student_name = "Unknown Person"
        best_score = 0.0
        for student_id, student_name, stored_vector in self._registered_embeddings():
            if len(vector) != len(stored_vector):
                continue
            score = cosine_similarity(vector, stored_vector)
            if score > best_score:
                best_score = score
                best_student_id = student_id
                best_student_name = student_name
        if best_student_id and best_score >= self.threshold:
            return RecognitionResult(best_student_id, best_student_name, round(best_score * 100, 2), True, "Recognized")
        return RecognitionResult(None, "Unknown Person", round(best_score * 100, 2), False, "Unknown Person")
