
from fastapi import FastAPI

from backend.presentation.exception_handlers import (
    register_exception_handlers
)

from backend.presentation.api.room_api import router as room_router
from backend.presentation.api.rental_api import router as rental_router
from backend.presentation.api.payment_api import router as payment_router

from backend.audit.audit_logger import MemoryLogTracker
from backend.audit.audit_middleware import AuditMiddleware


app = FastAPI(
    title="OneKost API",
    description="Sistem Manajemen Kost OneKost",
    version="1.0.0"
)

# Inisialisasi audit tracker
audit_tracker = MemoryLogTracker()

# Mengaktifkan audit middleware
app.add_middleware(
    AuditMiddleware,
    tracker=audit_tracker
)

# Mendaftarkan error handlers
register_exception_handlers(app)

# Mendaftarkan API
app.include_router(room_router)
app.include_router(rental_router)
app.include_router(payment_router)


@app.get("/")
def root():
    return {
        "success": True,
        "message": "OneKost API berjalan."
    }


@app.get("/audit/summary")
def audit_summary():
    return {
        "success": True,
        "data": {
            "total_requests": audit_tracker.get_total_requests(),
            "frequency_by_status": (
                audit_tracker.get_frequency_by_status()
            ),
            "endpoints_by_status": (
                audit_tracker.get_endpoints_by_status()
            ),
            "unique_ip_count": (
                audit_tracker.get_unique_ip_count()
            )
        }
    }
