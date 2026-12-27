
from difflib import SequenceMatcher
from typing import Sequence

from backend.ai.interfaces.ai_evaluator_interface import IAIEvaluator
from backend.schemas.grading_summary import GradingSummary


class MockAIEvaluator(IAIEvaluator):
    """Evaluator pengaduan berdasarkan kata kunci dan similarity."""

    URGENCY_KEYWORDS = {
        "A": [
            "kebakaran",
            "korsleting",
            "ledakan",
            "kebocoran parah",
            "asap"
        ],
        "B": [
            "listrik mati",
            "air mati",
            "pipa bocor",
            "pintu rusak",
            "keamanan"
        ],
        "C": [
            "lampu",
            "keran rusak",
            "kipas rusak",
            "fasilitas rusak",
            "tidak bisa dinyalakan"
        ],
        "D": [
            "wifi lambat",
            "permintaan",
            "saran",
            "fasilitas tambahan"
        ]
    }

    def evaluate(
        self,
        complaint_text: str,
        previous_complaints: Sequence[str]
    ) -> GradingSummary:

        text = complaint_text.lower()

        grade = "D"
        matched_keyword = None

        # Menentukan grade berdasarkan kata kunci urgensi
        for category in ["A", "B", "C", "D"]:

            for keyword in self.URGENCY_KEYWORDS[category]:

                if keyword in text:
                    grade = category
                    matched_keyword = keyword
                    break

            if matched_keyword:
                break

        # Menghitung kemiripan dengan pengaduan sebelumnya
        similarity = 0.0

        for previous in previous_complaints:

            score = SequenceMatcher(
                None,
                text,
                previous.lower()
            ).ratio()

            similarity = max(similarity, score)

        # Membuat catatan hasil evaluasi
        if matched_keyword:
            note = (
                f"Grade {grade} ditentukan berdasarkan "
                f"kata kunci: {matched_keyword}."
            )
        else:
            note = "Tidak ditemukan kata kunci urgensi khusus."

        return GradingSummary(
            grade=grade,
            similarity_score=round(similarity, 4),
            catatan=note,
            dari_fallback=False
        )
