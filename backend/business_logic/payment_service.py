
from decimal import Decimal
from uuid import uuid4
from datetime import datetime

from backend.business_logic.exceptions import (
    PembayaranTidakValidError,
    DataTidakDitemukanError,
    AksesDitolakError
)

from backend.business_logic.interfaces.payment_repository_interface import (
    IPaymentRepository
)

from backend.business_logic.interfaces.payment_method_interface import (
    PaymentMethod
)


class PaymentService:

    """Mengelola seluruh logika bisnis pembayaran OneKost."""

    def __init__(
        self,
        payment_repository: IPaymentRepository,
        payment_methods: dict[str, PaymentMethod]
    ):

        self.payment_repository = payment_repository
        self.payment_methods = payment_methods

    # ==========================================
    # MEMBUAT PEMBAYARAN
    # ==========================================

    def create_payment(
        self,
        tagihan_id,
        metode,
        jumlah,
        user_id
    ):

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

            bill = repo.get_bill_for_update(tagihan_id)

            if bill is None:
                raise DataTidakDitemukanError(
                    f"Tagihan ID {tagihan_id} tidak ditemukan."
                )

            owner_user_id = repo.get_bill_owner_user_id(
                tagihan_id
            )

            if owner_user_id != user_id:
                raise AksesDitolakError(
                    "Kamu tidak memiliki akses ke tagihan ini."
                )

            remaining = repo.get_remaining_bill(tagihan_id)
            pending_amount = repo.get_total_pending_payment(tagihan_id)
            available_to_request = max(
                remaining - pending_amount,
                Decimal("0")
            )

            if available_to_request <= 0:
                raise PembayaranTidakValidError(
                    "Tagihan sudah lunas."
                )

            if amount > available_to_request:
                raise PembayaranTidakValidError(
                    "Nominal pembayaran melebihi sisa yang dapat diajukan "
                    "setelah memperhitungkan pengajuan yang masih menunggu. "
                    f"Maksimal pengajuan saat ini: Rp{available_to_request:,.2f}."
                )

            payment_code = (
                f"PAY-{uuid4().hex[:12].upper()}"
            )

            payment = repo.add_payment(
                kode=payment_code,
                tagihan_id=tagihan_id,
                metode=payment_method.method_name,
                jumlah=amount
            )

        return payment

    # ==========================================
    # VERIFIKASI PEMBAYARAN
    # ==========================================

    def verify_payment(self, payment_id, admin_id):

        repo = self.payment_repository

        with repo.transaction():

            payment_info = repo.get_payment_by_id(
                payment_id
            )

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

            payment = repo.get_payment_for_update(
                payment_id
            )

            if payment is None:
                raise DataTidakDitemukanError(
                    "Data pembayaran tidak ditemukan."
                )

            if payment.status != "menunggu":
                raise PembayaranTidakValidError(
                    "Pembayaran sudah diproses dan "
                    "tidak dapat diverifikasi ulang."
                )

            remaining = repo.get_remaining_bill(bill.id)

            if Decimal(str(payment.jumlah)) > remaining:
                raise PembayaranTidakValidError(
                    "Pembayaran melebihi sisa tagihan."
                )

            payment.status = "terverifikasi"
            payment.diverifikasi_oleh = admin_id
            payment.diverifikasi_pada = datetime.now()

            payment.alasan_penolakan = None

            # Memastikan perubahan status masuk ke database
            # sebelum menghitung total pembayaran.
            repo.flush()

            total_paid = repo.get_total_verified_payment(
                bill.id
            )

            bill_amount = Decimal(str(bill.jumlah))

            if total_paid >= bill_amount:
                bill.status = "lunas"

            elif total_paid > 0:
                bill.status = "sebagian_dibayar"

            else:
                bill.status = "belum_bayar"

        return payment

    # ==========================================
    # MENOLAK PEMBAYARAN
    # ==========================================

    def reject_payment(
        self,
        payment_id,
        admin_id,
        alasan
    ):

        reason = str(alasan or "").strip()

        if not reason:
            raise PembayaranTidakValidError(
                "Alasan penolakan wajib diisi."
            )

        if len(reason) > 1000:
            raise PembayaranTidakValidError(
                "Alasan penolakan maksimal 1000 karakter."
            )

        repo = self.payment_repository

        with repo.transaction():

            payment_info = repo.get_payment_by_id(
                payment_id
            )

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

            payment = repo.get_payment_for_update(
                payment_id
            )

            if payment is None:
                raise DataTidakDitemukanError(
                    "Data pembayaran tidak ditemukan."
                )

            if payment.status != "menunggu":
                raise PembayaranTidakValidError(
                    "Pembayaran sudah diproses dan "
                    "tidak dapat ditolak ulang."
                )

            payment.status = "ditolak"
            payment.alasan_penolakan = reason

        return payment
