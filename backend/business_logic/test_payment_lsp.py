from decimal import Decimal

from backend.business_logic.payment_methods.bank_transfer import (
    BankTransferPayment
)
from backend.business_logic.payment_methods.e_wallet import (
    EWalletPayment
)
from backend.business_logic.payment_methods.cash import (
    CashPayment
)


def test_payment_method(payment_method):
    amount = Decimal("100000")

    payment_method.validate(amount)

    print(
        f"{payment_method.method_name}: "
        f"Validasi berhasil untuk Rp{amount:,.0f}"
    )


if __name__ == "__main__":

    payment_methods = [
        BankTransferPayment(),
        EWalletPayment(),
        CashPayment()
    ]

    print("=== PENGUJIAN LSP ===")

    for method in payment_methods:
        test_payment_method(method)

    print("\nSeluruh implementasi memenuhi kontrak PaymentMethod.")
