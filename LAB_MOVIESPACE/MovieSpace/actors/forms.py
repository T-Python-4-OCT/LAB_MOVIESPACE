from django import forms

from .models import Actor


class ActorForm(forms.ModelForm):

    class Meta:
        model = Actor

        fields = [
            'name',
            'bio',
            'avatar'
        ]

        widgets = {
            'name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),

            'bio': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4
                }
            ),

            'avatar': forms.ClearableFileInput(
                attrs={'class': 'form-control'}
            )
        }