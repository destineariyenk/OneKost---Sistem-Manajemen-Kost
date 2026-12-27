from abc import ABC, abstractmethod
from typing import Sequence

from backend.schemas.grading_summary import GradingSummary


class IAIEvaluator(ABC):

    @abstractmethod
    def evaluate(
        self,
        complaint_text: str,
        previous_complaints: Sequence[str]
    ) -> GradingSummary:
        pass