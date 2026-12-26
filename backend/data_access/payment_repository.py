from backend.business_logic.interfaces.payment_repository_interface import (
    IPaymentRepository
)
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.tagihan import Tagihan
from backend.models.pembayaran import Pembayaran

class PaymentRepository(IPaymentRepository):

    def __init__(self, db: Session):
        self.db = db

    def transaction(self):
        return self.db.begin()

    def get_bill_by_id(self, tagihan_id):
        return (
            self.db.query(Tagihan)
            .filter(Tagihan.id == tagihan_id)
            .first()
        )

    # Mengunci tagihan selama transaksi berlangsung
    def get_bill_for_update(self, tagihan_id):
        return (
            self.db.query(Tagihan)
            .filter(Tagihan.id == tagihan_id)
            .with_for_update()
            .first()
        )

    def get_payment_by_id(self, payment_id):
        return (
            self.db.query(Pembayaran)
            .filter(Pembayaran.id == payment_id)
            .first()
        )

    def get_total_verified_payment(self, tagihan_id):
        total = (
            self.db.query(
                func.coalesce(
                    func.sum(Pembayaran.jumlah), 0
                )
            )
            .filter(
                Pembayaran.tagihan_id == tagihan_id,
                Pembayaran.status == "terverifikasi"
            )
            .scalar()
        )

        return Decimal(str(total))

    def get_remaining_bill(self, tagihan_id):
        bill = self.get_bill_by_id(tagihan_id)

        if bill is None:
            return None

        total_paid = self.get_total_verified_payment(tagihan_id)

        remaining = Decimal(str(bill.jumlah)) - total_paid

        return max(remaining, Decimal("0"))

    # Menambahkan pembayaran tanpa commit
    def add_payment(self, kode, tagihan_id, metode, jumlah):
        payment = Pembayaran(
            kode=kode,
            tagihan_id=tagihan_id,
            metode=metode,
            jumlah=jumlah,
            status="menunggu"
        )

        self.db.add(payment)
        self.db.flush()

        return payment

    # Mengambil pembayaran tanpa mengunci ulang tagihan
    def get_payment_for_update(self, payment_id):
        return (
            self.db.query(Pembayaran)
            .filter(Pembayaran.id == payment_id)
            .with_for_update()
            .first()
        )
