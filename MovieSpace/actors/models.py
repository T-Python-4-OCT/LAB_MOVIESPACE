from django.db import models
from django.utils.translation import gettext_lazy as _


class Actor(models.Model):
    name = models.CharField(max_length=120)
    bio = models.TextField()
    avatar = models.ImageField(upload_to="actors/avatars/", blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = _("actor")
        verbose_name_plural = _("actors")

    def __str__(self):
        return self.name
