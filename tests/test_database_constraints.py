
import pytest
from sqlalchemy.exc import IntegrityError

from backend.core.database import SessionLocal
from backend.models import Penghuni


def test_foreign_key_constraint():
    db = SessionLocal()

    try:
        penghuni = Penghuni(
            user_id=999999,
            nama="Pengujian FK",
            no_hp="081234567890"
        )

        db.add(penghuni)

        # Database wajib menolak Foreign Key yang tidak valid
        with pytest.raises(IntegrityError):
            db.flush()

        db.rollback()

        print("FOREIGN KEY TEST BERHASIL!")
        print("Data ditolak karena user_id tidak tersedia.")

    finally:
        db.rollback()
        db.close()
