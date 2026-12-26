from decimal import Decimal

from backend.business_logic.interfaces.payment_method_interface import (
    PaymentMethod
)
from backend.business_logic.exceptions import (
    PembayaranTidakValidError
)


class BankTransferPayment(PaymentMethod):

    @property
    def method_name(self) -> str:
        return "Bank Transfer"

    def validate(self, amount: Decimal) -> None:
        if not amount.is_finite() or amount <= 0:
            raise PembayaranTidakValidError(
                "Nominal transfer harus lebih dari nol."
            )
