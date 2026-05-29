from app.routes.auth_routes import auth_bp
from app.routes.blog_routes import blog_bp
from app.routes.comment_routes import comment_bp
from app.routes.user_routes import user_bp


def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(blog_bp)
    app.register_blueprint(comment_bp)
