from django import forms

from .models import Actor
from movies.localization import localize_form


class ActorForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        localize_form(self)

    class Meta:
        model = Actor
        fields = ["name", "bio", "avatar"]
        widgets = {"bio": forms.Textarea(attrs={"rows": 5})}
