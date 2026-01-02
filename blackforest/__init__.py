from flask import Flask, request
from .config import Config
from .extensions import db, login_manager
from .models import User

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        user = User.query.get(int(user_id))
        if user:
            # Check for JWT to override role (VULNERABILITY)
            token = request.cookies.get('auth_token')
            if token:
                try:
                    import jwt
                    # VULNERABLE: Weak secret 'secret' allows token forgery
                    payload = jwt.decode(token, "secret", algorithms=['HS256'])
                    if 'role' in payload:
                        user.role = payload['role']
                except Exception:
                    pass
        return user

    from .blueprints.main.views import main_bp
    from .blueprints.auth.views import auth_bp
    from .blueprints.cart.views import cart_bp
    from .blueprints.orders.views import orders_bp
    from .blueprints.admin.views import admin_bp
    from .blueprints.api.views import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    return app
