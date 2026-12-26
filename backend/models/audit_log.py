from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    DateTime
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.core.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    waktu: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now
    )

    ip_address: Mapped[str | None] = mapped_column(
        String(45), nullable=True
    )

    endpoint: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    status_code: Mapped[int] = mapped_column(
        Integer, nullable=False
    )