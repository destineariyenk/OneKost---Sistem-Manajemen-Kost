
from datetime import datetime

from backend.data_access.dashboard_repository import DashboardRepository


class DashboardService:
    """Mengelola data dan logika dashboard admin."""

    def __init__(self, repository: DashboardRepository):
        self.repository = repository

    def get_summary(self):
        return self.repository.get_summary()

    def get_monthly_payments(self, months: int = 6):
        if not isinstance(months, int) or isinstance(months, bool):
            raise ValueError("Jumlah bulan harus berupa bilangan bulat.")

        if months < 1 or months > 24:
            raise ValueError("Rentang grafik harus antara 1 sampai 24 bulan.")

        now = datetime.now()

        # Menghitung awal bulan berdasarkan rentang yang diminta
        month_index = now.year * 12 + now.month - 1
        start_index = month_index - months + 1

        start_year = start_index // 12
        start_month = start_index % 12 + 1

        start_date = datetime(
            start_year,
            start_month,
            1
        )

        return self.repository.get_monthly_payments(start_date)

    def get_recent_payments(self, limit: int = 10):
        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("Limit harus berupa bilangan bulat.")

        if limit < 1 or limit > 100:
            raise ValueError("Limit harus antara 1 sampai 100.")

        return self.repository.get_recent_payments(limit)
