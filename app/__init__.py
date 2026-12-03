import os
from flasgger import Swagger
from flask import Flask, jsonify

from app.extensions import db

SWAGGER_TEMPLATE = {
    "swagger": "2.0",
    "info": {
        "title": "RUET EventHub API",
        "description": "REST API for campus events and organizer reports.",
        "version": "1.0.0",
    },
    "definitions": {
        "EventItem": {
            "type": "object",
            "required": ["id", "title", "event_date", "venue", "capacity", "remaining", "status"],
            "properties": {
                "id": {"type": "integer"},
                "title": {"type": "string"},
                "event_date": {"type": "string"},
                "venue": {"type": "string"},
                "capacity": {"type": "integer"},
                "remaining": {"type": "integer"},
                "status": {"type": "string"},
            },
        },
        "ReportSummaryItem": {
            "type": "object",
            "required": ["event_id", "title", "status", "registered", "capacity", "remaining"],
            "properties": {
                "event_id": {"type": "integer"},
                "title": {"type": "string"},
                "status": {"type": "string"},
                "registered": {"type": "integer"},
                "capacity": {"type": "integer"},
                "remaining": {"type": "integer"},
            },
        },
        "ErrorResponse": {
            "type": "object",
            "required": ["error"],
            "properties": {"error": {"type": "string"}},
        },
    },
}


def create_app(test_config=None):
    """Application factory for RUET EventHub."""
    flask_app = Flask(__name__)

    default_db_path = os.path.join(flask_app.instance_path, "eventhub.db")
    flask_app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key"),
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{default_db_path}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SWAGGER={"title": "RUET EventHub API", "uiversion": 3},
    )

    if test_config is not None:
        flask_app.config.update(test_config)

    os.makedirs(flask_app.instance_path, exist_ok=True)
    db.init_app(flask_app)

    # Import models so SQLAlchemy registers tables before create_all()
    import app.models  # noqa: F401
    from app.routes.api_routes import api_bp
    from app.routes.web_routes import web_bp

    flask_app.register_blueprint(web_bp)
    flask_app.register_blueprint(api_bp)
    Swagger(flask_app, template=SWAGGER_TEMPLATE)

    @flask_app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    with flask_app.app_context():
        db.create_all()

    return flask_app
