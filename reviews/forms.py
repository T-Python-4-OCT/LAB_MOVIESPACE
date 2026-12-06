from django import forms

from .models import Review


class ReviewForm(forms.ModelForm):
    """Add Review form on the movie page. The score is a required choice from 1 to 5."""

    class Meta:
        model = Review
        fields = ["score", "text"]
        labels = {"score": "Your score", "text": "Your review"}
        widgets = {
            "score": forms.RadioSelect(attrs={"class": "star-input"}),
            "text": forms.Textarea(attrs={"rows": 4, "placeholder": "What did you think of the story, acting and visuals?"}),
        }
        error_messages = {
            "score": {"required": "Choose a score from 1 to 5.", "invalid_choice": "The score must be between 1 and 5."},
            "text": {"required": "Write a few words about the movie."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # only the five scores, 1 -> 5 (no empty "---------" choice); they are drawn as stars, left to right
        self.fields["score"].choices = list(Review.Score.choices)

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text) < 3:
            raise forms.ValidationError("Your review is too short — write at least 3 characters.")
        return text
