
from abc import ABC, abstractmethod


class IPaymentRepository(ABC):

    """Kontrak akses data dan transaksi pembayaran."""

    @abstractmethod
    def transaction(self):
        pass

    @abstractmethod
    def get_bill_by_id(self, tagihan_id):
        pass

    @abstractmethod
    def get_bill_for_update(self, tagihan_id):
        pass

    @abstractmethod
    def get_payment_by_id(self, payment_id):
        pass

    @abstractmethod
    def get_payment_detail_by_id(self, payment_id):
        pass

    @abstractmethod
    def get_payment_for_update(self, payment_id):
        pass

    @abstractmethod
    def get_total_verified_payment(self, tagihan_id):
        pass

    @abstractmethod
    def get_remaining_bill(self, tagihan_id):
        pass

    @abstractmethod
    def add_payment(self, kode, tagihan_id, metode, jumlah):
        pass

    @abstractmethod
    def get_bill_owner_user_id(self, tagihan_id):
        pass

    @abstractmethod
    def flush(self):
        pass
