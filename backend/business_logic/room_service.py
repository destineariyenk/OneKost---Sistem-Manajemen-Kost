from backend.business_logic.exceptions import (
    KamarTerisiError,
    DataTidakDitemukanError
)


class RoomService:

    def __init__(self, repository):
        self.repository = repository

    def delete_room(self, room_id):
        # Memeriksa keberadaan kamar
        room = self.repository.get_by_id(room_id)

        if room is None:
            raise DataTidakDitemukanError(
                f"Kamar dengan ID {room_id} tidak ditemukan."
            )

        # BR-04: Kamar dengan sewa aktif tidak boleh dihapus
        if self.repository.has_active_rental(room_id):
            raise KamarTerisiError(
                "Kamar tidak dapat dihapus karena masih memiliki sewa aktif."
            )

        return self.repository.delete(room_id)
