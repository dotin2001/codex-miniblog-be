from flask import jsonify
from flask_jwt_extended.exceptions import JWTExtendedException
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from app.extensions import jwt


class ApiError(Exception):
    def __init__(self, message, status_code=400, errors=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.errors = errors or {}


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(error):
        return (
            jsonify(
                {
                    "success": False,
                    "message": error.message,
                    "errors": error.errors,
                }
            ),
            error.status_code,
        )

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(_error):
        return (
            jsonify(
                {
                    "success": False,
                    "message": "Database integrity error",
                    "errors": {},
                }
            ),
            409,
        )

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        return (
            jsonify(
                {
                    "success": False,
                    "message": error.description,
                    "errors": {},
                }
            ),
            error.code,
        )

    @app.errorhandler(JWTExtendedException)
    def handle_jwt_exception(error):
        return (
            jsonify(
                {
                    "success": False,
                    "message": str(error),
                    "errors": {},
                }
            ),
            401,
        )

    @app.errorhandler(Exception)
    def handle_unexpected_error(_error):
        return (
            jsonify(
                {
                    "success": False,
                    "message": "Internal server error",
                    "errors": {},
                }
            ),
            500,
        )

    @jwt.unauthorized_loader
    def jwt_unauthorized(message):
        return jsonify({"success": False, "message": message, "errors": {}}), 401

    @jwt.invalid_token_loader
    def jwt_invalid_token(message):
        return jsonify({"success": False, "message": message, "errors": {}}), 401

    @jwt.expired_token_loader
    def jwt_expired_token(_header, _payload):
        return jsonify({"success": False, "message": "Token has expired", "errors": {}}), 401

    @jwt.needs_fresh_token_loader
    def jwt_fresh_token(_header, _payload):
        return jsonify({"success": False, "message": "Fresh token required", "errors": {}}), 401
