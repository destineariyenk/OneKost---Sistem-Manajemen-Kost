from backend.core.database import SessionLocal
from backend.data_access.room_repository import RoomRepository


def test_room_crud():
    db = SessionLocal()

    try:
        repository = RoomRepository(db)

        # CREATE
        room = repository.create(
            nomor="TEST01",
            tipe="Standard",
            harga=1000000
        )

        print("\n=== CREATE ===")
        print(room.id, room.nomor, room.tipe, room.harga)

        # READ
        found_room = repository.get_by_id(room.id)

        print("\n=== READ ===")
        print(found_room.nomor)

        # UPDATE
        updated_room = repository.update(
            room.id,
            harga=1200000
        )

        print("\n=== UPDATE ===")
        print(updated_room.harga)

        # DELETE
        deleted = repository.delete(room.id)

        print("\n=== DELETE ===")
        print("Berhasil:", deleted)

        assert found_room is not None
        assert updated_room.harga == 1200000
        assert deleted is True

        print("\nCRUD TEST BERHASIL!")

    finally:
        db.close()


if __name__ == "__main__":
    test_room_crud()
