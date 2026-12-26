from decimal import Decimal

from backend.business_logic.interfaces.payment_method_interface import (
    PaymentMethod
)

from backend.business_logic.exceptions import (
    PembayaranTidakValidError
)


class CashPayment(PaymentMethod):

    @property
    def method_name(self) -> str:
        return "Tunai"

    def validate(self, amount: Decimal) -> None:
        if not amount.is_finite() or amount <= 0:
            raise PembayaranTidakValidError(
                "Nominal pembayaran tunai harus lebih dari nol."
            )
