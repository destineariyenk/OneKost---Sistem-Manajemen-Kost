from backend.data_access.tagihan_repository import TagihanRepository
from backend.business_logic.tagihan_service import TagihanService
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from backend.models.penghuni import Penghuni
from backend.core.database import get_db
from backend.core.dependencies import get_current_admin
from backend.models.user import User
from backend.models.sewa import Sewa
from backend.models.kamar import Kamar
from backend.models.tagihan import Tagihan

from backend.data_access.rental_repository import RentalRepository
from backend.data_access.room_repository import RoomRepository
from backend.business_logic.rental_service import RentalService


router = APIRouter(
    prefix="/rentals",
    tags=["Rentals"]
)


class RentalCreate(BaseModel):
    kamar_id: int = Field(gt=0)
    penghuni_id: int = Field(gt=0)
    tgl_masuk: date


class RentalUpdate(BaseModel):
    kamar_id: int | None = Field(default=None, gt=0)
    penghuni_id: int | None = Field(default=None, gt=0)
    tgl_masuk: date | None = None


def get_rental_service(db: Session = Depends(get_db)):

    rental_repository = RentalRepository(db)
    room_repository = RoomRepository(db)

    tagihan_repository = TagihanRepository(db)
    tagihan_service = TagihanService(
        tagihan_repository
    )

    return RentalService(
        rental_repository=rental_repository,
        room_repository=room_repository,
        tagihan_service=tagihan_service
    )


# =====================================================
# ADMIN - DAFTAR PENYEWAAN
# =====================================================

@router.get("/")
def get_all_rentals(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):


    rentals = (
        db.query(Sewa)
        .options(
            joinedload(Sewa.penghuni)
            .joinedload(Penghuni.user),

            joinedload(Sewa.kamar)
        )
        .order_by(Sewa.id.desc())
        .all()
    )


    result = []

    for rental in rentals:

        result.append({
            "id": rental.id,

            "penghuni": {
                "id": rental.penghuni.id,
                "nama": rental.penghuni.nama,
                "email": rental.penghuni.user.email,
                "no_hp": rental.penghuni.no_hp
            },

            "kamar": {
                "id": rental.kamar.id,
                "nomor": rental.kamar.nomor,
                "tipe": rental.kamar.tipe,
                "harga": str(rental.kamar.harga)
            },

            "tgl_masuk": rental.tgl_masuk.isoformat(),

            "tgl_keluar": (
                rental.tgl_keluar.isoformat()
                if rental.tgl_keluar else None
            ),

            "aktif": rental.aktif
        })

    return {
        "success": True,
        "message": "Data penyewaan berhasil diambil.",
        "total": len(result),
        "data": result
    }


# =====================================================
# ADMIN - MEMBUAT PENYEWAAN
# =====================================================

@router.post("/")
def create_rental(
    data: RentalCreate,
    service: RentalService = Depends(get_rental_service),
    current_admin: User = Depends(get_current_admin)
):

    if data.tgl_masuk < date.today():
        # Backdated rentals are allowed for migration/testing and historical correction.
        pass

    rental = service.create_rental(
        kamar_id=data.kamar_id,
        penghuni_id=data.penghuni_id,
        tgl_masuk=data.tgl_masuk
    )

    return {
        "success": True,
        "message": "Penyewaan berhasil dibuat.",
        "data": {
            "id": rental.id,
            "kamar_id": rental.kamar_id,
            "penghuni_id": rental.penghuni_id,
            "aktif": rental.aktif
        }
    }




# =====================================================
# ADMIN - MENGUBAH PENYEWAAN AKTIF
# =====================================================

@router.put("/{rental_id}")
def update_rental(
    rental_id: int,
    data: RentalUpdate,
    service: RentalService = Depends(get_rental_service),
    current_admin: User = Depends(get_current_admin)
):
    rental = service.update_rental(
        rental_id=rental_id,
        kamar_id=data.kamar_id,
        penghuni_id=data.penghuni_id,
        tgl_masuk=data.tgl_masuk
    )

    return {
        "success": True,
        "message": "Penyewaan berhasil diperbarui.",
        "data": {
            "id": rental.id,
            "kamar_id": rental.kamar_id,
            "penghuni_id": rental.penghuni_id,
            "tgl_masuk": rental.tgl_masuk.isoformat(),
            "aktif": rental.aktif
        }
    }

# =====================================================
# ADMIN - CHECKOUT PENGHUNI
# =====================================================

@router.post("/checkout/{penghuni_id}")
def checkout_resident(
    penghuni_id: int,
    service: RentalService = Depends(get_rental_service),
    current_admin: User = Depends(get_current_admin)
):

    rental = service.checkout_resident(penghuni_id)

    return {
        "success": True,
        "message": "Penghuni berhasil checkout.",
        "data": {
            "id": rental.id,
            "tgl_keluar": str(rental.tgl_keluar),
            "aktif": rental.aktif
        }
    }
