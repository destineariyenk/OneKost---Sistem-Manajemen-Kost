from sqlalchemy.exc import IntegrityError

from backend.core.database import SessionLocal
from backend.models import User, Penghuni


def test_foreign_key_constraint():
    db = SessionLocal()

    try:
        # Menggunakan user_id yang tidak tersedia
        penghuni = Penghuni(
            user_id=999999,
            nama="Pengujian FK",
            no_hp="081234567890"
        )

        db.add(penghuni)

        try:
            db.flush()
            print("ERROR: Foreign Key tidak menolak data!")
        except IntegrityError:
            db.rollback()
            print("FOREIGN KEY TEST BERHASIL!")
            print("Data ditolak karena user_id tidak tersedia.")

    finally:
        db.rollback()
        db.close()


if __name__ == "__main__":
    test_foreign_key_constraint()
