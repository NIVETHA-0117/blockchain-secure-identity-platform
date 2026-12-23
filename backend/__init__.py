
from pathlib import Path

from flask import Flask, jsonify

from .config import Config
from .extensions import db, login_manager, csrf


# Main project directory
BASE_DIR = Path(__file__).resolve().parent.parent


def create_app():

    # Create Flask application with correct directories
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static")
    )

    # Load application configuration
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Login configuration
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to continue."
    login_manager.login_message_category = "warning"

    # Initialize database
    from .database import initialize_database
    initialize_database(app)

    # Register application routes
    from .routes import register_routes
    register_routes(app)

    # Error handlers

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            "success": False,
            "message": "Invalid request."
        }), 400

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            "success": False,
            "message": "Access denied."
        }), 403

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "success": False,
            "message": "Page not found."
        }), 404

    @app.errorhandler(413)
    def file_too_large(error):
        return jsonify({
            "success": False,
            "message": "Uploaded file is too large."
        }), 413

    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({
            "success": False,
            "message": "Internal server error."
        }), 500

    return app
