
from backend.business_logic.exceptions import (
    KamarTerisiError,
    TunggakanBelumLunasError,
    DataTidakDitemukanError
)


class RentalService:

    def __init__(self, rental_repository, room_repository):
        self.rental_repository = rental_repository
        self.room_repository = room_repository

    # BR-01: Kamar yang sedang terisi tidak dapat disewakan
    def create_rental(self, kamar_id, penghuni_id, tgl_masuk):

        room = self.room_repository.get_by_id(kamar_id)

        if room is None:
            raise DataTidakDitemukanError(
                f"Kamar dengan ID {kamar_id} tidak ditemukan."
            )

        active_rental = (
            self.rental_repository
            .get_active_rental_by_room(kamar_id)
        )

        if active_rental:
            raise KamarTerisiError(
                "Kamar tidak dapat disewakan karena masih terisi."
            )

        return self.rental_repository.create(
            kamar_id=kamar_id,
            penghuni_id=penghuni_id,
            tgl_masuk=tgl_masuk
        )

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

        return self.rental_repository.complete_checkout(rental)
