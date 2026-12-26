from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.data_access.room_repository import RoomRepository
from backend.business_logic.room_service import RoomService


router = APIRouter(
    prefix="/rooms",
    tags=["Rooms"]
)


def get_room_service(db: Session = Depends(get_db)):
    repository = RoomRepository(db)
    return RoomService(repository)


@router.get("/")
def get_all_rooms(db: Session = Depends(get_db)):
    repository = RoomRepository(db)
    return repository.get_all()


@router.delete("/{room_id}", status_code=status.HTTP_200_OK)
def delete_room(
    room_id: int,
    service: RoomService = Depends(get_room_service)
):
    result = service.delete_room(room_id)

    return {
        "success": True,
        "message": "Kamar berhasil dihapus.",
        "data": {
            "id": room_id
        }
    }
