from app.models.blog import Blog
from app.models.comment import Comment
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.models.user_auth import UserAuth


def load_models():
    return [User, Blog, Comment, UserAuth, RefreshToken]


__all__ = ["Blog", "Comment", "RefreshToken", "User", "UserAuth", "load_models"]
