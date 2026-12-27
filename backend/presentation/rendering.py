"""Frontend delivery and server-side rendered OneKost pages."""
from pathlib import Path
from html import escape

from fastapi import APIRouter, Request, Depends
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import decode_access_token
from backend.models.user import User
from backend.data_access.dashboard_repository import DashboardRepository
from backend.models.sewa import Sewa
from backend.models.tagihan import Tagihan
from backend.models.pembayaran import Pembayaran
from sqlalchemy import func
from decimal import Decimal

router = APIRouter(tags=["Frontend Rendering"])
ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend"
PAGES = {
    "login.html": "login.html",
    "dashboard.html": "dashboard.html",
    "rooms.html": "rooms.html",
    "resident.html": "resident.html",
    "complaints.html": "complaints.html",
    "payments.html": "payments.html",
    "rentals.html": "rentals.html",
    "penghuni.html": "penghuni.html",
    "monitoring.html": "monitoring.html",
}


def _current_user(request: Request, db: Session):
    token = request.cookies.get("onekost_access_token")
    if not token:
        return None
    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub", ""))
    except (ValueError, TypeError):
        return None
    return db.query(User).filter(User.id == user_id).first()


def _read_page(name: str) -> str:
    path = FRONTEND / "src" / name
    return path.read_text(encoding="utf-8")


@router.get("/", include_in_schema=False)
@router.get("/login.html", include_in_schema=False)
def login_page():
    return HTMLResponse(_read_page("login.html"))

# ssr
@router.get("/ssr", include_in_schema=False)
@router.get("/dashboard.html", include_in_schema=False)
def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    user = _current_user(request, db)
    if not user:
        return RedirectResponse("/login.html", status_code=303)
    if user.role != "admin":
        return RedirectResponse("/resident.html", status_code=303)

    summary = DashboardRepository(db).get_summary()
    html = _read_page("dashboard.html")
    replacements = {
        'id="adminEmail">Administrator</strong>': f'id="adminEmail">{escape(user.email)}</strong>',
        'id="totalRooms">-</h3>': f'id="totalRooms">{summary["total_rooms"]}</h3>',
        'id="occupiedRooms">-</h3>': f'id="occupiedRooms">{summary["occupied_rooms"]}</h3>',
        'id="availableRooms">-</h3>': f'id="availableRooms">{summary["available_rooms"]}</h3>',
        'id="activeResidents">-</h3>': f'id="activeResidents">{summary["active_residents"]}</h3>',
        'id="monthlyRevenue">Rp0</h3>': f'id="monthlyRevenue">Rp{summary["monthly_revenue"]:,.0f}</h3>',
        'id="totalOutstanding">Rp0</h3>': f'id="totalOutstanding">Rp{summary["total_outstanding"]:,.0f}</h3>',
    }
    for old, new in replacements.items():
        html = html.replace(old, new)
    html = html.replace("<body>", '<body data-rendering="ssr">', 1)
    return HTMLResponse(html)


@router.get("/resident.html", include_in_schema=False)
def resident_dashboard(request: Request, db: Session = Depends(get_db)):
    user = _current_user(request, db)
    if not user:
        return RedirectResponse("/login.html", status_code=303)
    if user.role != "penghuni":
        return RedirectResponse("/dashboard.html", status_code=303)

    html = _read_page("resident.html")
    resident = user.penghuni
    name = resident.nama if resident else user.email
    replacements = {
        'id="residentEmail">Penghuni</strong>': f'id="residentEmail">{escape(user.email)}</strong>',
        'id="welcomeName">Selamat datang</h2>': f'id="welcomeName">Selamat datang, {escape(name)}</h2>',
    }
    if resident:
        rental = db.query(Sewa).filter(Sewa.penghuni_id == resident.id, Sewa.aktif.is_(True)).first()
        if rental:
            bills = db.query(Tagihan).filter(Tagihan.sewa_id == rental.id).order_by(Tagihan.periode.desc()).all()
            total = Decimal("0")
            remaining_total = Decimal("0")
            for bill in bills:
                paid = db.query(func.coalesce(func.sum(Pembayaran.jumlah), 0)).filter(
                    Pembayaran.tagihan_id == bill.id,
                    Pembayaran.status == "terverifikasi"
                ).scalar()
                amount = Decimal(str(bill.jumlah))
                total += amount
                remaining_total += max(amount - Decimal(str(paid or 0)), Decimal("0"))
            replacements.update({
                'id="roomNumber">—</strong>': f'id="roomNumber">{escape(rental.kamar.nomor)}</strong>',
                'id="roomType">Informasi kamar</small>': f'id="roomType">{escape(rental.kamar.tipe)}</small>',
                'id="roomPrice">—</strong>': f'id="roomPrice">Rp{float(rental.kamar.harga):,.0f}</strong>',
                'id="billTotal">—</strong>': f'id="billTotal">Rp{float(total):,.0f}</strong>',
                'id="billRemaining">—</strong>': f'id="billRemaining">Rp{float(remaining_total):,.0f}</strong>',
                'id="billStatus">Status tagihan</small>': f'id="billStatus">{"Lunas" if remaining_total == 0 else "Ada tagihan"}</small>',
            })
    for old, new in replacements.items():
        html = html.replace(old, new)
    html = html.replace("<body>", '<body data-rendering="ssr">', 1)
    return HTMLResponse(html)

#csr
@router.get("/csr", include_in_schema=False)
def csr_demonstration():
    # Endpoint praktikum menggunakan halaman Manajemen Kamar yang memang
    # mengambil dan memperbarui data melalui Fetch API.
    return HTMLResponse(_read_page("rooms.html"))


@router.get("/{page_name}.html", include_in_schema=False)
def frontend_page(page_name: str):
    filename = f"{page_name}.html"
    if filename not in PAGES or filename in ("login.html", "dashboard.html", "resident.html"):
        return HTMLResponse("Halaman tidak ditemukan", status_code=404)
    return HTMLResponse(_read_page(filename))
