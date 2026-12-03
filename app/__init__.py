import os
from flask import Flask, jsonify

from app.extensions import db


def create_app(test_config=None):
    """Application factory for RUET EventHub."""
    flask_app = Flask(__name__)

    default_db_path = os.path.join(flask_app.instance_path, "eventhub.db")
    flask_app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key"),
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{default_db_path}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config is not None:
        flask_app.config.update(test_config)

    os.makedirs(flask_app.instance_path, exist_ok=True)
    db.init_app(flask_app)

    # Import models so SQLAlchemy registers tables before create_all()
    import app.models  # noqa: F401
    from app.routes.web_routes import web_bp

    flask_app.register_blueprint(web_bp)

    @flask_app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    with flask_app.app_context():
        db.create_all()

    return flask_app
