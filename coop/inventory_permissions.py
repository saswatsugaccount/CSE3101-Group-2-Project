"""Who may do what in Deliveries and Inventory, based on User.role."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from accounts.models import User

Role = User.Role
EVERYONE = (Role.ADMIN, Role.MANAGER, Role.STAFF, Role.FARMER)
OFFICE = (Role.ADMIN, Role.MANAGER, Role.STAFF)
RECORDERS = (Role.ADMIN, Role.STAFF)


def role_of(user):
    return Role.ADMIN if user.is_superuser else user.role


def can_edit(user, record):
    role = role_of(user)
    return role == Role.ADMIN or (role == Role.STAFF and record.recorded_by_id == user.pk)


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if role_of(request.user) not in roles:
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapper
    return decorator
