
from .auth_routes import auth_bp
from .asset_routes import asset_bp
from .sharing_routes import sharing_bp
from .access_routes import access_bp
from .blockchain_routes import blockchain_bp
from .admin_routes import admin_bp
from .dashboard_routes import dashboard_bp


def register_routes(app):

    app.register_blueprint(auth_bp)
    app.register_blueprint(asset_bp)
    app.register_blueprint(sharing_bp)
    app.register_blueprint(access_bp)
    app.register_blueprint(blockchain_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(dashboard_bp)

    return app
