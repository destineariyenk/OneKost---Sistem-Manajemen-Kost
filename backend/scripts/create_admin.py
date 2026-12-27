
import os
import sys

from sqlalchemy.exc import SQLAlchemyError

from backend.core.database import SessionLocal
from backend.core.security import hash_password
from backend.models.user import User

def create_admin():
    email = os.getenv("ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("ADMIN_INITIAL_PASSWORD", "")

    # Validasi konfigurasi
    if not email or not password:
        print("ERROR: ADMIN_EMAIL atau ADMIN_INITIAL_PASSWORD belum diatur.")
        sys.exit(1)

    if len(password) < 12:
        print("ERROR: Password Admin minimal 12 karakter.")
        sys.exit(1)

    db = SessionLocal()

    try:
        # Periksa apakah email sudah digunakan
        existing_user = (
            db.query(User)
            .filter(User.email == email)
            .first()
        )

        if existing_user:
            if existing_user.role == "admin":
                print("Akun Admin dengan email tersebut sudah tersedia.")
                print("Tidak ada perubahan pada akun maupun password.")
                return

            print("ERROR: Email sudah digunakan oleh akun non-admin.")
            print("Gunakan email lain untuk Admin.")
            sys.exit(1)

        # Membuat akun Admin
        admin = User(
            email=email,
            password_hash=hash_password(password),
            role="admin"
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        print("================================")
        print("ADMIN BERHASIL DIBUAT")
        print("================================")
        print("ID    :", admin.id)
        print("Email :", admin.email)
        print("Role  :", admin.role)
        print("Password disimpan dalam bentuk hash.")
        print("================================")

    except SQLAlchemyError as error:
        db.rollback()
        print("Gagal membuat Admin:", error)
        sys.exit(1)

    finally:
        db.close()

if __name__ == "__main__":
    create_admin()