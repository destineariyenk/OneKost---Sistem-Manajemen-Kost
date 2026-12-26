from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


class Penghuni(Base):
    __tablename__ = "penghuni"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    nama: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    no_hp: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    user = relationship(
        "User",
        back_populates="penghuni"
    )

    sewa = relationship(
        "Sewa",
        back_populates="penghuni"
    )

    pengaduan = relationship(
        "Pengaduan",
        back_populates="penghuni"
    )