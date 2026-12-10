"""Create the test accounts of the Authorization lab: editor_demo (Editors), moderator_demo (Moderators)
and viewer_demo (Viewer).

    python manage.py create_demo_users --password "Choose-a-password-1"

* Without --password a random password is generated and printed once.
* The existing Admin account is never touched. Running it again only re-checks the groups
  (and sets the password again if you pass --password).
"""
import secrets

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.roles import ensure_groups
from core.permissions import EDITORS_GROUP, MODERATORS_GROUP, VIEWERS_GROUP

DEMO_USERS = (("editor_demo", EDITORS_GROUP), ("moderator_demo", MODERATORS_GROUP), ("viewer_demo", VIEWERS_GROUP))


class Command(BaseCommand):
    help = "Create the editor_demo, moderator_demo and viewer_demo test accounts (the admin account is not changed)."

    def add_arguments(self, parser):
        parser.add_argument("--password", help="Password for all demo accounts")

    def handle(self, *args, password=None, **options):
        groups = ensure_groups()
        new_password = password or secrets.token_urlsafe(9)
        for username, group_name in DEMO_USERS:
            user, created = User.objects.get_or_create(username=username)
            if user.is_superuser or user.is_staff:
                self.stdout.write(self.style.WARNING(f"{username} is a staff account — left unchanged."))
                continue
            user.groups.set([groups[group_name]])  # exactly one group, no extra permissions
            if created or password:
                user.set_password(new_password)
            user.save()
            self.stdout.write(f"{'Created' if created else 'Updated'} {username} -> {group_name}")
        if password is None:
            self.stdout.write(self.style.SUCCESS(f"Password for new demo accounts: {new_password}"))
        else:
            self.stdout.write(self.style.SUCCESS("Demo accounts ready."))
