from app.errors.handlers import ApiError
from app.extensions import db
from app.models import User, UserAuth
from app.schemas.user_schema import serialize_user
from app.services import token_service, user_service
from app.utils.security import hash_password, verify_password


def register_user(payload):
    existing_user = User.query.filter_by(email=payload["email"]).first()
    if existing_user:
        raise ApiError("Email is already registered", 409)

    user = User(
        email=payload["email"],
        password=hash_password(payload["password"]),
        user_name=payload["user_name"],
    )

    user_auth = UserAuth(provider="password")
    user.auths.append(user_auth)

    db.session.add(user)
    db.session.commit()

    return user


def login_user(payload):
    user = User.query.filter_by(email=payload["email"]).first()
    if user is None or not verify_password(payload["password"], user.password):
        raise ApiError("Invalid email or password", 401)

    access_token, refresh_token = token_service.issue_tokens(user)
    token_service.store_refresh_token(user.id, refresh_token)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": serialize_user(user),
    }


def refresh_session(user_id, refresh_jti, encoded_refresh_token):
    token_service.validate_stored_refresh_token(refresh_jti, encoded_refresh_token)
    user = user_service.get_user_by_id(int(user_id), not_found_status=401)

    token_service.revoke_refresh_token(refresh_jti)
    access_token, refresh_token = token_service.issue_tokens(user)
    token_service.store_refresh_token(user.id, refresh_token)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": serialize_user(user),
    }


def logout_user(encoded_refresh_token):
    if encoded_refresh_token:
        token_service.revoke_token_from_string(encoded_refresh_token)
