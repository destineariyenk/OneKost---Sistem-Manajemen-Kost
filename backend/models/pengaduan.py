from datetime import datetime

from sqlalchemy import (
    String,
    ForeignKey,
    Numeric,
    Text,
    Boolean,
    DateTime
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


class Pengaduan(Base):
    __tablename__ = "pengaduan"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    penghuni_id: Mapped[int] = mapped_column(
        ForeignKey("penghuni.id"),
        nullable=False
    )

    isi: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="menunggu"
    )

    grade: Mapped[str | None] = mapped_column(
        String(5), nullable=True
    )

    similarity_score: Mapped[float | None] = mapped_column(
        Numeric(5, 4), nullable=True
    )

    catatan: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    dari_fallback: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    dibuat_pada: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now
    )

    penghuni = relationship(
        "Penghuni",
        back_populates="pengaduan"
    )