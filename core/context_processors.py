from .permissions import user_role


def roles(request):
    """Available in every template:
    * user_role      -> "Admin" / "Editor" / "Moderator" / "Viewer" (shown in the header and on the profile)
    * can_open_admin -> only staff can open the Django admin panel (/admin/)
    Buttons use Django's own `perms` variable, e.g. {% if perms.movies.delete_movie %}.
    """
    return {"user_role": user_role(request.user),
            "can_open_admin": request.user.is_active and request.user.is_staff}
