
import os
import sys

from sqlalchemy.exc import SQLAlchemyError

from backend.core.database import SessionLocal
from backend.core.security import hash_password
from backend.models.user import User


def reset_admin_password():
    email = os.getenv("ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("ADMIN_INITIAL_PASSWORD", "")

    if not email or len(password) < 12:
        print("ERROR: Email atau password tidak valid.")
        sys.exit(1)

    db = SessionLocal()

    try:
        admin = (
            db.query(User)
            .filter(
                User.email == email,
                User.role == "admin"
            )
            .first()
        )

        if admin is None:
            print("ERROR: Akun Admin tidak ditemukan.")
            sys.exit(1)

        admin.password_hash = hash_password(password)

        db.commit()

        print("Password Admin berhasil diperbarui.")
        print("Email:", admin.email)
        print("Password tersimpan menggunakan Argon2.")

    except SQLAlchemyError as error:
        db.rollback()
        print("Gagal memperbarui password:", error)
        sys.exit(1)

    finally:
        db.close()


if __name__ == "__main__":
    reset_admin_password()
