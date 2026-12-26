from decimal import Decimal
from uuid import uuid4

from backend.business_logic.exceptions import (
    PembayaranTidakValidError,
    DataTidakDitemukanError
)

from backend.business_logic.interfaces.payment_repository_interface import (
    IPaymentRepository
)

from backend.business_logic.interfaces.payment_method_interface import (
    PaymentMethod
)

class PaymentService:
    """Mengelola logika bisnis pembayaran."""

    def __init__(
        self,
        payment_repository: IPaymentRepository,
        payment_methods: dict[str, PaymentMethod]
    ):
        self.payment_repository = payment_repository
        self.payment_methods = payment_methods

    # BR-03: Membuat pembayaran
    def create_payment(self, tagihan_id, metode, jumlah):

        amount = Decimal(str(jumlah))

        if not amount.is_finite() or amount <= 0:
            raise PembayaranTidakValidError(
                "Jumlah pembayaran harus lebih dari nol."
            )

    
        payment_method = self.payment_methods.get(metode)

        if payment_method is None:
            raise PembayaranTidakValidError(
                "Metode pembayaran tidak valid."
            )

        payment_method.validate(amount)

        repo = self.payment_repository

        with repo.transaction():

            # Mengunci tagihan untuk mencegah
            # pembayaran bersamaan yang melebihi sisa tagihan.
            bill = repo.get_bill_for_update(tagihan_id)

            if bill is None:
                raise DataTidakDitemukanError(
                    f"Tagihan ID {tagihan_id} tidak ditemukan."
                )

            remaining = repo.get_remaining_bill(tagihan_id)

            if remaining <= 0:
                raise PembayaranTidakValidError(
                    "Tagihan sudah lunas."
                )

            if amount > remaining:
                raise PembayaranTidakValidError(
                    f"Pembayaran melebihi sisa tagihan. "
                    f"Sisa: Rp{remaining:,.2f}."
                )

            payment_code = f"PAY-{uuid4().hex[:12].upper()}"

            payment = repo.add_payment(
                kode=payment_code,
                tagihan_id=tagihan_id,
                metode=payment_method.method_name,
                jumlah=amount
            )
        return payment

    # Verifikasi pembayaran oleh admin
    def verify_payment(self, payment_id, admin_id):

        repo = self.payment_repository

        with repo.transaction():

            # Urutan penguncian konsisten:
            # Tagihan terlebih dahulu, lalu pembayaran.
            payment_info = repo.get_payment_by_id(payment_id)

            if payment_info is None:
                raise DataTidakDitemukanError(
                    f"Pembayaran ID {payment_id} tidak ditemukan."
                )

            bill = repo.get_bill_for_update(
                payment_info.tagihan_id
            )

            if bill is None:
                raise DataTidakDitemukanError(
                    "Tagihan pembayaran tidak ditemukan."
                )

            payment = repo.get_payment_for_update(payment_id)

            if payment.status != "menunggu":
                raise PembayaranTidakValidError(
                    "Pembayaran sudah diproses dan "
                    "tidak dapat diverifikasi ulang."
                )

            remaining = repo.get_remaining_bill(bill.id)

            if Decimal(str(payment.jumlah)) > remaining:
                raise PembayaranTidakValidError(
                    "Pembayaran tidak dapat diverifikasi "
                    "karena melebihi sisa tagihan."
                )

            payment.status = "terverifikasi"
            payment.diverifikasi_oleh = admin_id

            total_paid = repo.get_total_verified_payment(bill.id)

            if total_paid >= Decimal(str(bill.jumlah)):
                bill.status = "lunas"
            elif total_paid > 0:
                bill.status = "sebagian_dibayar"
            else:
                bill.status = "belum_bayar"

        return payment
