from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["avatar", "birth_date", "city"]
        widgets = {
            "avatar": forms.FileInput(),
            "birth_date": forms.DateInput(attrs={"type": "date"}),
        }