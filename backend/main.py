
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.core.scheduler import (
    start_scheduler,
    stop_scheduler
)
from backend.presentation.rendering import router as rendering_router
from backend.presentation.exception_handlers import (
    register_exception_handlers
)

# API
from backend.presentation.api.auth_api import router as auth_router
from backend.presentation.api.room_api import router as room_router
from backend.presentation.api.rental_api import router as rental_router
from backend.presentation.api.payment_api import router as payment_router
from backend.presentation.api.dashboard_api import router as dashboard_router
from backend.presentation.api.resident_api import router as resident_router
from backend.presentation.api.complaint_api import router as complaint_router
from backend.presentation.api.penghuni_api import router as penghuni_router

# Audit
from backend.audit.audit_logger import MemoryLogTracker
from backend.audit.audit_middleware import AuditMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):

    start_scheduler()

    yield

    stop_scheduler()


app = FastAPI(
    title="OneKost API",
    description="Sistem Manajemen Kost OneKost",
    version="1.0.0",
    lifespan=lifespan
)


# =====================================================
# AUDIT SYSTEM
# =====================================================

audit_tracker = MemoryLogTracker()

app.add_middleware(
    AuditMiddleware,
    tracker=audit_tracker
)


# =====================================================
# EXCEPTION HANDLERS
# =====================================================

register_exception_handlers(app)


# =====================================================
# API ROUTERS
# =====================================================

app.include_router(auth_router)
app.include_router(room_router)
app.include_router(rental_router)
app.include_router(payment_router)
app.include_router(dashboard_router)
app.include_router(resident_router)
app.include_router(complaint_router)
app.include_router(penghuni_router)
app.include_router(rendering_router)

# Static assets are served by the same origin as the FastAPI application.
app.mount("/public", StaticFiles(directory="frontend/public"), name="public")


# =====================================================
# ROOT ENDPOINT
# =====================================================

@app.get("/")
def root():
    return {
        "success": True,
        "message": "OneKost API berjalan."
    }


# =====================================================
# AUDIT SUMMARY
# =====================================================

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


# =====================================================
# CORS CONFIGURATION
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
