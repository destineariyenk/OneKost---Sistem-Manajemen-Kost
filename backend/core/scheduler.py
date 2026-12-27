
import logging
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from backend.core.database import SessionLocal
from backend.data_access.tagihan_repository import TagihanRepository
from backend.business_logic.tagihan_service import TagihanService


# =====================================================
# SCHEDULER CONFIGURATION
# =====================================================

TIMEZONE = ZoneInfo("Asia/Makassar")

logger = logging.getLogger("onekost.scheduler")

scheduler = BackgroundScheduler(
    timezone=TIMEZONE
)


# =====================================================
# PROCESS AUTOMATIC BILLING
# =====================================================

def process_monthly_bills():

    db = SessionLocal()

    try:
        repository = TagihanRepository(db)
        service = TagihanService(repository)

        rentals = repository.get_active_rentals()

        logger.info(
            "Memulai pemeriksaan tagihan. Total penyewaan aktif: %s",
            len(rentals)
        )

        success_count = 0
        failed_count = 0

        for rental in rentals:

            try:
                result = service.generate_bills_for_rental(
                    rental_id=rental.id,
                    commit=True
                )

                success_count += 1

                logger.info(
                    "Penyewaan ID %s: %s tagihan baru, %s tagihan sudah tersedia.",
                    rental.id,
                    result["created_count"],
                    result["existing_count"]
                )

            except Exception:
                failed_count += 1

                logger.exception(
                    "Gagal memproses tagihan penyewaan ID %s.",
                    rental.id
                )

        logger.info(
            "Pemeriksaan tagihan selesai. Berhasil: %s, Gagal: %s.",
            success_count,
            failed_count
        )

    except Exception:
        logger.exception(
            "Terjadi kesalahan pada scheduler tagihan."
        )

    finally:
        db.close()


# =====================================================
# START SCHEDULER
# =====================================================

def start_scheduler():

    if scheduler.running:
        return

    # Pemeriksaan setiap hari pukul 00.05 WITA.
    scheduler.add_job(
        process_monthly_bills,
        trigger=CronTrigger(
            hour=0,
            minute=5,
            timezone=TIMEZONE
        ),
        id="monthly_billing",
        name="Automatic Monthly Billing",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=3600
    )

    # Pemeriksaan saat aplikasi pertama kali dijalankan.
    scheduler.add_job(
        process_monthly_bills,
        trigger="date",
        id="startup_billing",
        name="Startup Billing Check",
        replace_existing=True
    )

    scheduler.start()

    logger.info(
        "OneKost scheduler aktif. Jadwal tagihan setiap hari pukul 00.05 WITA."
    )


# =====================================================
# STOP SCHEDULER
# =====================================================

def stop_scheduler():

    if scheduler.running:
        scheduler.shutdown(wait=False)

        logger.info(
            "OneKost scheduler dihentikan."
        )
