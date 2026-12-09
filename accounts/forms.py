from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from movies.localization import localize_form


class RegistrationForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        localize_form(self)
        self.fields["username"].widget.attrs["autocomplete"] = "username"


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        localize_form(self)
