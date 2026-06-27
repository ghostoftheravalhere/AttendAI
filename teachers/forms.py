from django import forms

from students.forms import BootstrapFormMixin

from .models import Teacher


class TeacherForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Teacher
        fields = [
            "user", "photo", "first_name", "last_name", "employee_id", "department",
            "subjects", "phone", "email", "qualification", "address", "status",
        ]
        widgets = {
            "subjects": forms.CheckboxSelectMultiple,
            "address": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._bootstrap_fields()
