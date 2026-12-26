from datetime import date

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.core.database import get_db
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


def get_rental_service(db: Session = Depends(get_db)):
    rental_repository = RentalRepository(db)
    room_repository = RoomRepository(db)

    return RentalService(
        rental_repository,
        room_repository
    )


@router.post("/")
def create_rental(
    data: RentalCreate,
    service: RentalService = Depends(get_rental_service)
):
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


@router.post("/checkout/{penghuni_id}")
def checkout_resident(
    penghuni_id: int,
    service: RentalService = Depends(get_rental_service)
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
