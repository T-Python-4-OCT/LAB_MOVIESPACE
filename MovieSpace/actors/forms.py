from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Actor


class ActorForm(forms.ModelForm):
    class Meta:
        model = Actor
        fields = ["name", "bio", "avatar"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": _("e.g. Emma Stone")}),
            "bio": forms.Textarea(attrs={"rows": 5, "placeholder": _("A short biography")}),
            "avatar": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }
        labels = {
            "name": _("Name"),
            "bio": _("Bio"),
            "avatar": _("Avatar"),
        }
