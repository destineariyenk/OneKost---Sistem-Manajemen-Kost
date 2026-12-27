
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.dependencies import get_current_admin
from backend.models.user import User

from backend.data_access.dashboard_repository import DashboardRepository
from backend.business_logic.dashboard_service import DashboardService


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


def get_dashboard_service(
    db: Session = Depends(get_db)
):
    repository = DashboardRepository(db)
    return DashboardService(repository)


# 1. Ringkasan dashboard - KHUSUS ADMIN
@router.get("/summary")
def get_dashboard_summary(
    service: DashboardService = Depends(get_dashboard_service),
    current_admin: User = Depends(get_current_admin)
):
    return {
        "success": True,
        "message": "Data ringkasan dashboard berhasil diambil.",
        "data": service.get_summary()
    }


# 2. Grafik pembayaran bulanan - KHUSUS ADMIN
@router.get("/payments-chart")
def get_payments_chart(
    months: int = Query(default=6, ge=1, le=24),
    service: DashboardService = Depends(get_dashboard_service),
    current_admin: User = Depends(get_current_admin)
):
    return {
        "success": True,
        "message": "Data grafik pembayaran berhasil diambil.",
        "data": service.get_monthly_payments(months)
    }


# 3. Riwayat pembayaran terbaru - KHUSUS ADMIN
@router.get("/recent-payments")
def get_recent_payments(
    limit: int = Query(default=10, ge=1, le=100),
    service: DashboardService = Depends(get_dashboard_service),
    current_admin: User = Depends(get_current_admin)
):
    return {
        "success": True,
        "message": "Riwayat pembayaran berhasil diambil.",
        "data": service.get_recent_payments(limit)
    }
