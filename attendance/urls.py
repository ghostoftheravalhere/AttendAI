from django.urls import path

from . import views

app_name = "attendance"

urlpatterns = [
    path("", views.AttendanceSessionListView.as_view(), name="list"),
    path("today/", views.AttendanceSessionListView.as_view(), {"today": "1"}, name="today"),
    path("mark/", views.AttendanceSessionCreateView.as_view(), name="mark"),
    path("<int:pk>/", views.AttendanceSessionDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.AttendanceSessionUpdateView.as_view(), name="edit"),
    path("<int:pk>/delete/", views.AttendanceSessionDeleteView.as_view(), name="delete"),
    path("<int:pk>/records/", views.bulk_edit_records, name="bulk_edit"),
]
