import re

from app.errors.handlers import ApiError


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def ensure_json_payload(payload):
    if not isinstance(payload, dict):
        raise ApiError("Request body must be a valid JSON object", 400)
    return payload


def require_fields(payload, required_fields):
    missing = {}
    for field in required_fields:
        value = payload.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            missing[field] = [f"{field} is required"]
    if missing:
        raise ApiError("Validation failed", 422, missing)


def validate_email(email):
    if not EMAIL_PATTERN.match(email or ""):
        raise ApiError("Validation failed", 422, {"email": ["Invalid email address"]})


def validate_password(password):
    errors = []
    if len(password or "") < 8:
        errors.append("Password must be at least 8 characters long")
    if not any(char.isdigit() for char in password or ""):
        errors.append("Password must contain at least one number")
    if not any(char.isalpha() for char in password or ""):
        errors.append("Password must contain at least one letter")
    if errors:
        raise ApiError("Validation failed", 422, {"password": errors})


def validate_length(field_name, value, max_length, min_length=1):
    value = (value or "").strip()
    errors = []
    if len(value) < min_length:
        errors.append(f"{field_name} must be at least {min_length} characters long")
    if len(value) > max_length:
        errors.append(f"{field_name} must be at most {max_length} characters long")
    if errors:
        raise ApiError("Validation failed", 422, {field_name: errors})


def optional_trimmed_string(field_name, value, max_length):
    if value is None:
        return None
    value = str(value).strip()
    if len(value) > max_length:
        raise ApiError(
            "Validation failed",
            422,
            {field_name: [f"{field_name} must be at most {max_length} characters long"]},
        )
    return value
