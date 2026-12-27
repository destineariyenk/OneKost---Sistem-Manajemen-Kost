
from decimal import Decimal

import pytest

from backend.business_logic.exceptions import (
    PembayaranTidakValidError
)

from backend.business_logic.payment_methods.bank_transfer import (
    BankTransferPayment
)

from backend.business_logic.payment_methods.e_wallet import (
    EWalletPayment
)

from backend.business_logic.payment_methods.cash import (
    CashPayment
)


@pytest.fixture(
    params=[
        BankTransferPayment(),
        EWalletPayment(),
        CashPayment()
    ],
    ids=[
        "bank-transfer",
        "e-wallet",
        "cash"
    ]
)
def payment_method(request):
    return request.param


def test_payment_method_valid(payment_method):

    amount = Decimal("100000")

    result = payment_method.validate(amount)

    assert result is None
    assert payment_method.method_name


def test_payment_method_rejects_zero(payment_method):

    with pytest.raises(PembayaranTidakValidError):
        payment_method.validate(Decimal("0"))


def test_payment_method_rejects_negative(payment_method):

    with pytest.raises(PembayaranTidakValidError):
        payment_method.validate(Decimal("-10000"))


def test_payment_method_rejects_infinity(payment_method):

    with pytest.raises(PembayaranTidakValidError):
        payment_method.validate(Decimal("Infinity"))
