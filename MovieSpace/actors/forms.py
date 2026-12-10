from django import forms

from .models import Actor


class ActorForm(forms.ModelForm):
    class Meta:
        model = Actor
        fields = ["name", "bio", "avatar"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Actor's full name"}),
            "bio": forms.Textarea(
                attrs={"rows": 5, "placeholder": "A short biography..."}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        self.fields["avatar"].required = False
