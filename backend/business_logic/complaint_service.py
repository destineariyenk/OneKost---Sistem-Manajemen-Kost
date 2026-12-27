from backend.data_access.complaint_repository import (
    ComplaintRepository
)

from backend.ai.resilient_evaluator import ResilientEvaluator


class ComplaintService:

    def __init__(
        self,
        repository: ComplaintRepository,
        evaluator: ResilientEvaluator
    ):
        self.repository = repository
        self.evaluator = evaluator

    def create_complaint(self, penghuni_id, isi):

        if not isi or not isi.strip():
            raise ValueError(
                "Isi pengaduan tidak boleh kosong."
            )

        previous_complaints = (
            self.repository.get_previous_complaints(
                penghuni_id
            )
        )

        result = self.evaluator.evaluate(
            isi,
            previous_complaints
        )

        if result.grade not in ["A", "B", "C", "D"]:
            raise ValueError(
                "Grade hasil evaluasi tidak valid."
            )

        if not 0 <= result.similarity_score <= 1:
            raise ValueError(
                "Similarity score tidak valid."
            )

        return self.repository.create_complaint(
            penghuni_id=penghuni_id,
            isi=isi.strip(),
            grade=result.grade,
            similarity_score=result.similarity_score,
            catatan=result.catatan,
            dari_fallback=result.dari_fallback
        )

    def get_resident_complaints(self, penghuni_id):
        return self.repository.get_complaints_by_resident(
            penghuni_id
        )

    def get_all_complaints(self):
        return self.repository.get_all_complaints()