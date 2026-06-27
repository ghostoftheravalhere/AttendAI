import logging

import cv2
import numpy as np
from django.conf import settings

from .utils import DetectedFace, detect_single_face, image_file_to_array

logger = logging.getLogger("ai_attendance.embedding")


class EmbeddingService:
    model_name = "opencv-histogram"

    def generate_from_upload(self, image_file) -> tuple[list[float], float]:
        image = image_file_to_array(image_file)
        return self.generate_from_array(image)

    def generate_from_array(self, image: np.ndarray) -> tuple[list[float], float]:
        face = detect_single_face(image)
        deepface_vector = self._try_deepface(face)
        if deepface_vector:
            self.model_name = "deepface"
            return deepface_vector, face.quality_score
        self.model_name = "opencv-histogram"
        return self._opencv_embedding(face), face.quality_score

    def _try_deepface(self, face: DetectedFace) -> list[float] | None:
        try:
            from deepface import DeepFace
            representations = DeepFace.represent(
                img_path=face.image,
                model_name="Facenet",
                enforce_detection=False,
            )
            if representations:
                return [float(value) for value in representations[0]["embedding"]]
        except Exception as exc:
            logger.info("DeepFace embedding unavailable, using OpenCV fallback: %s", exc)
        return None

    def _opencv_embedding(self, face: DetectedFace) -> list[float]:
        resized = cv2.resize(face.image, (settings.IMAGE_SIZE, settings.IMAGE_SIZE))
        hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256])
        normalized = cv2.normalize(hist, hist).flatten()
        return [float(value) for value in normalized]
