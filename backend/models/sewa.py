from datetime import date

from sqlalchemy import (
    Date,
    Boolean,
    ForeignKey,
    Index,
    text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


class Sewa(Base):
    __tablename__ = "sewa"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    kamar_id: Mapped[int] = mapped_column(
        ForeignKey("kamar.id"),
        nullable=False
    )

    penghuni_id: Mapped[int] = mapped_column(
        ForeignKey("penghuni.id"),
        nullable=False
    )

    tgl_masuk: Mapped[date] = mapped_column(
        Date, nullable=False
    )

    tgl_keluar: Mapped[date | None] = mapped_column(
        Date, nullable=True
    )

    aktif: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    kamar = relationship(
        "Kamar",
        back_populates="sewa"
    )

    penghuni = relationship(
        "Penghuni",
        back_populates="sewa"
    )

    tagihan = relationship(
        "Tagihan",
        back_populates="sewa"
    )

    __table_args__ = (
        Index(
            "uq_sewa_kamar_aktif",
            "kamar_id",
            unique=True,
            postgresql_where=text("aktif IS TRUE")
        ),
    )