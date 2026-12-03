from app.extensions import db
from app.models.user import User


class UserRepository:
    """Data-access layer for User records."""

    def get_by_email(self, email):
        return User.query.filter_by(email=email).first()

    def get_by_id(self, user_id):
        return db.session.get(User, user_id)

    def create(self, user):
        db.session.add(user)
        db.session.commit()
        return user
