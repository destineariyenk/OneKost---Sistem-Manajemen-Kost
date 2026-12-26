from abc import ABC, abstractmethod
from decimal import Decimal

class PaymentMethod(ABC):
    """Kontrak untuk seluruh metode pembayaran."""

    @property
    @abstractmethod
    def method_name(self) -> str:
        pass

    @abstractmethod
    def validate(self, amount: Decimal) -> None:
        """Memvalidasi nominal berdasarkan metode pembayaran."""
        pass
