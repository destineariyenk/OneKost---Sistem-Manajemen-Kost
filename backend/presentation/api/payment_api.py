
from decimal import Decimal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload

from backend.core.database import get_db
from backend.core.dependencies import (
    get_current_admin,
    get_current_resident
)

from backend.models.user import User
from backend.models.penghuni import Penghuni
from backend.models.pembayaran import Pembayaran
from backend.models.tagihan import Tagihan
from backend.models.sewa import Sewa

from backend.data_access.payment_repository import PaymentRepository
from backend.business_logic.payment_service import PaymentService

from backend.business_logic.payment_methods.bank_transfer import (
    BankTransferPayment
)
from backend.business_logic.payment_methods.e_wallet import (
    EWalletPayment
)
from backend.business_logic.payment_methods.cash import (
    CashPayment
)

router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)

# ==========================================
# REQUEST SCHEMAS
# ==========================================

class PaymentCreate(BaseModel):
    tagihan_id: int = Field(gt=0)
    metode: str
    jumlah: Decimal = Field(gt=0)

class PaymentReject(BaseModel):
    alasan: str = Field(
        min_length=1,
        max_length=1000
    )

# ==========================================
# DEPENDENCY
# ==========================================

def get_payment_service(
    db: Session = Depends(get_db)
):

    repository = PaymentRepository(db)

    payment_methods = {
        "Bank Transfer": BankTransferPayment(),
        "E-Wallet": EWalletPayment(),
        "Tunai": CashPayment()
    }

    return PaymentService(
        payment_repository=repository,
        payment_methods=payment_methods
    )

# ==========================================
# ADMIN - DAFTAR SELURUH PEMBAYARAN
# ==========================================

@router.get("/")
def get_all_payments(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):

    payments = (
        db.query(Pembayaran)
        .options(
            joinedload(Pembayaran.tagihan)
            .joinedload(Tagihan.sewa)
            .joinedload(Sewa.penghuni)
            .joinedload(Penghuni.user),

            joinedload(Pembayaran.tagihan)
            .joinedload(Tagihan.sewa)
            .joinedload(Sewa.kamar)
        )
        .order_by(Pembayaran.id.desc())
        .all()
    )

    result = []

    for payment in payments:

        bill = payment.tagihan
        rental = bill.sewa
        resident = rental.penghuni
        room = rental.kamar

        result.append({
            "id": payment.id,
            "kode": payment.kode,
            "tagihan_id": bill.id,
            "jumlah": str(payment.jumlah),
            "metode": payment.metode,
            "status": payment.status,

            "bukti_path": payment.bukti_path,

            "alasan_penolakan": (
                payment.alasan_penolakan
            ),

            "dibayar_pada": (
                payment.dibayar_pada.isoformat()
                if payment.dibayar_pada else None
            ),

            "diverifikasi_pada": (
                payment.diverifikasi_pada.isoformat()
                if payment.diverifikasi_pada else None
            ),

            "penghuni": {
                "id": resident.id,
                "nama": resident.nama,
                "email": resident.user.email
            },

            "kamar": {
                "id": room.id,
                "nomor": room.nomor,
                "tipe": room.tipe
            },

            "tagihan": {
                "id": bill.id,
                "periode": bill.periode.isoformat(),
                "jumlah": str(bill.jumlah),
                "status": bill.status
            }
        })

    return {
        "success": True,
        "message": "Data pembayaran berhasil diambil.",
        "total": len(result),
        "data": result
    }

# ==========================================
# ADMIN - DETAIL PEMBAYARAN
# ==========================================

@router.get("/{payment_id}")
def get_payment_detail(
    payment_id: int,
    service: PaymentService = Depends(get_payment_service),
    current_admin: User = Depends(get_current_admin)
):

    payment = (
        service.payment_repository
        .get_payment_detail_by_id(payment_id)
    )

    if payment is None:
        from backend.business_logic.exceptions import (
            DataTidakDitemukanError
        )

        raise DataTidakDitemukanError(
            f"Pembayaran ID {payment_id} tidak ditemukan."
        )

    bill = payment.tagihan
    rental = bill.sewa
    resident = rental.penghuni
    room = rental.kamar

    return {
        "success": True,
        "message": "Detail pembayaran berhasil diambil.",
        "data": {
            "id": payment.id,
            "kode": payment.kode,

            "penghuni": resident.nama,
            "email": resident.user.email,
            "no_hp": resident.no_hp,

            "kamar": room.nomor,
            "tipe_kamar": room.tipe,

            "tagihan_id": bill.id,
            "periode": bill.periode.isoformat(),
            "jumlah_tagihan": str(bill.jumlah),
            "status_tagihan": bill.status,

            "jumlah": str(payment.jumlah),
            "metode": payment.metode,
            "status": payment.status,

            "bukti_path": payment.bukti_path,

            "dibayar_pada": (
                payment.dibayar_pada.isoformat()
                if payment.dibayar_pada else None
            ),

            "diverifikasi_pada": (
                payment.diverifikasi_pada.isoformat()
                if payment.diverifikasi_pada else None
            ),

            "alasan_penolakan": (
                payment.alasan_penolakan
            )
        }
    }

# ==========================================
# PENGHUNI - MENGAJUKAN PEMBAYARAN
# ==========================================

@router.post("/")
def create_payment(
    data: PaymentCreate,
    service: PaymentService = Depends(get_payment_service),
    current_user: User = Depends(get_current_resident)
):

    payment = service.create_payment(
        tagihan_id=data.tagihan_id,
        metode=data.metode,
        jumlah=data.jumlah,
        user_id=current_user.id
    )

    return {
        "success": True,
        "message": "Pembayaran berhasil diajukan.",
        "data": {
            "id": payment.id,
            "kode": payment.kode,
            "tagihan_id": payment.tagihan_id,
            "jumlah": str(payment.jumlah),
            "status": payment.status
        }
    }

# ==========================================
# ADMIN - VERIFIKASI PEMBAYARAN
# ==========================================

@router.post("/{payment_id}/verify")
def verify_payment(
    payment_id: int,
    service: PaymentService = Depends(get_payment_service),
    current_admin: User = Depends(get_current_admin)
):

    payment = service.verify_payment(
        payment_id=payment_id,
        admin_id=current_admin.id
    )

    return {
        "success": True,
        "message": "Pembayaran berhasil diverifikasi.",
        "data": {
            "id": payment.id,
            "kode": payment.kode,
            "status": payment.status,
            "diverifikasi_oleh": payment.diverifikasi_oleh,
            "diverifikasi_pada": (
                payment.diverifikasi_pada.isoformat()
                if payment.diverifikasi_pada else None
            )
        }
    }

# ==========================================
# ADMIN - MENOLAK PEMBAYARAN
# ==========================================

@router.post("/{payment_id}/reject")
def reject_payment(
    payment_id: int,
    data: PaymentReject,
    service: PaymentService = Depends(get_payment_service),
    current_admin: User = Depends(get_current_admin)
):

    payment = service.reject_payment(
        payment_id=payment_id,
        admin_id=current_admin.id,
        alasan=data.alasan
    )

    return {
        "success": True,
        "message": "Pembayaran berhasil ditolak.",
        "data": {
            "id": payment.id,
            "kode": payment.kode,
            "status": payment.status,
            "alasan_penolakan": payment.alasan_penolakan
        }
    }