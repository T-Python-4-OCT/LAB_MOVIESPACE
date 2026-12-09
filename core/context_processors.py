from .permissions import is_admin


def roles(request):
    """`is_admin` in every template: show Add / Edit / Delete buttons only to the admin."""
    return {"is_admin": is_admin(request.user)}
