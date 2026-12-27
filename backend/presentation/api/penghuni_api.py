
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from backend.core.database import get_db
from backend.core.dependencies import get_current_admin

from backend.models.user import User
from backend.models.penghuni import Penghuni
from backend.models.sewa import Sewa


router = APIRouter(
    prefix="/penghuni",
    tags=["Data Penghuni"]
)


# =====================================================
# ADMIN - MENGAMBIL SELURUH DATA PENGHUNI
# =====================================================

@router.get("/")
def get_all_penghuni(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):

    penghuni_list = (
        db.query(Penghuni)
        .options(
            joinedload(Penghuni.user),
            joinedload(Penghuni.sewa).joinedload(Sewa.kamar)
        )
        .order_by(Penghuni.id.desc())
        .all()
    )

    result = []

    for penghuni in penghuni_list:

        active_rental = next(
            (
                rental
                for rental in penghuni.sewa
                if rental.aktif
            ),
            None
        )

        result.append({
            "id": penghuni.id,
            "user_id": penghuni.user_id,
            "nama": penghuni.nama,
            "email": penghuni.user.email,
            "no_hp": penghuni.no_hp,
            "role": penghuni.user.role,

            "penyewaan_aktif": (
                active_rental is not None
            ),

            "kamar": (
                {
                    "id": active_rental.kamar.id,
                    "nomor": active_rental.kamar.nomor,
                    "tipe": active_rental.kamar.tipe
                }
                if active_rental
                else None
            )
        })

    return {
        "success": True,
        "message": "Data penghuni berhasil diambil.",
        "total": len(result),
        "data": result
    }


# =====================================================
# ADMIN - DETAIL PENGHUNI
# =====================================================

@router.get("/{penghuni_id}")
def get_penghuni_detail(
    penghuni_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):

    penghuni = (
        db.query(Penghuni)
        .options(
            joinedload(Penghuni.user),
            joinedload(Penghuni.sewa).joinedload(Sewa.kamar)
        )
        .filter(Penghuni.id == penghuni_id)
        .first()
    )

    if penghuni is None:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404,
            detail="Data penghuni tidak ditemukan."
        )

    return {
        "success": True,
        "data": {
            "id": penghuni.id,
            "user_id": penghuni.user_id,
            "nama": penghuni.nama,
            "email": penghuni.user.email,
            "no_hp": penghuni.no_hp,

            "penyewaan": [
                {
                    "id": rental.id,
                    "kamar_id": rental.kamar_id,
                    "nomor_kamar": rental.kamar.nomor,
                    "tgl_masuk": rental.tgl_masuk.isoformat(),
                    "tgl_keluar": (
                        rental.tgl_keluar.isoformat()
                        if rental.tgl_keluar else None
                    ),
                    "aktif": rental.aktif
                }
                for rental in penghuni.sewa
            ]
        }
    }
