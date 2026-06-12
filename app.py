"""
BloodBridge — Application Factory  v2.1
"""
import os
from flask import Flask
from utils.extensions import db
from utils.filters import register_filters


def create_app(config_overrides: dict = None):
    # Load .env if present (dev convenience)
    _load_dotenv()

    app = Flask(__name__)

    # ── Config ─────────────────────────────────────────────────────────────
    app.secret_key                         = os.environ.get('SECRET_KEY', 'bb-dev-secret-change-in-prod')
    app.config['SQLALCHEMY_DATABASE_URI']  = os.environ.get('DATABASE_URL', 'sqlite:///bloodbridge.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['PERMANENT_SESSION_LIFETIME']     = 86400  # 24 h

    if config_overrides:
        app.config.update(config_overrides)

    # ── Extensions ─────────────────────────────────────────────────────────
    db.init_app(app)
    register_filters(app)

    # ── Blueprints ──────────────────────────────────────────────────────────
    from routes.auth         import auth_bp
    from routes.dashboard    import dashboard_bp
    from routes.requests     import requests_bp
    from routes.appointments import appointments_bp
    from routes.doctor       import doctor_bp
    from routes.api          import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(requests_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(api_bp)

    # ── DB init + seed ──────────────────────────────────────────────────────
    with app.app_context():
        db.create_all()
        from utils.seeder import seed_if_empty
        seed_if_empty()

    # ── Error handlers ──────────────────────────────────────────────────────
    @app.errorhandler(403)
    def forbidden(e):
        from flask import render_template
        return render_template('403.html'), 403

    @app.errorhandler(404)
    def not_found(e):
        from flask import redirect, url_for
        return redirect(url_for('auth.index'))

    return app


def _load_dotenv():
    """Load a .env file if present — zero-dependency implementation."""
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if not os.path.exists(env_path):
        return
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, _, val = line.partition('=')
            os.environ.setdefault(key.strip(), val.strip().strip('"\''))


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
