from datetime import date

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from movies.models import Movie


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(_("Profile photo"), upload_to="profiles/", blank=True)
    bio = models.TextField(_("About me"), max_length=300, blank=True)
    city = models.CharField(_("City"), max_length=80, blank=True)
    birth_date = models.DateField(_("Birth date"), null=True, blank=True)
    favorite_category = models.CharField(_("Favorite genre"), max_length=20, choices=Movie.Category.choices, blank=True)

    class Meta:
        verbose_name = _("profile")
        verbose_name_plural = _("profiles")

    def __str__(self):
        return self.user.username

    @property
    def role(self):
        if self.user.is_superuser:
            return _("Admin")
        groups = set(self.user.groups.values_list("name", flat=True))
        if "Editors" in groups:
            return _("Editor")
        if "Moderators" in groups:
            return _("Moderator")
        return ""

    @property
    def age(self):
        if not self.birth_date:
            return None
        today = date.today()
        return today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))
