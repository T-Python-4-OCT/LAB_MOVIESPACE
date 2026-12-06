from django import forms

from .models import Actor


class ActorForm(forms.ModelForm):
    class Meta:
        model = Actor
        fields = ["name", "bio", "avatar"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Actor name"}),
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "A short biography"}),
            "avatar": forms.FileInput(attrs={"class": "form-control", "accept": "image/*"}),
        }