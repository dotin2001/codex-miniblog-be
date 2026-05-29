from flask import Blueprint, request

from app.schemas.comment_schema import serialize_comment, validate_comment_create_payload
from app.services import comment_service, user_service
from app.utils.decorators import access_token_required
from app.utils.responses import success_response


comment_bp = Blueprint("comments", __name__, url_prefix="/api")


@comment_bp.post("/blogs/<int:blog_id>/comments")
@access_token_required
def create_comment(blog_id):
    payload = validate_comment_create_payload(request.get_json(silent=True))
    comment = comment_service.create_comment(user_service.get_authenticated_user(), blog_id, payload)
    return success_response("Comment created successfully", {"comment": serialize_comment(comment)}, 201)


@comment_bp.delete("/comments/<int:comment_id>")
@access_token_required
def delete_comment(comment_id):
    comment_service.delete_comment(user_service.get_authenticated_user(), comment_id)
    return success_response("Comment deleted successfully")
