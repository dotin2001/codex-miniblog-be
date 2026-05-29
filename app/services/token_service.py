from flask import current_app
from flask_jwt_extended import create_access_token, create_refresh_token, decode_token
from flask_jwt_extended.utils import set_refresh_cookies, unset_refresh_cookies

from app.errors.handlers import ApiError
from app.extensions import db
from app.models import RefreshToken


def issue_tokens(user):
    additional_claims = {"role": user.role}
    access_token = create_access_token(identity=str(user.id), additional_claims=additional_claims)
    refresh_token = create_refresh_token(identity=str(user.id), additional_claims=additional_claims)
    return access_token, refresh_token


def store_refresh_token(user_id, refresh_token):
    decoded_refresh_token = decode_token(refresh_token)
    token_record = RefreshToken(
        user_id=user_id,
        jti=decoded_refresh_token["jti"],
        refresh_token=refresh_token,
    )
    db.session.add(token_record)
    db.session.commit()
    return token_record


def validate_stored_refresh_token(refresh_jti, encoded_refresh_token):
    token_record = RefreshToken.query.filter_by(jti=refresh_jti).first()
    if token_record is None or token_record.is_revoke:
        raise ApiError("Refresh token is invalid or revoked", 401)
    if token_record.refresh_token != encoded_refresh_token:
        raise ApiError("Refresh token does not match the stored session", 401)
    return token_record


def revoke_refresh_token(refresh_jti):
    token_record = RefreshToken.query.filter_by(jti=refresh_jti).first()
    if token_record and not token_record.is_revoke:
        token_record.is_revoke = True
        db.session.commit()


def revoke_token_from_string(encoded_refresh_token):
    try:
        decoded_refresh_token = decode_token(encoded_refresh_token, allow_expired=True)
    except Exception:
        return

    revoke_refresh_token(decoded_refresh_token["jti"])


def set_refresh_cookie(response, refresh_token):
    set_refresh_cookies(response, refresh_token)
    return response


def clear_refresh_cookie(response):
    unset_refresh_cookies(response)
    return response


def get_refresh_cookie_name():
    return current_app.config["JWT_REFRESH_COOKIE_NAME"]
