from app.schemas.comment_schema import serialize_comment
from app.utils.validators import ensure_json_payload, validate_length


def serialize_blog(blog, include_comments=False):
    data = {
        "id": blog.id,
        "title": blog.title,
        "author": blog.author,
        "content": blog.content,
        "date": blog.date.isoformat() if blog.date else None,
        "user_id": blog.user_id,
    }

    if include_comments:
        data["comments"] = [serialize_comment(comment) for comment in blog.comments]

    return data


def validate_blog_create_payload(payload):
    payload = ensure_json_payload(payload)

    title = (payload.get("title") or "").strip()
    content = (payload.get("content") or "").strip()

    validate_length("title", title, 150)
    validate_length("content", content, 1000)

    return {"title": title, "content": content}


def validate_blog_update_payload(payload):
    return validate_blog_create_payload(payload)
