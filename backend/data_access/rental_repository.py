from sqlalchemy.orm import Session

from backend.models.sewa import Sewa
from sqlalchemy import func, and_
from decimal import Decimal

from backend.models.tagihan import Tagihan
from backend.models.pembayaran import Pembayaran
from datetime import date

class RentalRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_active_rental_by_room(self, room_id):
        return (
            self.db.query(Sewa)
            .filter(
                Sewa.kamar_id == room_id,
                Sewa.aktif.is_(True)
            )
            .first()
        )

    def create(self, kamar_id, penghuni_id, tgl_masuk):
        rental = Sewa(
            kamar_id=kamar_id,
            penghuni_id=penghuni_id,
            tgl_masuk=tgl_masuk,
            aktif=True
        )

        self.db.add(rental)
        self.db.flush()
        self.db.refresh(rental)

        return rental


    def get_active_rental_by_resident(self, penghuni_id):
        return (
            self.db.query(Sewa)
            .filter(
                Sewa.penghuni_id == penghuni_id,
                Sewa.aktif.is_(True)
            )
            .first()
        )

    def get_total_outstanding(self, rental_id):
        rows = (
            self.db.query(
                Tagihan.id,
                Tagihan.jumlah,
                func.coalesce(
                    func.sum(Pembayaran.jumlah), 0
                ).label("total_dibayar")
            )
            .outerjoin(
                Pembayaran,
                and_(
                    Pembayaran.tagihan_id == Tagihan.id,
                    Pembayaran.status == "terverifikasi"
                )
            )
            .filter(Tagihan.sewa_id == rental_id)
            .group_by(Tagihan.id, Tagihan.jumlah)
            .all()
        )

        total_outstanding = Decimal("0")

        for row in rows:
            remaining = (
                Decimal(str(row.jumlah))
                - Decimal(str(row.total_dibayar))
            )

            if remaining > 0:
                total_outstanding += remaining

        return total_outstanding

    def complete_checkout(self, rental):
        rental.aktif = False
        rental.tgl_keluar = date.today()

        self.db.flush()
        self.db.refresh(rental)

        return rental

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()