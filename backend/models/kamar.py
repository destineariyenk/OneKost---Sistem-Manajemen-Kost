from sqlalchemy import String, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base


class Kamar(Base):
    __tablename__ = "kamar"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    nomor: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False
    )

    tipe: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    harga: Mapped[float] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="tersedia"
    )

    sewa = relationship(
        "Sewa",
        back_populates="kamar"
    )