from django import forms
from core.forms import ImageValidationMixin
from .models import Actor


class ActorForm(ImageValidationMixin, forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields["name"].widget.attrs["placeholder"] = "Full name"
            self.fields["bio"].widget.attrs["placeholder"] = "Write a short biography..."
            self.fields["avatar"].help_text = "Upload a portrait (up to 10 MB)."

    class Meta:
        model = Actor
        fields = ['name', 'bio', 'avatar']
        labels = {'avatar': 'Portrait'}
        widgets = {'bio': forms.Textarea(attrs={'rows': 6})}
        help_texts = {'avatar': 'Choose a new portrait (up to 10 MB), or keep the current one.'}
