from django import forms

from students.forms import BootstrapFormMixin

from .models import AttendanceRecord, AttendanceSession


class AttendanceSessionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = AttendanceSession
        fields = ["date", "department", "semester", "division", "subject", "teacher", "remarks"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._bootstrap_fields()


class AttendanceRecordForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = AttendanceRecord
        fields = ["status", "note"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._bootstrap_fields()
