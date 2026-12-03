from django.db import models


class Actor(models.Model):
    name = models.CharField(max_length=120)
    bio = models.TextField(blank=True)
    avatar_url = models.URLField(blank=True, help_text="Optional IMDb image URL.")
    avatar_upload = models.ImageField(upload_to="actors/", blank=True, null=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def image_url(self):
        return self.avatar_upload.url if self.avatar_upload else self.avatar_url