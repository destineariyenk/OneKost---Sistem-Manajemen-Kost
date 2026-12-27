
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.core.database import get_db
from backend.core.dependencies import get_current_resident

from backend.models.user import User
from backend.models.sewa import Sewa
from backend.models.tagihan import Tagihan
from backend.models.pembayaran import Pembayaran
from backend.data_access.tagihan_repository import TagihanRepository
from backend.business_logic.tagihan_service import TagihanService


router = APIRouter(
    prefix="/resident",
    tags=["Resident Portal"]
)


@router.get("/overview")
def resident_overview(
    current_user: User = Depends(get_current_resident),
    db: Session = Depends(get_db)
):
    """
    Mengambil ringkasan informasi penghuni
    berdasarkan akun yang sedang login.
    """

    # Mengambil profil penghuni dari akun login
    resident = current_user.penghuni

    if resident is None:
        raise HTTPException(
            status_code=404,
            detail="Profil penghuni belum terdaftar."
        )

    # Mengambil penyewaan aktif
    rental = (
        db.query(Sewa)
        .filter(
            Sewa.penghuni_id == resident.id,
            Sewa.aktif.is_(True)
        )
        .first()
    )

    # Jika belum memiliki penyewaan aktif
    if rental is None:

        return {
            "success": True,
            "message": "Data penghuni berhasil diambil.",
            "data": {
                "nama": resident.nama,
                "kamar": None,
                "tagihan": [],
                "pembayaran": [],
                "total_tagihan": "0",
                "sisa_tagihan": "0",
                "status_tagihan": "Tidak ada sewa aktif"
            }
        }

    # Siapkan tagihan periode berjalan dan maksimal satu bulan ke depan.
    # Unique constraint (sewa_id, periode) mencegah tagihan duplikat.
    TagihanService(TagihanRepository(db)).generate_bills_for_rental(
        rental_id=rental.id,
        commit=True,
        include_next_month=True
    )

    # Mengambil seluruh tagihan dari penyewaan aktif
    bills = (
        db.query(Tagihan)
        .filter(Tagihan.sewa_id == rental.id)
        .order_by(Tagihan.periode.desc())
        .all()
    )

    bill_rows = []

    total_bill = Decimal("0")
    total_remaining = Decimal("0")

    # Menghitung total tagihan dan sisa pembayaran
    for bill in bills:

        paid = (
            db.query(
                func.coalesce(
                    func.sum(Pembayaran.jumlah),
                    0
                )
            )
            .filter(
                Pembayaran.tagihan_id == bill.id,
                Pembayaran.status == "terverifikasi"
            )
            .scalar()
        )

        paid = Decimal(str(paid or 0))

        bill_amount = Decimal(str(bill.jumlah))

        remaining = max(
            bill_amount - paid,
            Decimal("0")
        )

        total_bill += bill_amount
        total_remaining += remaining

        bill_rows.append({
            "id": bill.id,
            "periode": bill.periode.isoformat(),
            "jumlah": str(bill_amount),
            "status": bill.status,
            "sisa": str(remaining)
        })

    # Mengambil riwayat pembayaran
    payments = (
        db.query(Pembayaran)
        .join(
            Tagihan,
            Pembayaran.tagihan_id == Tagihan.id
        )
        .filter(
            Tagihan.sewa_id == rental.id
        )
        .order_by(Pembayaran.id.desc())
        .all()
    )

    payment_rows = [
        {
            "id": payment.id,
            "kode": payment.kode,
            "jumlah": str(payment.jumlah),
            "metode": payment.metode,
            "status": payment.status
        }
        for payment in payments
    ]

    # Menentukan status keseluruhan tagihan
    if not bills:
        bill_status = "Belum ada tagihan"

    elif total_remaining == 0:
        bill_status = "Lunas"

    else:
        bill_status = "Ada tagihan"

    # Mengembalikan data ke frontend
    return {
        "success": True,
        "message": "Data penghuni berhasil diambil.",
        "data": {
            "nama": resident.nama,

            "kamar": {
                "nomor": rental.kamar.nomor,
                "tipe": rental.kamar.tipe,
                "harga": str(rental.kamar.harga)
            },

            "tagihan": bill_rows,

            "pembayaran": payment_rows,

            "total_tagihan": str(total_bill),

            "sisa_tagihan": str(total_remaining),

            "status_tagihan": bill_status
        }
    }
