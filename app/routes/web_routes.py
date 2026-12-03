from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService

web_bp = Blueprint("web", __name__)


def _auth_service():
    return AuthService(UserRepository())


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
