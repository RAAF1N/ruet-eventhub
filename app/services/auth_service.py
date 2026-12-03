from app.models.user import User

VALID_ROLES = ("student", "organizer")


class AuthService:
    """Business logic for user registration and login."""

    def __init__(self, user_repo):
        self.user_repo = user_repo

    @staticmethod
    def _normalize_email(email):
        return (email or "").strip().lower()

    def register(self, name, email, password, role="student"):
        clean_name = (name or "").strip()
        clean_email = self._normalize_email(email)
        if not clean_name or not clean_email or not password:
            raise ValueError("Name, email, and password are required")
        if role not in VALID_ROLES:
            raise ValueError("Role must be student or organizer")
        if self.user_repo.get_by_email(clean_email) is not None:
            raise ValueError("Email already registered")

        user = User(name=clean_name, email=clean_email, role=role)
        user.set_password(password)
        return self.user_repo.create(user)

    def authenticate(self, email, password):
        clean_email = self._normalize_email(email)
        user = self.user_repo.get_by_email(clean_email)
        if user is None or not user.check_password(password):
            return None
        return user
