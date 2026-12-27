import json
import time

from datetime import datetime
from pathlib import Path

from backend.ai.interfaces.ai_evaluator_interface import IAIEvaluator
from backend.schemas.grading_summary import GradingSummary


class ResilientEvaluator:

    def __init__(
        self,
        primary_evaluator: IAIEvaluator,
        fallback_evaluator: IAIEvaluator
    ):
        self.primary_evaluator = primary_evaluator
        self.fallback_evaluator = fallback_evaluator

        self.retry_delays = [1, 2, 4]

        self.log_path = (
            Path(__file__).resolve().parents[2]
            / "logs"
            / "ai_evaluator.json"
        )

        self.log_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

    def write_log(self, event, **details):

        record = {
            "timestamp": datetime.now().isoformat(),
            "event": event,
            **details
        }

        with self.log_path.open(
            "a",
            encoding="utf-8"
        ) as file:

            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    def evaluate(self, complaint_text, previous_complaints):

        # Percobaan awal + maksimal tiga retry
        for attempt in range(4):

            try:

                result = self.primary_evaluator.evaluate(
                    complaint_text,
                    previous_complaints
                )

                self.write_log(
                    "primary_success",
                    attempt=attempt + 1,
                    grade=result.grade
                )

                return result.model_copy(
                    update={"dari_fallback": False}
                )

            except (TimeoutError, ConnectionError) as error:

                if attempt < 3:

                    delay = self.retry_delays[attempt]

                    self.write_log(
                        "retry_attempt",
                        attempt=attempt + 1,
                        delay_seconds=delay,
                        error=str(error)
                    )

                    time.sleep(delay)

                else:

                    self.write_log(
                        "primary_failed",
                        total_attempts=4,
                        error=str(error)
                    )

            except Exception as error:

                # Kesalahan non-transien tidak diulang.
                self.write_log(
                    "non_retryable_error",
                    error=str(error),
                    error_type=type(error).__name__
                )

                break

        # Menjalankan evaluator cadangan
        self.write_log("fallback_started")

        result = self.fallback_evaluator.evaluate(
            complaint_text,
            previous_complaints
        )

        result = result.model_copy(
            update={"dari_fallback": True}
        )

        self.write_log(
            "fallback_success",
            grade=result.grade
        )

        return result