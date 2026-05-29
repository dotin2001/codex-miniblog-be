from flask import g

from app.errors.handlers import ApiError
from app.extensions import db
from app.models import User
from app.schemas.user_schema import serialize_user


def get_user_by_id(user_id, not_found_status=404):
    user = db.session.get(User, user_id)
    if user is None:
        raise ApiError("User not found", not_found_status)
    return user


def get_authenticated_user():
    user = getattr(g, "current_user", None)
    if user is None:
        raise ApiError("Authentication required", 401)
    return user


def update_profile(user, payload):
    if payload["user_name"] is not None:
        user.user_name = payload["user_name"]
        for blog in user.blogs:
            blog.author = payload["user_name"]

    if payload["avt_img"] is not None:
        user.avt_img = payload["avt_img"]

    if payload["description"] is not None:
        user.description = payload["description"]

    db.session.commit()
    return user


def serialize_current_user():
    return serialize_user(get_authenticated_user())
