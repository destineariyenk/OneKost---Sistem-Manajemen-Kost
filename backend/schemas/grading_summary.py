from pydantic import BaseModel, Field


class GradingSummary(BaseModel):
    grade: str = Field(
        description="Tingkat urgensi pengaduan: A, B, C, atau D."
    )

    similarity_score: float = Field(
        ge=0,
        le=1,
        description="Tingkat kemiripan dengan pengaduan sebelumnya."
    )

    catatan: str = Field(
        min_length=1,
        description="Alasan hasil evaluasi."
    )

    dari_fallback: bool = Field(
        default=False,
        description="Menandakan apakah hasil berasal dari evaluator cadangan."
    )