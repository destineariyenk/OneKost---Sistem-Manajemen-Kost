
from datetime import date

from backend.business_logic.exceptions import (
    KamarTerisiError,
    TunggakanBelumLunasError,
    DataTidakDitemukanError
)


class RentalService:

    def __init__(
        self,
        rental_repository,
        room_repository,
        tagihan_service
    ):
        self.rental_repository = rental_repository
        self.room_repository = room_repository
        self.tagihan_service = tagihan_service

    # BR-01: Kamar yang sedang terisi tidak dapat disewakan
    # BR-03: Tagihan pertama dibuat otomatis
    def create_rental(self, kamar_id, penghuni_id, tgl_masuk):

        room = self.room_repository.get_by_id(kamar_id)

        if room is None:
            raise DataTidakDitemukanError(
                f"Kamar dengan ID {kamar_id} tidak ditemukan."
            )

        resident_rental = (
            self.rental_repository
            .get_active_rental_by_resident(penghuni_id)
        )

        if resident_rental:
            raise KamarTerisiError(
                "Penghuni masih memiliki penyewaan aktif."
            )

        active_rental = (
            self.rental_repository
            .get_active_rental_by_room(kamar_id)
        )

        if active_rental:
            raise KamarTerisiError(
                "Kamar tidak dapat disewakan karena masih terisi."
            )

        try:
            rental = self.rental_repository.create(
                kamar_id=kamar_id,
                penghuni_id=penghuni_id,
                tgl_masuk=tgl_masuk
            )

            # Sinkronkan kolom status kamar dengan penyewaan aktif.
            room.status = "terisi"

            # Membuat tagihan untuk periode yang sudah dimulai.
            # Jika tanggal masuk masih di masa depan,
            # tagihan akan dibuat oleh scheduler saat tanggalnya tiba.
            self.tagihan_service.generate_bills_for_rental(
                rental_id=rental.id,
                today=date.today(),
                commit=False
            )

            self.rental_repository.commit()
            return rental

        except Exception:
            self.rental_repository.rollback()
            raise

    # BR-02: Penghuni dengan tunggakan tidak dapat checkout
    def checkout_resident(self, penghuni_id):

        rental = (
            self.rental_repository
            .get_active_rental_by_resident(penghuni_id)
        )

        if rental is None:
            raise DataTidakDitemukanError(
                "Penghuni tidak memiliki penyewaan aktif."
            )

        outstanding = (
            self.rental_repository
            .get_total_outstanding(rental.id)
        )

        if outstanding > 0:
            raise TunggakanBelumLunasError(
                f"Penghuni masih memiliki tunggakan "
                f"sebesar Rp{outstanding:,.2f}."
            )

        try:
            rental = self.rental_repository.complete_checkout(
                rental
            )

            # Kamar kembali tersedia setelah checkout berhasil.
            rental.kamar.status = "tersedia"

            self.rental_repository.commit()

            return rental

        except Exception:
            self.rental_repository.rollback()
            raise

    def update_rental(
        self,
        rental_id,
        kamar_id=None,
        penghuni_id=None,
        tgl_masuk=None
    ):
        repo = self.rental_repository
        rental = repo.get_by_id(rental_id)

        if rental is None:
            raise DataTidakDitemukanError(
                f"Penyewaan ID {rental_id} tidak ditemukan."
            )

        if not rental.aktif:
            raise DataTidakDitemukanError(
                "Penyewaan yang sudah checkout tidak dapat diedit."
            )

        new_room_id = kamar_id if kamar_id is not None else rental.kamar_id
        new_resident_id = penghuni_id if penghuni_id is not None else rental.penghuni_id
        new_start_date = tgl_masuk if tgl_masuk is not None else rental.tgl_masuk

        room = self.room_repository.get_by_id(new_room_id)
        if room is None:
            raise DataTidakDitemukanError(
                f"Kamar dengan ID {new_room_id} tidak ditemukan."
            )

        if not repo.resident_exists(new_resident_id):
            raise DataTidakDitemukanError(
                f"Penghuni dengan ID {new_resident_id} tidak ditemukan."
            )

        changed_financial_identity = (
            new_room_id != rental.kamar_id
            or new_resident_id != rental.penghuni_id
            or new_start_date != rental.tgl_masuk
        )

        if changed_financial_identity and repo.has_financial_history(rental.id):
            raise KamarTerisiError(
                "Penyewaan tidak dapat mengubah kamar, penghuni, atau tanggal masuk "
                "karena tagihan sudah terbentuk. Buat penyewaan baru setelah "
                "menyelesaikan proses checkout yang sesuai."
            )

        resident_rental = repo.get_active_rental_by_resident(new_resident_id)
        if resident_rental and resident_rental.id != rental.id:
            raise KamarTerisiError(
                "Penghuni sudah memiliki penyewaan aktif."
            )

        room_rental = repo.get_active_rental_by_room(new_room_id)
        if room_rental and room_rental.id != rental.id:
            raise KamarTerisiError(
                "Kamar yang dipilih sudah memiliki penyewaan aktif."
            )

        old_room = rental.kamar

        try:
            rental.kamar_id = new_room_id
            rental.penghuni_id = new_resident_id
            rental.tgl_masuk = new_start_date

            if old_room.id != room.id:
                old_room.status = "tersedia"
                room.status = "terisi"

            repo.commit()
            return rental
        except Exception:
            repo.rollback()
            raise

