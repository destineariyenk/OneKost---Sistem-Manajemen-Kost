from datetime import date
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from backend.models.sewa import Sewa
from backend.models.tagihan import Tagihan
from backend.models.pembayaran import Pembayaran


class TagihanRepository:

    def __init__(self, db: Session):
        self.db = db

    # Mengambil penyewaan berdasarkan ID
    def get_rental_by_id(self, rental_id):
        return (
            self.db.query(Sewa)
            .options(
                joinedload(Sewa.kamar)
            )
            .filter(Sewa.id == rental_id)
            .first()
        )

    # Mengambil seluruh penyewaan aktif
    def get_active_rentals(self):
        return (
            self.db.query(Sewa)
            .filter(Sewa.aktif.is_(True))
            .all()
        )

    # Memeriksa apakah tagihan periode tertentu sudah ada
    def get_bill_by_period(self, rental_id, period):
        return (
            self.db.query(Tagihan)
            .filter(
                Tagihan.sewa_id == rental_id,
                Tagihan.periode == period
            )
            .first()
        )

    # Membuat tagihan tanpa langsung melakukan commit
    def create_bill(self, rental_id, period, amount):

        bill = Tagihan(
            sewa_id=rental_id,
            periode=period,
            jumlah=amount,
            status="belum_bayar"
        )

        self.db.add(bill)
        self.db.flush()

        return bill

    # Mengambil seluruh tagihan berdasarkan penyewaan
    def get_bills_by_rental(self, rental_id):
        return (
            self.db.query(Tagihan)
            .filter(Tagihan.sewa_id == rental_id)
            .order_by(Tagihan.periode.asc())
            .all()
        )

    # Menghitung total pembayaran yang sudah diverifikasi
    def get_total_verified_payment(self, bill_id):

        total = (
            self.db.query(
                func.coalesce(
                    func.sum(Pembayaran.jumlah),
                    0
                )
            )
            .filter(
                Pembayaran.tagihan_id == bill_id,
                Pembayaran.status == "terverifikasi"
            )
            .scalar()
        )

        return Decimal(str(total))

    # Memperbarui status tagihan berdasarkan pembayaran terverifikasi
    def update_bill_status(self, bill):

        total_paid = self.get_total_verified_payment(
            bill.id
        )

        bill_amount = Decimal(str(bill.jumlah))

        if total_paid >= bill_amount:
            bill.status = "lunas"

        elif total_paid > 0:
            bill.status = "sebagian_dibayar"

        else:
            bill.status = "belum_bayar"

        return bill

    # Menyimpan perubahan
    def commit(self):
        self.db.commit()

    # Membatalkan perubahan jika terjadi kesalahan
    def rollback(self):
        self.db.rollback()