import traceback

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from backend.audit.audit_logger import (
    LogEntry,
    MemoryLogTracker
)
from backend.core.database import SessionLocal
from backend.data_access.audit_repository import AuditRepository


class AuditMiddleware(BaseHTTPMiddleware):

    def __init__(self, app, tracker: MemoryLogTracker):
        super().__init__(app)
        self.tracker = tracker

    def save_audit(self, entry: LogEntry):
        db = SessionLocal()

        try:
            repository = AuditRepository(db)

            repository.create_log(
                ip_address=entry.ip_address,
                endpoint=entry.endpoint,
                status_code=entry.status_code
            )

        except Exception as error:
            db.rollback()
            print("\n=== AUDIT DATABASE ERROR ===")
            print(repr(error))
            traceback.print_exc()
            print("============================\n")

        finally:
            db.close()

    async def dispatch(self, request: Request, call_next):

        ip_address = (
            request.client.host
            if request.client
            else "unknown"
        )

        endpoint = request.url.path

        try:
            response = await call_next(request)
            status_code = response.status_code

        except Exception:
            entry = LogEntry(
                ip_address=ip_address,
                endpoint=endpoint,
                status_code=500
            )

            self.tracker.record_log(entry)
            self.save_audit(entry)
            raise

        entry = LogEntry(
            ip_address=ip_address,
            endpoint=endpoint,
            status_code=status_code
        )

        self.tracker.record_log(entry)
        self.save_audit(entry)

        return response
