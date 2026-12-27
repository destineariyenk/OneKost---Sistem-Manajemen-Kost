
import os
import sys

from dotenv import load_dotenv
from sqlalchemy.exc import SQLAlchemyError

from backend.core.database import SessionLocal
from backend.core.security import hash_password
from backend.models.user import User


load_dotenv()


def reset_resident_password():
    email = os.getenv("RESIDENT_EMAIL", "").strip().lower()
    password = os.getenv("RESIDENT_INITIAL_PASSWORD", "")

    if not email or len(password) < 12:
        print("ERROR: Email atau password tidak valid.")
        sys.exit(1)

    db = SessionLocal()

    try:
        user = (
            db.query(User)
            .filter(
                User.email == email,
                User.role == "penghuni"
            )
            .first()
        )

        if user is None:
            print("ERROR: Akun penghuni tidak ditemukan.")
            sys.exit(1)

        if user.penghuni is None:
            print("ERROR: Data profil penghuni belum tersedia.")
            sys.exit(1)

        user.password_hash = hash_password(password)

        db.commit()

        print("================================")
        print("PASSWORD PENGHUNI BERHASIL DIRESET")
        print("================================")
        print("ID    :", user.id)
        print("Email :", user.email)
        print("Role  :", user.role)
        print("Password disimpan menggunakan Argon2.")
        print("================================")

    except SQLAlchemyError as error:
        db.rollback()
        print("Gagal mereset password:", error)
        sys.exit(1)

    finally:
        db.close()


if __name__ == "__main__":
    reset_resident_password()
