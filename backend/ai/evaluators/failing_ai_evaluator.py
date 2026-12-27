
from typing import Sequence

from backend.ai.interfaces.ai_evaluator_interface import IAIEvaluator
from backend.schemas.grading_summary import GradingSummary


class FailingAIEvaluator(IAIEvaluator):
    """
    Evaluator khusus pengujian.
    Sengaja menghasilkan TimeoutError untuk
    menguji mekanisme retry dan fallback.
    """

    def __init__(self):
        self.attempt_count = 0

    def evaluate(
        self,
        complaint_text: str,
        previous_complaints: Sequence[str]
    ) -> GradingSummary:

        self.attempt_count += 1

        print(
            f"[TEST] Percobaan evaluator utama "
            f"ke-{self.attempt_count}"
        )

        raise TimeoutError(
            "Simulasi kegagalan koneksi evaluator AI."
        )
