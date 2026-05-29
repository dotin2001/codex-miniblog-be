from flask import Flask

from app.config import config_by_name
from app.errors.handlers import register_error_handlers
from app.extensions import db, jwt, migrate
from app.models import load_models
from app.routes import register_blueprints


def create_app(config_name=None):
    app = Flask(__name__)
    config_class = config_by_name[config_name or "default"]
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    load_models()
    register_blueprints(app)
    register_error_handlers(app)

    @app.get("/health")
    def health_check():
        return {"success": True, "message": "Mini blog backend is healthy", "data": {}}, 200

    return app
