from fastapi import HTTPException
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.data_access.room_repository import RoomRepository
from backend.business_logic.room_service import RoomService
from backend.core.dependencies import (
    get_current_user,
    get_current_admin
)
from backend.models.user import User

router = APIRouter(
    prefix="/rooms",
    tags=["Rooms"]
)


# Schema input CREATE
class RoomCreate(BaseModel):
    nomor: str = Field(min_length=1, max_length=20)
    tipe: str = Field(min_length=1, max_length=50)
    harga: float = Field(gt=0)


# Schema input UPDATE
class RoomUpdate(BaseModel):
    nomor: str | None = Field(
        default=None, min_length=1, max_length=20
    )
    tipe: str | None = Field(
        default=None, min_length=1, max_length=50
    )
    harga: float | None = Field(default=None, gt=0)


def get_room_service(db: Session = Depends(get_db)):
    repository = RoomRepository(db)
    return RoomService(repository)


# CREATE
@router.post("/", status_code=status.HTTP_201_CREATED)
def create_room(
    data: RoomCreate,
    service: RoomService = Depends(get_room_service),
    current_user: User = Depends(get_current_admin)
):
    room = service.create_room(
        nomor=data.nomor,
        tipe=data.tipe,
        harga=data.harga
    )

    return {
        "success": True,
        "message": "Kamar berhasil dibuat.",
        "data": {
            "id": room.id,
            "nomor": room.nomor,
            "tipe": room.tipe,
            "harga": str(room.harga),
            "status": room.status
        }
    }



# READ ALL
@router.get("/")
def get_all_rooms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repository = RoomRepository(db)
    rooms = repository.get_all()
    occupied_room_ids = repository.get_active_room_ids()

    return {
        "success": True,
        "data": [
            {
                "id": room.id,
                "nomor": room.nomor,
                "tipe": room.tipe,
                "harga": str(room.harga),
                # Sewa aktif menjadi sumber kebenaran status kamar.
                "status": (
                    "terisi"
                    if room.id in occupied_room_ids
                    else "tersedia"
                )
            }
            for room in rooms
        ]
    }


# UPDATE
@router.put("/{room_id}")
def update_room(
    room_id: int,
    data: RoomUpdate,
    service: RoomService = Depends(get_room_service),
    current_user: User = Depends(get_current_admin)
):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=422,
            detail="Minimal satu atribut kamar harus diisi."
        )

    room = service.update_room(room_id, **updates)

    return {
        "success": True,
        "message": "Kamar berhasil diperbarui.",
        "data": {
            "id": room.id,
            "nomor": room.nomor,
            "tipe": room.tipe,
            "harga": str(room.harga),
            "status": room.status
        }
    }


# DELETE
@router.delete("/{room_id}", status_code=status.HTTP_200_OK)
def delete_room(
    room_id: int,
    service: RoomService = Depends(get_room_service),
    current_user: User = Depends(get_current_admin)
):
    service.delete_room(room_id)

    return {
        "success": True,
        "message": "Kamar berhasil dihapus.",
        "data": {
            "id": room_id
        }
    }
