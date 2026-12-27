
from datetime import date

from sqlalchemy import (
    String,
    ForeignKey,
    Numeric,
    Date,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


class Tagihan(Base):
    __tablename__ = "tagihan"

    __table_args__ = (
        UniqueConstraint(
            "sewa_id",
            "periode",
            name="uq_tagihan_sewa_periode"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    sewa_id: Mapped[int] = mapped_column(
        ForeignKey("sewa.id"),
        nullable=False
    )

    periode: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    jumlah: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="belum_bayar"
    )

    sewa = relationship(
        "Sewa",
        back_populates="tagihan"
    )

    pembayaran = relationship(
        "Pembayaran",
        back_populates="tagihan"
    )
