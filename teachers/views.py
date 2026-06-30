from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from accounts.mixins import AdminRequiredMixin, TeacherRequiredMixin

from .forms import TeacherForm
from .models import Teacher


class TeacherListView(TeacherRequiredMixin, ListView):
    model = Teacher
    paginate_by = 10
    template_name = "teachers/teacher_list.html"

    def get_queryset(self):
        queryset = Teacher.objects.select_related("department").prefetch_related("subjects")
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(first_name__icontains=query) | Q(last_name__icontains=query) |
                Q(employee_id__icontains=query) | Q(email__icontains=query)
            )
        return queryset


class TeacherDetailView(TeacherRequiredMixin, DetailView):
    model = Teacher
    template_name = "teachers/teacher_detail.html"


class TeacherCreateView(AdminRequiredMixin, CreateView):
    model = Teacher
    form_class = TeacherForm
    template_name = "form.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(title="Add Teacher", cancel_url=reverse_lazy("teachers:list"), **kwargs)


class TeacherUpdateView(AdminRequiredMixin, UpdateView):
    model = Teacher
    form_class = TeacherForm
    template_name = "form.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(title="Edit Teacher", cancel_url=self.object.get_absolute_url(), **kwargs)


class TeacherDeleteView(AdminRequiredMixin, DeleteView):
    model = Teacher
    success_url = reverse_lazy("teachers:list")
    template_name = "confirm_delete.html"

# Create your views here.
