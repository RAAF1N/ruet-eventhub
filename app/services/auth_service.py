from app.models.user import User


class AuthService:
    """Business logic for user registration and login."""

    def __init__(self, user_repo):
        self.user_repo = user_repo

    def register(self, name, email, password, role="student"):
        if role not in ("student", "organizer"):
            raise ValueError("Role must be student or organizer")
        if self.user_repo.get_by_email(email) is not None:
            raise ValueError("Email already registered")

        user = User(name=name, email=email, role=role)
        user.set_password(password)
        return self.user_repo.create(user)

    def authenticate(self, email, password):
        user = self.user_repo.get_by_email(email)
        if user is None or not user.check_password(password):
            return None
        return user
