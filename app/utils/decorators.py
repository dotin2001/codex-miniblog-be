from functools import wraps

from flask import g
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.errors.handlers import ApiError
from app.services import user_service


def _load_current_user():
    if hasattr(g, "current_user"):
        return g.current_user

    user_id = get_jwt_identity()
    if user_id is None:
        raise ApiError("Authentication required", 401)

    g.current_user = user_service.get_user_by_id(int(user_id), not_found_status=401)
    return g.current_user


def current_user():
    return _load_current_user()


def access_token_required(view_func):
    @wraps(view_func)
    @jwt_required()
    def wrapper(*args, **kwargs):
        _load_current_user()
        return view_func(*args, **kwargs)

    return wrapper


def admin_required(view_func):
    @wraps(view_func)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user = _load_current_user()
        if user.role != "admin":
            raise ApiError("Admin access required", 403)
        return view_func(*args, **kwargs)

    return wrapper


def owner_or_admin_required(owner_id_getter):
    def decorator(view_func):
        @wraps(view_func)
        @jwt_required()
        def wrapper(*args, **kwargs):
            user = _load_current_user()
            owner_id = owner_id_getter(*args, **kwargs)

            if user.role != "admin" and user.id != owner_id:
                raise ApiError("You do not have permission to perform this action", 403)

            return view_func(*args, **kwargs)

        return wrapper

    return decorator
