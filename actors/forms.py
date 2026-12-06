from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Actor


class ActorForm(forms.ModelForm):
    class Meta:
        model = Actor
        fields = ["name", "birth_date", "bio", "avatar"]
        labels = {"name": _("Name"), "birth_date": _("Birth date"), "bio": _("Bio"), "avatar": _("Avatar")}
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Tom Hanks"}),
            "birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "bio": forms.Textarea(attrs={"rows": 5, "placeholder": _("A short biography")}),
            "avatar": forms.FileInput(attrs={"accept": "image/*"}),
        }
