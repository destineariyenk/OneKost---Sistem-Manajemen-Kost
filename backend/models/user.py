from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    role: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    penghuni = relationship(
        "Penghuni",
        back_populates="user",
        uselist=False
    )

    pembayaran_diverifikasi = relationship(
        "Pembayaran",
        back_populates="verifikator",
        foreign_keys="Pembayaran.diverifikasi_oleh"
    )