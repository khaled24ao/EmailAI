import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Tuple

from flask import Flask, Blueprint, render_template, Response, request, jsonify
import os

from backend.routes.generate import generate_bp
from backend.constants import (
    ROUTE_HEALTH,
    ROUTE_ROOT,
    API_V1_PREFIX,
    HTTP_200_OK,
    HTTP_400_BAD_REQUEST,
    HTTP_404_NOT_FOUND,
    HTTP_413_REQUEST_ENTITY_TOO_LARGE,
    HTTP_422_UNPROCESSABLE_ENTITY,
    HTTP_500_INTERNAL_SERVER_ERROR,
    SECURITY_HEADERS,
    CSP_TEMPLATE,
    APP_NAME,
    APP_VERSION,
)
from backend.config import Config
from backend.utils.logger import logger


def _build_csp_header() -> str:
    """Build the Content-Security-Policy header."""
    csp = CSP_TEMPLATE
    if not Config().is_production():
        csp = csp.replace("script-src 'self' 'unsafe-inline' 'unsafe-eval' https:", "script-src 'self' 'unsafe-inline' 'unsafe-eval' https: ws: ws://localhost:*")
    return csp


def _register_security_headers(app_instance: Flask) -> None:
    """Register security headers as after_request hook."""
    @app_instance.after_request
    def add_security_headers(response: Response) -> Response:
        response.headers["Content-Security-Policy"] = _build_csp_header()
        for header, value in SECURITY_HEADERS.items():
            response.headers[header] = value
        if Config().is_production():
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains; preload"
        return response


def _standard_response(
    data: Any = None,
    message: str = "",
    status_code: int = HTTP_200_OK,
    error: str = "",
    request_id: str = None,
) -> Tuple[Response, int]:
    """Create a standardized API response envelope."""
    is_success = 200 <= status_code < 300
    if request_id is None:
        request_id = str(uuid.uuid4())
    response_body: Dict[str, Any] = {
        "success": is_success,
        "status": status_code,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id,
    }
    if message:
        response_body["message"] = message
    if is_success and data is not None:
        response_body["data"] = data
    if error and not is_success:
        response_body["error"] = error
    return jsonify(response_body), status_code


def _register_error_handlers(app_instance: Flask) -> None:
    """Register global error handlers."""
    @app_instance.errorhandler(400)
    def bad_request(error: Any) -> Tuple[Response, int]:
        return _standard_response(
            error="The request could not be processed. Please check your input and try again.",
            status_code=HTTP_400_BAD_REQUEST,
        )

    @app_instance.errorhandler(404)
    def not_found(error: Any) -> Tuple[Response, int]:
        return _standard_response(
            error="The requested resource could not be found.",
            status_code=HTTP_404_NOT_FOUND,
        )

    @app_instance.errorhandler(413)
    def request_entity_too_large(error: Any) -> Tuple[Response, int]:
        return _standard_response(
            error="The request is too large. Please reduce the size and try again.",
            status_code=HTTP_413_REQUEST_ENTITY_TOO_LARGE,
        )

    @app_instance.errorhandler(422)
    def unprocessable_entity(error: Any) -> Tuple[Response, int]:
        detail = str(error.description) if hasattr(error, "description") else str(error)
        return _standard_response(
            error="The request could not be processed. Please verify your input.",
            message=detail,
            status_code=HTTP_422_UNPROCESSABLE_ENTITY,
        )

    @app_instance.errorhandler(500)
    def internal_server_error(error: Any) -> Tuple[Response, int]:
        return _standard_response(
            error="An unexpected error occurred. Please try again later.",
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        )

    @app_instance.errorhandler(Exception)
    def handle_exception(error: Any) -> Tuple[Response, int]:
        logger.error(f"Unhandled exception: {error}", exc_info=True)
        return _standard_response(
            error="An unexpected error occurred. Please try again later.",
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        )


def _register_routes(app_instance: Flask) -> None:
    """Register application routes with the Flask app."""
    app_instance.register_blueprint(generate_bp)

    @app_instance.route(ROUTE_ROOT)
    def index() -> str:
        return render_template("index.html")

    @app_instance.route(ROUTE_HEALTH)
    def health() -> Tuple[Response, int]:
        data = {
            "app": APP_NAME,
            "version": APP_VERSION,
            "status": "healthy",
            "environment": Config().ENVIRONMENT,
            "api_configured": bool(Config().GROQ_API_KEY),
            "api_version": API_V1_PREFIX,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        return _standard_response(
            data=data,
            message="Service is healthy",
            status_code=HTTP_200_OK,
        )


def create_app() -> Flask:
    """Create and configure the Flask application."""
    config = Config()
    config_errors = config.validate()
    if config_errors:
        for err in config_errors:
            logger.warning(f"Configuration issue: {err}")

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config["MAX_CONTENT_LENGTH"] = config.REQUEST_MAX_SIZE

    @app.before_request
    def before_request_hook() -> None:
        if request.content_length and request.content_length > config.REQUEST_MAX_SIZE:
            from werkzeug.exceptions import RequestEntityTooLarge
            raise RequestEntityTooLarge()

    _register_security_headers(app)
    _register_error_handlers(app)
    _register_routes(app)

    logger.info(f"{APP_NAME} v{APP_VERSION} starting on {config.HOST}:{config.PORT} ({config.ENVIRONMENT})")
    return app
