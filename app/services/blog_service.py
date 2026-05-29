from sqlalchemy.orm import joinedload

from app.errors.handlers import ApiError
from app.extensions import db
from app.models import Blog, Comment


def create_blog(user, payload):
    blog = Blog(
        title=payload["title"],
        content=payload["content"],
        author=user.user_name,
        user_id=user.id,
    )
    db.session.add(blog)
    db.session.commit()
    return blog


def get_all_blogs():
    return Blog.query.order_by(Blog.date.desc()).all()


def get_blog_by_id(blog_id, include_comments=False):
    query = Blog.query
    if include_comments:
        query = query.options(joinedload(Blog.comments).joinedload(Comment.user))

    blog = query.filter_by(id=blog_id).first()
    if blog is None:
        raise ApiError("Blog not found", 404)
    return blog


def get_blog_owner_id(blog_id):
    blog = get_blog_by_id(blog_id)
    return blog.user_id


def update_blog(blog_id, payload):
    blog = get_blog_by_id(blog_id)
    blog.title = payload["title"]
    blog.content = payload["content"]
    db.session.commit()
    return blog


def delete_blog(blog_id):
    blog = get_blog_by_id(blog_id)
    db.session.delete(blog)
    db.session.commit()
