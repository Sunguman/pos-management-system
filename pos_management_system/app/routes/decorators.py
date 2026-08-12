from functools import wraps

from flask import abort
from flask_login import current_user


def role_required(*roles):
    """Restrict a view to users whose role is in `roles`. Admin always passes."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)
            if current_user.role not in roles and not current_user.is_admin:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator
