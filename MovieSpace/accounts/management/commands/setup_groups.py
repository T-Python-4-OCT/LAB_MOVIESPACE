from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = 'Create Editors and Moderators with the MovieSpace lab permissions.'

    def handle(self, *args, **options):
        with transaction.atomic():
            editors, _ = Group.objects.get_or_create(name='Editors')
            moderators, _ = Group.objects.get_or_create(name='Moderators')
            permissions = []
            for app, model in [('movies', 'movie'), ('actors', 'actor')]:
                for action in ['view', 'add', 'change', 'delete']:
                    permissions.append(self.get_permission(app, model, action))
            editors.permissions.set(permissions)
            moderators.permissions.set([
                self.get_permission('movies', 'review', 'delete')
            ])
        self.stdout.write(self.style.SUCCESS('Editors and Moderators are ready.'))

    def get_permission(self, app, model, action):
        try:
            return Permission.objects.get(
                content_type__app_label=app,
                content_type__model=model,
                codename=f'{action}_{model}'
            )
        except Permission.DoesNotExist as exc:
            raise CommandError('Run python manage.py migrate first.') from exc
