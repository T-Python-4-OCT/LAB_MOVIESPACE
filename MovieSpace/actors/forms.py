from django import forms
from .models import Actor


class ActorForm(forms.ModelForm):

    class Meta:
        model = Actor

        fields = [
            "name",
            "bio",
            "avatar",
        ]

        widgets = {
            "bio": forms.Textarea(attrs={"rows": 5}),
        }