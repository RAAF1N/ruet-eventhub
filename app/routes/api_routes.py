from flask import Blueprint, jsonify, request, session

from app.repositories.event_repository import EventRepository
from app.repositories.registration_repository import RegistrationRepository
from app.repositories.user_repository import UserRepository
from app.services.event_service import EventService
from app.services.registration_service import RegistrationService
from app.services.report_service import ReportService

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _current_api_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return UserRepository().get_by_id(user_id)


def _serialize_event(event, reg_service):
    return {
        "id": event.id,
        "title": event.title,
        "event_date": event.event_date,
        "venue": event.venue,
        "capacity": event.capacity,
        "remaining": reg_service.remaining_seats(event),
        "status": event.status,
    }


@api_bp.get("/events")
def api_list_events():
    """List all campus events with remaining seat counts.
    ---
    tags:
      - Events
    responses:
      200:
        description: List of campus events
        schema:
          type: array
          items:
            $ref: '#/definitions/EventItem'
    """
    event_repo = EventRepository()
    reg_service = RegistrationService(RegistrationRepository(), event_repo)
    events = EventService(event_repo).list_events()
    return jsonify([_serialize_event(e, reg_service) for e in events]), 200


@api_bp.post("/events")
def api_create_event():
    """Create a new campus event (organizer session required).
    ---
    tags:
      - Events
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [title, event_date, venue, capacity]
          properties:
            title:
              type: string
            event_date:
              type: string
            venue:
              type: string
            capacity:
              type: integer
    responses:
      201:
        description: Created event
        schema:
          $ref: '#/definitions/EventItem'
      400:
        description: Validation error
        schema:
          $ref: '#/definitions/ErrorResponse'
      403:
        description: Organizer permission required
        schema:
          $ref: '#/definitions/ErrorResponse'
    """
    data = request.get_json(silent=True) or {}
    event_repo = EventRepository()
    reg_service = RegistrationService(RegistrationRepository(), event_repo)
    try:
        event = EventService(event_repo).create_event(
            user=_current_api_user(),
            title=data.get("title", ""),
            event_date=data.get("event_date", ""),
            venue=data.get("venue", ""),
            capacity=data.get("capacity", 0),
        )
        return jsonify(_serialize_event(event, reg_service)), 201
    except PermissionError as exc:
        return jsonify({"error": str(exc)}), 403
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.get("/reports/summary")
def api_report_summary():
    """Get organizer event attendance summary.
    ---
    tags:
      - Reports
    responses:
      200:
        description: Attendance summary per event
        schema:
          type: array
          items:
            $ref: '#/definitions/ReportSummaryItem'
      403:
        description: Organizer permission required
        schema:
          $ref: '#/definitions/ErrorResponse'
    """
    try:
        summary = ReportService(EventRepository(), RegistrationRepository()).build_summary(
            _current_api_user()
        )
        return jsonify(summary), 200
    except PermissionError as exc:
        return jsonify({"error": str(exc)}), 403
