from app.utils.validators import ensure_json_payload, optional_trimmed_string


def serialize_user(user):
    return {
        "id": user.id,
        "email": user.email,
        "user_name": user.user_name,
        "avt_img": user.avt_img,
        "role": user.role,
        "description": user.description,
    }


def validate_profile_update_payload(payload):
    payload = ensure_json_payload(payload)

    return {
        "user_name": optional_trimmed_string("user_name", payload.get("user_name"), 150),
        "avt_img": optional_trimmed_string("avt_img", payload.get("avt_img"), 255),
        "description": optional_trimmed_string("description", payload.get("description"), 250),
    }
