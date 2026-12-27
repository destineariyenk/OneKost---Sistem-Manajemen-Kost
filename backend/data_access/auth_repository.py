from sqlalchemy.orm import Session

from backend.models.user import User


class AuthRepository:
    """Mengakses data akun pengguna."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str):
        return (
            self.db.query(User)
            .filter(User.email == email.lower().strip())
            .first()
        )

    def get_by_id(self, user_id: int):
        return (
            self.db.query(User)
            .filter(User.id == user_id)
            .first()
        )

    def create(
        self,
        email: str,
        password_hash: str,
        role: str
    ):
        user = User(
            email=email.lower().strip(),
            password_hash=password_hash,
            role=role
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user
