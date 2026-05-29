from app.utils.validators import (
    ensure_json_payload,
    require_fields,
    validate_email,
    validate_password,
)


def validate_register_payload(payload):
    payload = ensure_json_payload(payload)
    require_fields(payload, ["email", "password", "user_name"])

    payload["email"] = payload["email"].strip().lower()
    payload["user_name"] = payload["user_name"].strip()

    validate_email(payload["email"])
    validate_password(payload["password"])

    return payload


def validate_login_payload(payload):
    payload = ensure_json_payload(payload)
    require_fields(payload, ["email", "password"])

    payload["email"] = payload["email"].strip().lower()
    validate_email(payload["email"])

    return payload
