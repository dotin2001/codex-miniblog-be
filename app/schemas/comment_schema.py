from app.utils.validators import ensure_json_payload, validate_length


def serialize_comment(comment):
    return {
        "id": comment.id,
        "content": comment.content,
        "date": comment.date.isoformat() if comment.date else None,
        "user_id": comment.user_id,
        "blog_id": comment.blog_id,
        "user_name": comment.user.user_name if comment.user else None,
    }


def validate_comment_create_payload(payload):
    payload = ensure_json_payload(payload)
    content = (payload.get("content") or "").strip()
    validate_length("content", content, 1000)
    return {"content": content}
