
from datetime import datetime

from sqlalchemy import (
    String,
    ForeignKey,
    Numeric,
    DateTime,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


class Pembayaran(Base):

    __tablename__ = "pembayaran"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    kode: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    tagihan_id: Mapped[int] = mapped_column(
        ForeignKey("tagihan.id"),
        nullable=False
    )

    diverifikasi_oleh: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )

    diverifikasi_pada: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    metode: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    jumlah: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="menunggu"
    )

    bukti_path: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    dibayar_pada: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    alasan_penolakan: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    tagihan = relationship(
        "Tagihan",
        back_populates="pembayaran"
    )

    verifikator = relationship(
        "User",
        back_populates="pembayaran_diverifikasi",
        foreign_keys=[diverifikasi_oleh]
    )
