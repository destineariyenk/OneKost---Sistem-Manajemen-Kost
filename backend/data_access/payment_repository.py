
from contextlib import contextmanager
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from backend.business_logic.interfaces.payment_repository_interface import (
    IPaymentRepository
)

from backend.models.sewa import Sewa
from backend.models.penghuni import Penghuni
from backend.models.tagihan import Tagihan
from backend.models.pembayaran import Pembayaran


class PaymentRepository(IPaymentRepository):

    def __init__(self, db: Session):
        self.db = db

    @contextmanager
    def transaction(self):
        try:
            yield
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    def flush(self):
        self.db.flush()

    def get_bill_by_id(self, tagihan_id):
        return (
            self.db.query(Tagihan)
            .filter(Tagihan.id == tagihan_id)
            .first()
        )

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

    def get_payment_detail_by_id(self, payment_id):
        return (
            self.db.query(Pembayaran)
            .options(
                joinedload(Pembayaran.tagihan)
                .joinedload(Tagihan.sewa)
                .joinedload(Sewa.penghuni),

                joinedload(Pembayaran.tagihan)
                .joinedload(Tagihan.sewa)
                .joinedload(Sewa.kamar)
            )
            .filter(Pembayaran.id == payment_id)
            .first()
        )

    def get_payment_for_update(self, payment_id):
        return (
            self.db.query(Pembayaran)
            .filter(Pembayaran.id == payment_id)
            .with_for_update()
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

    def get_total_pending_payment(self, tagihan_id):
        total = (
            self.db.query(
                func.coalesce(func.sum(Pembayaran.jumlah), 0)
            )
            .filter(
                Pembayaran.tagihan_id == tagihan_id,
                Pembayaran.status == "menunggu"
            )
            .scalar()
        )
        return Decimal(str(total))

    def get_remaining_bill(self, tagihan_id):

        bill = self.get_bill_by_id(tagihan_id)

        if bill is None:
            return None

        total_paid = self.get_total_verified_payment(
            tagihan_id
        )

        remaining = (
            Decimal(str(bill.jumlah)) - total_paid
        )

        return max(remaining, Decimal("0"))

    def add_payment(
        self,
        kode,
        tagihan_id,
        metode,
        jumlah
    ):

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

    def get_bill_owner_user_id(self, tagihan_id):

        return (
            self.db.query(Penghuni.user_id)
            .join(
                Sewa,
                Sewa.penghuni_id == Penghuni.id
            )
            .join(
                Tagihan,
                Tagihan.sewa_id == Sewa.id
            )
            .filter(Tagihan.id == tagihan_id)
            .scalar()
        )
