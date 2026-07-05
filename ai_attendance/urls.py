from django.urls import path

from . import views

app_name = "ai_attendance"

urlpatterns = [
    path("register/", views.register_faces, name="register"),
    path("camera/", views.camera_status, name="camera"),
    path("start/", views.start_recognition, name="start"),
    path("settings/", views.recognition_settings, name="settings"),
    path("history/", views.recognition_history, name="history"),
    path("test/", views.test_recognition, name="test"),
]
