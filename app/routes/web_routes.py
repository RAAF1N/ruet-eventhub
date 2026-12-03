from flask import Blueprint, Response, flash, redirect, render_template, request, session, url_for

from app.repositories.event_repository import EventRepository
from app.repositories.notification_repository import NotificationRepository
from app.repositories.registration_repository import RegistrationRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.event_service import EventService
from app.services.notification_service import NotificationService
from app.services.patterns.email_adapter import EmailGatewayAdapter, ExternalMailerClient
from app.services.registration_service import RegistrationService
from app.services.report_service import ReportService

web_bp = Blueprint("web", __name__)


def _auth_service():
    return AuthService(UserRepository())


def _event_service():
    return EventService(EventRepository())


def _registration_service():
    return RegistrationService(RegistrationRepository(), EventRepository())


def _notification_service():
    email_adapter = EmailGatewayAdapter(ExternalMailerClient())
    return NotificationService(NotificationRepository(), email_adapter)


def _report_service():
    return ReportService(EventRepository(), RegistrationRepository())


def _current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return UserRepository().get_by_id(user_id)


@web_bp.get("/")
def index():
    return render_template("home.html", current_user=_current_user())


@web_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        role = request.form.get("role", "student")
        try:
            _auth_service().register(name, email, password, role)
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("web.login"))
        except ValueError as exc:
            flash(str(exc), "error")
    return render_template("register.html", current_user=_current_user())


@web_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        user = _auth_service().authenticate(email, password)
        if user is None:
            flash("Invalid email or password", "error")
            return render_template("login.html", current_user=None)
        session["user_id"] = user.id
        session["user_role"] = user.role
        flash(f"Welcome, {user.name}!", "success")
        return redirect(url_for("web.index"))
    return render_template("login.html", current_user=_current_user())


@web_bp.post("/logout")
def logout():
    session.clear()
    flash("Logged out", "success")
    return redirect(url_for("web.login"))


@web_bp.route("/events", methods=["GET", "POST"])
def events():
    user = _current_user()
    if request.method == "POST":
        try:
            _event_service().create_event(
                user=user,
                title=request.form.get("title", ""),
                event_date=request.form.get("event_date", ""),
                venue=request.form.get("venue", ""),
                capacity=request.form.get("capacity", 0),
            )
            flash("Event created", "success")
        except (PermissionError, ValueError) as exc:
            flash(str(exc), "error")
        return redirect(url_for("web.events"))

    all_events = _event_service().list_events()
    reg_repo = RegistrationRepository()
    booked_counts = {e.id: reg_repo.count_confirmed_for_event(e.id) for e in all_events}
    user_event_ids = reg_repo.list_confirmed_event_ids_for_user(user.id) if user else set()
    return render_template(
        "events.html",
        current_user=user,
        events=all_events,
        booked_counts=booked_counts,
        user_event_ids=user_event_ids,
    )


@web_bp.post("/events/<int:event_id>/cancel")
def cancel_event(event_id):
    user = _current_user()
    try:
        existing = _event_service().get_event(event_id)
        if existing is not None and existing.status == "cancelled":
            flash("Event is already cancelled", "error")
            return redirect(url_for("web.events"))
        event = _event_service().cancel_event(user, event_id)
        _notification_service().notify_event_cancelled(
            event, RegistrationRepository(), UserRepository()
        )
        flash("Event cancelled", "success")
    except (PermissionError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("web.events"))


@web_bp.post("/events/<int:event_id>/register")
def register_for_event(event_id):
    user = _current_user()
    try:
        _registration_service().register_student(user, event_id)
        event = _event_service().get_event(event_id)
        _notification_service().notify_user(user, f"Registered for: {event.title}")
        flash("Registration confirmed", "success")
    except (PermissionError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("web.events"))


@web_bp.post("/events/<int:event_id>/unregister")
def unregister_from_event(event_id):
    user = _current_user()
    try:
        _registration_service().cancel_registration(user, event_id)
        flash("Registration cancelled", "success")
    except (PermissionError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("web.events"))


@web_bp.get("/notifications")
def notifications():
    user = _current_user()
    if user is None:
        flash("Please log in to view notifications", "error")
        return redirect(url_for("web.login"))
    items = _notification_service().list_for_user(user.id)
    return render_template("notifications.html", current_user=user, notifications=items)


@web_bp.get("/reports")
def reports():
    user = _current_user()
    try:
        summary = _report_service().build_summary(user)
        return render_template("reports.html", current_user=user, summary=summary)
    except PermissionError as exc:
        flash(str(exc), "error")
        return redirect(url_for("web.events"))


@web_bp.get("/reports/export")
def export_reports():
    user = _current_user()
    fmt = request.args.get("format", "csv")
    try:
        payload, mime_type = _report_service().export_report(user, fmt)
        ext = "json" if fmt == "json" else "csv"
        return Response(
            payload,
            mimetype=mime_type,
            headers={"Content-Disposition": f"attachment; filename=event_report.{ext}"},
        )
    except (PermissionError, ValueError) as exc:
        flash(str(exc), "error")
        return redirect(url_for("web.events"))
