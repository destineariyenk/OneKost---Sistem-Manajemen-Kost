
from datetime import datetime

from sqlalchemy import func, distinct
from sqlalchemy.orm import Session

from backend.models.kamar import Kamar
from backend.models.penghuni import Penghuni
from backend.models.sewa import Sewa
from backend.models.tagihan import Tagihan
from backend.models.pembayaran import Pembayaran


class DashboardRepository:
    """Mengambil data statistik dashboard dari PostgreSQL."""

    def __init__(self, db: Session):
        self.db = db

    # 1. Ringkasan statistik dashboard
    def get_summary(self):

        now = datetime.now()

        # Awal bulan berjalan
        month_start = now.replace(
            day=1,
            hour=0,
            minute=0,
            second=0,
            microsecond=0
        )

        # Awal bulan berikutnya
        if month_start.month == 12:
            next_month = month_start.replace(
                year=month_start.year + 1,
                month=1
            )
        else:
            next_month = month_start.replace(
                month=month_start.month + 1
            )

        # Total kamar
        total_rooms = self.db.query(
            func.count(Kamar.id)
        ).scalar() or 0

        # Kamar yang memiliki penyewaan aktif
        occupied_rooms = self.db.query(
            func.count(distinct(Sewa.kamar_id))
        ).filter(
            Sewa.aktif.is_(True)
        ).scalar() or 0

        available_rooms = total_rooms - occupied_rooms

        # Total penghuni dengan penyewaan aktif
        active_residents = self.db.query(
            func.count(distinct(Sewa.penghuni_id))
        ).filter(
            Sewa.aktif.is_(True)
        ).scalar() or 0

        # Total pembayaran yang diverifikasi bulan ini
        monthly_revenue = self.db.query(
            func.coalesce(
                func.sum(Pembayaran.jumlah), 0
            )
        ).filter(
            Pembayaran.status == "terverifikasi",
            Pembayaran.diverifikasi_pada >= month_start,
            Pembayaran.diverifikasi_pada < next_month
        ).scalar()

        # Subquery total pembayaran terverifikasi per tagihan
        verified_payments = (
            self.db.query(
                Pembayaran.tagihan_id.label("tagihan_id"),
                func.sum(Pembayaran.jumlah).label("total_dibayar")
            )
            .filter(
                Pembayaran.status == "terverifikasi"
            )
            .group_by(Pembayaran.tagihan_id)
            .subquery()
        )

        # Menghitung sisa seluruh tagihan
        outstanding = self.db.query(
            func.coalesce(
                func.sum(
                    func.greatest(
                        Tagihan.jumlah -
                        func.coalesce(
                            verified_payments.c.total_dibayar, 0
                        ),
                        0
                    )
                ),
                0
            )
        ).outerjoin(
            verified_payments,
            Tagihan.id == verified_payments.c.tagihan_id
        ).scalar()

        return {
            "total_rooms": total_rooms,
            "occupied_rooms": occupied_rooms,
            "available_rooms": available_rooms,
            "active_residents": active_residents,
            "monthly_revenue": float(monthly_revenue),
            "total_outstanding": float(outstanding)
        }


    # 2. Grafik pembayaran bulanan
    def get_monthly_payments(self, start_date: datetime):

        now = datetime.now()

        # Batas akhir adalah awal bulan berikutnya
        if now.month == 12:
            end_date = datetime(now.year + 1, 1, 1)
        else:
            end_date = datetime(now.year, now.month + 1, 1)

        # Mengambil total pembayaran terverifikasi per bulan
        results = (
            self.db.query(
                func.date_trunc(
                    "month",
                    Pembayaran.diverifikasi_pada
                ).label("bulan"),
                func.sum(Pembayaran.jumlah).label("total")
            )
            .filter(
                Pembayaran.status == "terverifikasi",
                Pembayaran.diverifikasi_pada.isnot(None),
                Pembayaran.diverifikasi_pada >= start_date,
                Pembayaran.diverifikasi_pada < end_date
            )
            .group_by("bulan")
            .order_by("bulan")
            .all()
        )

        payment_map = {
            row.bulan.strftime("%Y-%m"): float(row.total)
            for row in results
        }

        # Membentuk seluruh periode bulan
        monthly_data = []

        year = start_date.year
        month = start_date.month

        while (year, month) <= (now.year, now.month):

            month_key = f"{year:04d}-{month:02d}"

            monthly_data.append({
                "month": month_key,
                "total": payment_map.get(month_key, 0.0)
            })

            if month == 12:
                year += 1
                month = 1
            else:
                month += 1

        return monthly_data


    # 3. Riwayat pembayaran terbaru
    def get_recent_payments(self, limit: int = 10):

        results = (
            self.db.query(
                Pembayaran.id,
                Pembayaran.kode,
                Pembayaran.metode,
                Pembayaran.jumlah,
                Pembayaran.status,
                Pembayaran.dibayar_pada,
                Pembayaran.diverifikasi_pada,
                Penghuni.nama.label("nama_penghuni"),
                Kamar.nomor.label("nomor_kamar")
            )
            .join(
                Tagihan,
                Pembayaran.tagihan_id == Tagihan.id
            )
            .join(
                Sewa,
                Tagihan.sewa_id == Sewa.id
            )
            .join(
                Penghuni,
                Sewa.penghuni_id == Penghuni.id
            )
            .join(
                Kamar,
                Sewa.kamar_id == Kamar.id
            )
            .order_by(Pembayaran.id.desc())
            .limit(limit)
            .all()
        )

        return [
            {
                "id": row.id,
                "kode": row.kode,
                "nama_penghuni": row.nama_penghuni,
                "nomor_kamar": row.nomor_kamar,
                "metode": row.metode,
                "jumlah": float(row.jumlah),
                "status": row.status,
                "dibayar_pada": (
                    row.dibayar_pada.isoformat()
                    if row.dibayar_pada else None
                ),
                "diverifikasi_pada": (
                    row.diverifikasi_pada.isoformat()
                    if row.diverifikasi_pada else None
                )
            }
            for row in results
        ]
