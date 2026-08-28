from flask import Flask, jsonify
from extensions import db, migrate, bcrypt
from config import DevelopmentConfig


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(config or DevelopmentConfig)

    db.init_app(app)
    from auth import models as _models  # noqa: F401
    migrate.init_app(app, db)
    bcrypt.init_app(app)

    from auth import auth_bp
    app.register_blueprint(auth_bp)

    @app.route("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
