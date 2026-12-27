
from calendar import monthrange
from datetime import date
from decimal import Decimal

from backend.models.tagihan import Tagihan
from backend.business_logic.exceptions import (
    DataTidakDitemukanError
)


class TagihanService:

    def __init__(self, tagihan_repository):
        self.tagihan_repository = tagihan_repository

    # Menghitung tanggal anniversary bulanan.
    # Tanggal asli tetap dipertahankan sebagai acuan.
    @staticmethod
    def calculate_anniversary(start_date, month_offset):

        absolute_month = (
            start_date.year * 12
            + start_date.month - 1
            + month_offset
        )

        year = absolute_month // 12
        month = absolute_month % 12 + 1

        last_day = monthrange(year, month)[1]

        day = min(start_date.day, last_day)

        return date(year, month, day)

    # Menghitung tanggal periode tagihan yang sudah dimulai
    def get_due_periods(
        self,
        start_date,
        today=None,
        end_date=None,
        future_months=0
    ):

        today = today or date.today()

        limit_date = today

        if future_months > 0:
            offset = 0
            while self.calculate_anniversary(start_date, offset) <= today:
                offset += 1
            limit_date = self.calculate_anniversary(
                start_date, offset + future_months - 1
            )

        if end_date is not None:
            limit_date = min(limit_date, end_date)

        periods = []
        month_offset = 0

        while True:

            period = self.calculate_anniversary(
                start_date,
                month_offset
            )

            if period > limit_date:
                break

            periods.append(period)
            month_offset += 1

        return periods

    # Membuat tagihan untuk satu penyewaan
    def generate_bills_for_rental(
        self,
        rental_id,
        today=None,
        commit=True,
        include_next_month=False
    ):

        repo = self.tagihan_repository

        rental = repo.get_rental_by_id(rental_id)

        if rental is None:
            raise DataTidakDitemukanError(
                f"Penyewaan ID {rental_id} tidak ditemukan."
            )

        today = today or date.today()

        periods = self.get_due_periods(
            start_date=rental.tgl_masuk,
            today=today,
            end_date=rental.tgl_keluar,
            future_months=1 if include_next_month and rental.aktif else 0
        )

        amount = Decimal(str(rental.kamar.harga))

        created = []
        existing = []

        try:

            for period in periods:

                bill = repo.get_bill_by_period(
                    rental_id,
                    period
                )

                if bill is not None:
                    repo.update_bill_status(bill)
                    existing.append(bill.id)
                    continue

                bill = repo.create_bill(
                    rental_id=rental_id,
                    period=period,
                    amount=amount
                )

                created.append(bill.id)

            if commit:
                repo.commit()

        except Exception:
            repo.rollback()
            raise

        return {
            "rental_id": rental_id,
            "created_count": len(created),
            "existing_count": len(existing),
            "created_ids": created,
            "existing_ids": existing
        }

    # Memproses seluruh penyewaan aktif
    def generate_bills_for_all_active_rentals(
        self,
        today=None
    ):

        repo = self.tagihan_repository

        rentals = repo.get_active_rentals()

        results = []

        for rental in rentals:

            result = self.generate_bills_for_rental(
                rental_id=rental.id,
                today=today
            )

            results.append(result)

        return {
            "total_rentals": len(rentals),
            "results": results
        }

    # Memperbarui status seluruh tagihan
    def synchronize_bill_status(self, commit=True):

        repo = self.tagihan_repository
        bills = repo.db.query(Tagihan).all()

        try:
            for bill in bills:
                repo.update_bill_status(bill)

            if commit:
                repo.commit()

        except Exception:
            repo.rollback()
            raise

        return len(bills)
