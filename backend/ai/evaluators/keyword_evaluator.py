from typing import Sequence

from backend.ai.interfaces.ai_evaluator_interface import IAIEvaluator
from backend.ai.evaluators.mock_ai_evaluator import MockAIEvaluator
from backend.schemas.grading_summary import GradingSummary


class KeywordEvaluator(IAIEvaluator):

    def __init__(self):
        self.keyword_rules = {
            "A": ["kebakaran", "korsleting", "asap", "ledakan"],
            "B": ["listrik mati", "air mati", "bocor", "keamanan"],
            "C": ["lampu", "keran", "kipas", "rusak"],
            "D": ["wifi", "saran", "permintaan", "tambahan"]
        }

    def evaluate(
        self,
        complaint_text: str,
        previous_complaints: Sequence[str]
    ) -> GradingSummary:

        text = complaint_text.lower()

        grade = "D"
        matched = []

        for category in ["A", "B", "C", "D"]:

            matched = [
                keyword
                for keyword in self.keyword_rules[category]
                if keyword in text
            ]

            if matched:
                grade = category
                break

        # Gunakan pengukuran similarity yang sama agar
        # kedua evaluator menghasilkan skala yang konsisten.
        similarity = MockAIEvaluator().evaluate(
            complaint_text,
            previous_complaints
        ).similarity_score

        return GradingSummary(
            grade=grade,
            similarity_score=similarity,
            catatan=(
                f"Evaluasi cadangan menggunakan keyword: "
                f"{', '.join(matched)}."
                if matched
                else "Tidak ditemukan keyword khusus; "
                     "menggunakan kategori default D."
            ),
            dari_fallback=True
        )