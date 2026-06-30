from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.forms import modelformset_factory
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from accounts.mixins import AdminRequiredMixin, TeacherRequiredMixin, is_admin_or_teacher, is_student
from accounts.utils import student_for_user

from .forms import AttendanceRecordForm, AttendanceSessionForm
from .models import AttendanceRecord, AttendanceSession
from .services import AttendanceAnalyticsService, AttendanceBulkService


class AttendanceSessionListView(LoginRequiredMixin, ListView):
    model = AttendanceSession
    paginate_by = 12
    template_name = "attendance/session_list.html"

    def get_queryset(self):
        queryset = AttendanceSession.objects.select_related("department", "semester", "division", "subject", "teacher")
        if is_student(self.request.user):
            student = student_for_user(self.request.user)
            queryset = queryset.filter(records__student=student).distinct() if student else queryset.none()
        today = self.request.GET.get("today") or self.kwargs.get("today")
        if today:
            queryset = queryset.filter(date=timezone.localdate())
        return queryset


class AttendanceSessionCreateView(TeacherRequiredMixin, CreateView):
    model = AttendanceSession
    form_class = AttendanceSessionForm
    template_name = "form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        created = AttendanceBulkService().create_missing_records(self.object)
        messages.success(self.request, f"Attendance session created with {created} student records.")
        return response

    def get_context_data(self, **kwargs):
        return super().get_context_data(title="Mark Attendance", cancel_url=reverse_lazy("attendance:list"), **kwargs)


class AttendanceSessionDetailView(LoginRequiredMixin, DetailView):
    model = AttendanceSession
    template_name = "attendance/session_detail.html"

    def get_queryset(self):
        queryset = AttendanceSession.objects.select_related("department", "semester", "division", "subject", "teacher").prefetch_related("records__student")
        if is_student(self.request.user):
            student = student_for_user(self.request.user)
            return queryset.filter(records__student=student).distinct() if student else queryset.none()
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["summary"] = AttendanceAnalyticsService().session_summary(self.object)
        records = self.object.records.select_related("student")
        if is_student(self.request.user):
            student = student_for_user(self.request.user)
            records = records.filter(student=student) if student else records.none()
        context["records"] = records
        return context


class AttendanceSessionUpdateView(TeacherRequiredMixin, UpdateView):
    model = AttendanceSession
    form_class = AttendanceSessionForm
    template_name = "form.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(title="Edit Attendance Session", cancel_url=self.object.get_absolute_url(), **kwargs)


class AttendanceSessionDeleteView(AdminRequiredMixin, DeleteView):
    model = AttendanceSession
    success_url = reverse_lazy("attendance:list")
    template_name = "confirm_delete.html"


@login_required
def bulk_edit_records(request, pk: int):
    if not is_admin_or_teacher(request.user):
        raise PermissionDenied
    session = get_object_or_404(AttendanceSession, pk=pk)
    AttendanceBulkService().create_missing_records(session)
    formset_class = modelformset_factory(AttendanceRecord, form=AttendanceRecordForm, extra=0)
    queryset = session.records.select_related("student")
    if request.method == "POST":
        formset = formset_class(request.POST, queryset=queryset)
        if formset.is_valid():
            formset.save()
            messages.success(request, "Attendance records updated.")
            return redirect(session.get_absolute_url())
    else:
        formset = formset_class(queryset=queryset)
    return render(request, "attendance/bulk_edit.html", {"session": session, "formset": formset})

# Create your views here.
