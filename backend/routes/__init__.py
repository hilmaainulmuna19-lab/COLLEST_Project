from .admin_routes import bp as admin_bp
from .applications_routes import bp as applications_bp
from .auth_routes import bp as auth_bp
from .events_routes import bp as events_bp
from .lookups_routes import bp as lookups_bp
from .orders_routes import bp as orders_bp
from .rundowns_routes import bp as rundowns_bp
from .vendors_routes import bp as vendors_bp


def register_blueprints(app):
    for bp in (auth_bp, events_bp, applications_bp, vendors_bp, lookups_bp, orders_bp, rundowns_bp, admin_bp):
        app.register_blueprint(bp)
