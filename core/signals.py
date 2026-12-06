"""Delete image files from disk when their database row is deleted or the image is replaced."""
from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver

from actors.models import Actor, Director
from movies.models import Movie, MovieImage

IMAGE_FIELDS = {Movie: "featured_image", MovieImage: "image", Actor: "avatar", Director: "avatar"}


def _delete_file(file_field):
    if file_field and file_field.name and file_field.storage.exists(file_field.name):
        file_field.storage.delete(file_field.name)


@receiver(post_delete)
def remove_file_on_delete(sender, instance, **kwargs):
    if sender in IMAGE_FIELDS:
        _delete_file(getattr(instance, IMAGE_FIELDS[sender]))


@receiver(pre_save)
def remove_old_file_on_change(sender, instance, **kwargs):
    if sender not in IMAGE_FIELDS or not instance.pk:
        return
    field = IMAGE_FIELDS[sender]
    old = sender.objects.filter(pk=instance.pk).values_list(field, flat=True).first()
    new = getattr(instance, field)
    if old and old != (new.name if new else ""):
        storage = getattr(instance, field).storage
        if storage.exists(old):
            storage.delete(old)
