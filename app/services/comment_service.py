from sqlalchemy.orm import joinedload

from app.errors.handlers import ApiError
from app.extensions import db
from app.models import Comment
from app.services import blog_service


def create_comment(user, blog_id, payload):
    blog_service.get_blog_by_id(blog_id)

    comment = Comment(
        content=payload["content"],
        user_id=user.id,
        blog_id=blog_id,
    )
    db.session.add(comment)
    db.session.commit()
    return comment


def get_comment_by_id(comment_id):
    comment = (
        Comment.query.options(joinedload(Comment.blog), joinedload(Comment.user))
        .filter_by(id=comment_id)
        .first()
    )
    if comment is None:
        raise ApiError("Comment not found", 404)
    return comment


def delete_comment(user, comment_id):
    comment = get_comment_by_id(comment_id)
    is_admin = user.role == "admin"
    is_comment_owner = comment.user_id == user.id
    is_blog_owner = comment.blog.user_id == user.id

    if not any([is_admin, is_comment_owner, is_blog_owner]):
        raise ApiError("You do not have permission to delete this comment", 403)

    db.session.delete(comment)
    db.session.commit()
