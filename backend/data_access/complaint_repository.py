from sqlalchemy.orm import Session

from backend.models.pengaduan import Pengaduan


class ComplaintRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_previous_complaints(
        self,
        penghuni_id,
        limit=50
    ):

        complaints = (
            self.db.query(Pengaduan.isi)
            .filter(
                Pengaduan.penghuni_id == penghuni_id
            )
            .order_by(Pengaduan.dibuat_pada.desc())
            .limit(limit)
            .all()
        )

        return [row[0] for row in complaints]

    def create_complaint(
        self,
        penghuni_id,
        isi,
        grade,
        similarity_score,
        catatan,
        dari_fallback
    ):

        complaint = Pengaduan(
            penghuni_id=penghuni_id,
            isi=isi,
            grade=grade,
            similarity_score=similarity_score,
            catatan=catatan,
            dari_fallback=dari_fallback,
            status="menunggu"
        )

        self.db.add(complaint)
        self.db.commit()
        self.db.refresh(complaint)

        return complaint

    def get_complaints_by_resident(self, penghuni_id):

        return (
            self.db.query(Pengaduan)
            .filter(
                Pengaduan.penghuni_id == penghuni_id
            )
            .order_by(Pengaduan.dibuat_pada.desc())
            .all()
        )

    def get_all_complaints(self):

        return (
            self.db.query(Pengaduan)
            .order_by(Pengaduan.dibuat_pada.desc())
            .all()
        )