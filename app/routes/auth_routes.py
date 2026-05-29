from flask import Blueprint, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required

from app.schemas.auth_schema import validate_login_payload, validate_register_payload
from app.services import auth_service, token_service
from app.utils.responses import success_response


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    payload = validate_register_payload(request.get_json(silent=True))
    user = auth_service.register_user(payload)
    return success_response(
        "User registered successfully",
        {"user": {"id": user.id, "email": user.email, "user_name": user.user_name, "avt_img": user.avt_img, "role": user.role, "description": user.description}},
        201,
    )


@auth_bp.post("/login")
def login():
    payload = validate_login_payload(request.get_json(silent=True))
    auth_data = auth_service.login_user(payload)
    response, status_code = success_response(
        "Login successful",
        {"access_token": auth_data["access_token"], "user": auth_data["user"]},
    )
    token_service.set_refresh_cookie(response, auth_data["refresh_token"])
    return response, status_code


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    refresh_cookie = request.cookies.get(token_service.get_refresh_cookie_name())
    auth_data = auth_service.refresh_session(
        get_jwt_identity(),
        get_jwt()["jti"],
        refresh_cookie,
    )
    response, status_code = success_response(
        "Access token refreshed successfully",
        {"access_token": auth_data["access_token"], "user": auth_data["user"]},
    )
    token_service.set_refresh_cookie(response, auth_data["refresh_token"])
    return response, status_code


@auth_bp.post("/logout")
def logout():
    refresh_cookie = request.cookies.get(token_service.get_refresh_cookie_name())
    auth_service.logout_user(refresh_cookie)
    response, status_code = success_response("Logout successful")
    token_service.clear_refresh_cookie(response)
    return response, status_code
