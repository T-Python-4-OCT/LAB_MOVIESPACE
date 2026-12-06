from datetime import date

from django.db import models


class Actor(models.Model):
    name = models.CharField(max_length=128)
    bio = models.TextField()
    birth_date = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to="actors/", default="actors/default.png")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def age(self):
        if not self.birth_date:
            return None
        today = date.today()
        born = self.birth_date
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))
