
import pytest

from backend.ai.evaluators.failing_ai_evaluator import (
    FailingAIEvaluator
)

from backend.ai.evaluators.keyword_evaluator import (
    KeywordEvaluator
)

from backend.ai.resilient_evaluator import (
    ResilientEvaluator
)


def test_retry_and_fallback(monkeypatch, tmp_path):

    # Menghindari waktu tunggu 1 + 2 + 4 detik.
    monkeypatch.setattr(
        "backend.ai.resilient_evaluator.time.sleep",
        lambda seconds: None
    )

    primary = FailingAIEvaluator()
    fallback = KeywordEvaluator()

    evaluator = ResilientEvaluator(
        primary_evaluator=primary,
        fallback_evaluator=fallback
    )

    # Memisahkan log pengujian dari log aplikasi.
    evaluator.log_path = tmp_path / "test_ai_evaluator.json"

    complaint_text = (
        "Lampu kamar saya rusak dan tidak bisa dinyalakan."
    )

    result = evaluator.evaluate(
        complaint_text=complaint_text,
        previous_complaints=[]
    )

    # Memastikan evaluator utama mencoba 4 kali.
    assert primary.attempt_count == 4

    # Memastikan fallback berhasil digunakan.
    assert result.dari_fallback is True

    # Keyword lampu dan rusak termasuk kategori C.
    assert result.grade == "C"

    # Memastikan hasil evaluasi tersedia.
    assert result.similarity_score is not None
    assert result.catatan

    # Memastikan aktivitas tercatat.
    assert evaluator.log_path.exists()

    log_content = evaluator.log_path.read_text(
        encoding="utf-8"
    )

    assert "retry_attempt" in log_content
    assert "primary_failed" in log_content
    assert "fallback_success" in log_content


def test_primary_success(monkeypatch, tmp_path):

    from backend.ai.evaluators.mock_ai_evaluator import (
        MockAIEvaluator
    )

    evaluator = ResilientEvaluator(
        primary_evaluator=MockAIEvaluator(),
        fallback_evaluator=KeywordEvaluator()
    )

    evaluator.log_path = tmp_path / "test_primary.json"

    result = evaluator.evaluate(
        complaint_text="Lampu kamar rusak.",
        previous_complaints=[]
    )

    # Evaluator utama berhasil tanpa fallback.
    assert result.dari_fallback is False
    assert result.grade is not None

    log_content = evaluator.log_path.read_text(
        encoding="utf-8"
    )

    assert "primary_success" in log_content
