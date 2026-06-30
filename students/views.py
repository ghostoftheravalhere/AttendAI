from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from accounts.mixins import AdminRequiredMixin, is_student
from accounts.utils import student_for_user

from .forms import DepartmentForm, DivisionForm, SemesterForm, StudentForm, SubjectForm
from .models import Department, Division, Semester, Student, Subject


class StudentListView(LoginRequiredMixin, ListView):
    model = Student
    paginate_by = 10
    template_name = "students/student_list.html"

    def get_queryset(self):
        queryset = Student.objects.select_related("department", "semester", "division")
        if is_student(self.request.user):
            student = student_for_user(self.request.user)
            return queryset.filter(pk=student.pk) if student else queryset.none()
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(first_name__icontains=query) | Q(last_name__icontains=query) |
                Q(enrollment__icontains=query) | Q(roll_number__icontains=query) |
                Q(email__icontains=query)
            )
        return queryset


class StudentDetailView(LoginRequiredMixin, DetailView):
    model = Student
    template_name = "students/student_detail.html"

    def get_queryset(self):
        queryset = Student.objects.select_related("department", "semester", "division")
        if is_student(self.request.user):
            student = student_for_user(self.request.user)
            return queryset.filter(pk=student.pk) if student else queryset.none()
        return queryset


class StudentCreateView(AdminRequiredMixin, CreateView):
    model = Student
    form_class = StudentForm
    template_name = "form.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(title="Add Student", cancel_url=reverse_lazy("students:list"), **kwargs)


class StudentUpdateView(AdminRequiredMixin, UpdateView):
    model = Student
    form_class = StudentForm
    template_name = "form.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(title="Edit Student", cancel_url=self.object.get_absolute_url(), **kwargs)


class StudentDeleteView(AdminRequiredMixin, DeleteView):
    model = Student
    success_url = reverse_lazy("students:list")
    template_name = "confirm_delete.html"


class MasterListView(AdminRequiredMixin, ListView):
    template_name = "students/master_list.html"

    def get_queryset(self):
        return {
            "departments": Department.objects.all(),
            "semesters": Semester.objects.all(),
            "divisions": Division.objects.all(),
            "subjects": Subject.objects.select_related("department", "semester"),
        }


class DepartmentCreateView(AdminRequiredMixin, CreateView):
    model = Department
    form_class = DepartmentForm
    template_name = "form.html"
    success_url = reverse_lazy("students:masters")


class SemesterCreateView(AdminRequiredMixin, CreateView):
    model = Semester
    form_class = SemesterForm
    template_name = "form.html"
    success_url = reverse_lazy("students:masters")


class DivisionCreateView(AdminRequiredMixin, CreateView):
    model = Division
    form_class = DivisionForm
    template_name = "form.html"
    success_url = reverse_lazy("students:masters")


class SubjectCreateView(AdminRequiredMixin, CreateView):
    model = Subject
    form_class = SubjectForm
    template_name = "form.html"
    success_url = reverse_lazy("students:masters")

# Create your views here.
