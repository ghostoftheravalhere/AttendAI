from django.urls import path

from . import views

app_name = "students"

urlpatterns = [
    path("", views.StudentListView.as_view(), name="list"),
    path("add/", views.StudentCreateView.as_view(), name="add"),
    path("<int:pk>/", views.StudentDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.StudentUpdateView.as_view(), name="edit"),
    path("<int:pk>/delete/", views.StudentDeleteView.as_view(), name="delete"),
    path("masters/", views.MasterListView.as_view(), name="masters"),
    path("masters/departments/add/", views.DepartmentCreateView.as_view(), name="department_add"),
    path("masters/semesters/add/", views.SemesterCreateView.as_view(), name="semester_add"),
    path("masters/divisions/add/", views.DivisionCreateView.as_view(), name="division_add"),
    path("masters/subjects/add/", views.SubjectCreateView.as_view(), name="subject_add"),
]
