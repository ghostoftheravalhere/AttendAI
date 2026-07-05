from django import forms

from attendance.models import AttendanceSession
from students.forms import BootstrapFormMixin
from students.models import Student

from .config import MAX_CONFIDENCE_THRESHOLD, MIN_CONFIDENCE_THRESHOLD


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def clean(self, data, initial=None):
        files = data if isinstance(data, (list, tuple)) else [data]
        return [super(MultipleFileField, self).clean(file, initial) for file in files]


class FaceRegistrationForm(BootstrapFormMixin, forms.Form):
    student = forms.ModelChoiceField(queryset=Student.objects.filter(status=Student.Status.ACTIVE))
    images = MultipleFileField(
        widget=MultipleFileInput(attrs={"multiple": True, "accept": "image/*"}),
        help_text="Upload clear face images for the selected student.",
    )

    def __init__(self, *args, **kwargs):
        self.max_images = kwargs.pop("max_images")
        super().__init__(*args, **kwargs)
        self._bootstrap_fields()

    def clean_images(self):
        files = self.files.getlist("images")
        if not files:
            raise forms.ValidationError("Upload at least one image.")
        if len(files) > self.max_images:
            raise forms.ValidationError(f"Upload no more than {self.max_images} images at a time.")
        for file in files:
            if file.size > 5 * 1024 * 1024:
                raise forms.ValidationError(f"{file.name} is larger than 5 MB.")
            if file.content_type and not file.content_type.startswith("image/"):
                raise forms.ValidationError(f"{file.name} is not an image file.")
        return files


class RecognitionSessionForm(BootstrapFormMixin, forms.Form):
    session = forms.ModelChoiceField(queryset=AttendanceSession.objects.none())

    def __init__(self, *args, **kwargs):
        queryset = kwargs.pop("queryset")
        super().__init__(*args, **kwargs)
        self.fields["session"].queryset = queryset
        self._bootstrap_fields()


class AIRecognitionSettingsForm(BootstrapFormMixin, forms.Form):
    confidence_threshold = forms.FloatField(
        min_value=MIN_CONFIDENCE_THRESHOLD,
        max_value=MAX_CONFIDENCE_THRESHOLD,
        widget=forms.NumberInput(attrs={
            "step": "0.01",
            "min": f"{MIN_CONFIDENCE_THRESHOLD:.2f}",
            "max": f"{MAX_CONFIDENCE_THRESHOLD:.2f}",
            "data-threshold-input": "number",
        }),
        help_text="Accepted values are between 0.10 and 1.00.",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._bootstrap_fields()
