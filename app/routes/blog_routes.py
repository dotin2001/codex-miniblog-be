from flask import Blueprint, request

from app.schemas.blog_schema import (
    serialize_blog,
    validate_blog_create_payload,
    validate_blog_update_payload,
)
from app.services import blog_service, user_service
from app.utils.decorators import access_token_required, owner_or_admin_required
from app.utils.responses import success_response


blog_bp = Blueprint("blogs", __name__, url_prefix="/api/blogs")


@blog_bp.post("")
@access_token_required
def create_blog():
    payload = validate_blog_create_payload(request.get_json(silent=True))
    blog = blog_service.create_blog(user_service.get_authenticated_user(), payload)
    return success_response("Blog created successfully", {"blog": serialize_blog(blog)}, 201)


@blog_bp.get("")
def get_blogs():
    blogs = [serialize_blog(blog) for blog in blog_service.get_all_blogs()]
    return success_response("Blogs fetched successfully", {"blogs": blogs})


@blog_bp.get("/<int:blog_id>")
def get_blog_detail(blog_id):
    blog = blog_service.get_blog_by_id(blog_id, include_comments=True)
    return success_response(
        "Blog fetched successfully",
        {"blog": serialize_blog(blog, include_comments=True)},
    )


@blog_bp.put("/<int:blog_id>")
@owner_or_admin_required(blog_service.get_blog_owner_id)
def update_blog(blog_id):
    payload = validate_blog_update_payload(request.get_json(silent=True))
    blog = blog_service.update_blog(blog_id, payload)
    return success_response("Blog updated successfully", {"blog": serialize_blog(blog)})


@blog_bp.delete("/<int:blog_id>")
@owner_or_admin_required(blog_service.get_blog_owner_id)
def delete_blog(blog_id):
    blog_service.delete_blog(blog_id)
    return success_response("Blog deleted successfully")
