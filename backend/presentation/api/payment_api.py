from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from decimal import Decimal

from backend.core.database import get_db
from backend.data_access.payment_repository import PaymentRepository
from backend.business_logic.payment_service import PaymentService

from backend.business_logic.payment_methods.bank_transfer import (
    BankTransferPayment
)
from backend.business_logic.payment_methods.e_wallet import (
    EWalletPayment
)

from backend.business_logic.payment_methods.cash import (
    CashPayment
)
router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)


class PaymentCreate(BaseModel):
    tagihan_id: int = Field(gt=0)
    metode: str
    jumlah: Decimal = Field(gt=0)


class PaymentVerification(BaseModel):
    admin_id: int = Field(gt=0)


def get_payment_service(db: Session = Depends(get_db)):
    repository = PaymentRepository(db)

    payment_methods = {
        "Bank Transfer": BankTransferPayment(),
        "E-Wallet": EWalletPayment(),
        "Tunai": CashPayment()
    }

    return PaymentService(
        payment_repository=repository,
        payment_methods=payment_methods
    )


@router.post("/")
def create_payment(
    data: PaymentCreate,
    service: PaymentService = Depends(get_payment_service)
):
    payment = service.create_payment(
        tagihan_id=data.tagihan_id,
        metode=data.metode,
        jumlah=data.jumlah
    )

    return {
        "success": True,
        "message": "Pembayaran berhasil diajukan.",
        "data": {
            "id": payment.id,
            "kode": payment.kode,
            "tagihan_id": payment.tagihan_id,
            "jumlah": str(payment.jumlah),
            "status": payment.status
        }
    }


@router.post("/{payment_id}/verify")
def verify_payment(
    payment_id: int,
    data: PaymentVerification,
    service: PaymentService = Depends(get_payment_service)
):
    payment = service.verify_payment(
        payment_id=payment_id,
        admin_id=data.admin_id
    )

    return {
        "success": True,
        "message": "Pembayaran berhasil diverifikasi.",
        "data": {
            "id": payment.id,
            "kode": payment.kode,
            "status": payment.status,
            "diverifikasi_oleh": payment.diverifikasi_oleh
        }
    }
