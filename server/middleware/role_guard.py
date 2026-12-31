"""Role-based access control guard for student, consultant, and admin routes."""
from functools import wraps
from flask import g, jsonify

from middleware.auth_guard import require_auth


def require_role(*allowed_roles):
    """Enforces authentication AND membership in one of allowed_roles."""
    def decorator(fn):
        @wraps(fn)
        @require_auth
        def wrapper(*args, **kwargs):
            if g.user_role not in allowed_roles:
                return (
                    jsonify({
                        "error": f"Access denied. This resource requires role: {', '.join(allowed_roles)}."
                    }),
                    403,
                )
            return fn(*args, **kwargs)
        return wrapper
    return decorator
