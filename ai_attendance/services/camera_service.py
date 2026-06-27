import logging

import cv2
from django.conf import settings

logger = logging.getLogger("ai_attendance.camera")


class CameraService:
    def __init__(self, camera_index: int | None = None) -> None:
        self.camera_index = settings.CAMERA_INDEX if camera_index is None else camera_index

    def is_available(self) -> bool:
        camera = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        try:
            return bool(camera.isOpened())
        finally:
            camera.release()

    def capture_frame(self):
        camera = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        try:
            if not camera.isOpened():
                logger.error("Camera index %s could not be opened.", self.camera_index)
                raise RuntimeError("No camera found or permission denied.")
            ok, frame = camera.read()
            if not ok or frame is None:
                raise RuntimeError("Camera frame could not be captured.")
            return frame
        finally:
            camera.release()
