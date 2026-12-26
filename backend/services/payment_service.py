from abc import ABC, abstractmethod

# ISP: Interface khusus pemrosesan pembayaran
class PaymentProcessor(ABC):

    @abstractmethod
    def process_payment(self, amount):
        pass

# ISP: Interface khusus verifikasi pembayaran
class PaymentVerifier(ABC):

    @abstractmethod
    def verify_payment(self, transaction_id):
        pass

# Implementasi pembayaran transfer bank
class BankTransferProcessor(PaymentProcessor):

    def process_payment(self, amount):
        return {
            "method": "Bank Transfer",
            "amount": amount,
            "status": "PENDING"
        }

# Implementasi pembayaran e-wallet
class EWalletProcessor(PaymentProcessor):

    def process_payment(self, amount):
        return {
            "method": "E-Wallet",
            "amount": amount,
            "status": "PENDING"
        }

# Implementasi verifikasi pembayaran
class ManualPaymentVerifier(PaymentVerifier):

    def verify_payment(self, transaction_id):
        return {
            "transaction_id": transaction_id,
            "status": "VERIFIED"
        }

# DIP: Service bergantung pada abstraksi
class PaymentService:

    def __init__(self, processor: PaymentProcessor):
        self.processor = processor

    def make_payment(self, amount):
        if amount <= 0:
            raise ValueError("Pembayaran harus lebih dari nol.")

        return self.processor.process_payment(amount)

class PaymentVerificationService:

    def __init__(self, verifier: PaymentVerifier):
        self.verifier = verifier

    def verify(self, transaction_id):
        return self.verifier.verify_payment(transaction_id)

# PENGUJIAN MODUL 3
if __name__ == "__main__":

    # Pengujian ISP dan DIP: Transfer Bank
    bank_processor = BankTransferProcessor()
    bank_service = PaymentService(bank_processor)

    bank_result = bank_service.make_payment(1000000)

    # Pengujian ISP dan DIP: E-Wallet
    ewallet_processor = EWalletProcessor()
    ewallet_service = PaymentService(ewallet_processor)

    ewallet_result = ewallet_service.make_payment(500000)

    # Pengujian verifikasi
    verifier = ManualPaymentVerifier()
    verification_service = PaymentVerificationService(verifier)

    verification_result = verification_service.verify("TRX001")

    print("=== PENGUJIAN PEMBAYARAN ===")
    print(bank_result)
    print(ewallet_result)

    print("\n=== PENGUJIAN VERIFIKASI ===")
    print(verification_result)
