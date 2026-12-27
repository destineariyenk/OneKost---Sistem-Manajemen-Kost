from sqlalchemy.orm import Session
from backend.models.kamar import Kamar


class RoomRepository:

    def __init__(self, db: Session):
        self.db = db

    # CREATE
    def create(self, nomor, tipe, harga):
        room = Kamar(
            nomor=nomor,
            tipe=tipe,
            harga=harga,
            status="tersedia"
        )

        self.db.add(room)
        self.db.commit()
        self.db.refresh(room)

        return room

    # READ ALL
    def get_all(self):
        return self.db.query(Kamar).order_by(Kamar.nomor.asc()).all()

    # Mengambil ID kamar yang sedang memiliki penyewaan aktif.
    # Status aktual ditentukan dari tabel sewa, bukan hanya kolom
    # status pada tabel kamar, agar data lama tetap tersinkron.
    def get_active_room_ids(self):
        from backend.models.sewa import Sewa

        rows = (
            self.db.query(Sewa.kamar_id)
            .filter(Sewa.aktif.is_(True))
            .distinct()
            .all()
        )

        return {row[0] for row in rows}

    # READ BY ID
    def get_by_id(self, room_id):
        return (
            self.db.query(Kamar)
            .filter(Kamar.id == room_id)
            .first()
        )

    # UPDATE
    def update(self, room_id, nomor=None, tipe=None, harga=None):
        room = self.get_by_id(room_id)

        if room is None:
            return None

        if nomor is not None:
            room.nomor = nomor

        if tipe is not None:
            room.tipe = tipe

        if harga is not None:
            room.harga = harga

        self.db.commit()
        self.db.refresh(room)

        return room

    # DELETE
    def delete(self, room_id):
        room = self.get_by_id(room_id)

        if room is None:
            return False

        self.db.delete(room)
        self.db.commit()

        return True

    # Memeriksa apakah kamar memiliki sewa aktif
    def has_active_rental(self, room_id):
        from backend.models.sewa import Sewa

        return (
            self.db.query(Sewa)
            .filter(
                Sewa.kamar_id == room_id,
                Sewa.aktif.is_(True)
            )
            .first()
            is not None
        )