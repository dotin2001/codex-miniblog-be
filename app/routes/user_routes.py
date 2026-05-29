from flask import Blueprint, request

from app.schemas.user_schema import validate_profile_update_payload
from app.services import user_service
from app.utils.decorators import access_token_required
from app.utils.responses import success_response


user_bp = Blueprint("users", __name__, url_prefix="/api/users")


@user_bp.get("/me")
@access_token_required
def get_profile():
    return success_response(
        "Profile fetched successfully",
        {"user": user_service.serialize_current_user()},
    )


@user_bp.put("/me")
@access_token_required
def update_profile():
    payload = validate_profile_update_payload(request.get_json(silent=True))
    user = user_service.update_profile(user_service.get_authenticated_user(), payload)
    return success_response("Profile updated successfully", {"user": user_service.serialize_current_user()})
