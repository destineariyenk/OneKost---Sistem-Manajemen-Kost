
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload

from backend.core.database import get_db
from backend.core.dependencies import (
    get_current_admin,
    get_current_resident
)

from backend.models.user import User
from backend.models.penghuni import Penghuni
from backend.models.pengaduan import Pengaduan

from backend.data_access.complaint_repository import (
    ComplaintRepository
)

from backend.business_logic.complaint_service import (
    ComplaintService
)

from backend.ai.resilient_evaluator import ResilientEvaluator
from backend.ai.evaluators.mock_ai_evaluator import MockAIEvaluator
from backend.ai.evaluators.keyword_evaluator import KeywordEvaluator


router = APIRouter(
    prefix="/complaints",
    tags=["Complaints"]
)


# =====================================================
# REQUEST SCHEMAS
# =====================================================

class ComplaintCreate(BaseModel):
    isi: str = Field(min_length=5, max_length=5000)


class ComplaintStatusUpdate(BaseModel):
    status: str


# =====================================================
# SERVICE
# =====================================================

def get_complaint_service(
    db: Session = Depends(get_db)
):

    repository = ComplaintRepository(db)

    evaluator = ResilientEvaluator(
        primary_evaluator=MockAIEvaluator(),
        fallback_evaluator=KeywordEvaluator()
    )

    return ComplaintService(
        repository=repository,
        evaluator=evaluator
    )


# =====================================================
# SERIALIZER
# =====================================================

def serialize_complaint(complaint):

    resident = complaint.penghuni

    return {
        "id": complaint.id,
        "penghuni_id": complaint.penghuni_id,

        "penghuni": {
            "id": resident.id,
            "nama": resident.nama,
            "email": resident.user.email,
            "no_hp": resident.no_hp
        },

        "isi": complaint.isi,
        "status": complaint.status,
        "grade": complaint.grade,

        "similarity_score": (
            float(complaint.similarity_score)
            if complaint.similarity_score is not None
            else None
        ),

        "catatan": complaint.catatan,
        "dari_fallback": complaint.dari_fallback,

        "dibuat_pada": (
            complaint.dibuat_pada.isoformat()
            if complaint.dibuat_pada else None
        )
    }


# =====================================================
# PENGHUNI - MENGIRIM PENGADUAN
# =====================================================

@router.post("/", status_code=201)
def create_complaint(
    data: ComplaintCreate,
    service: ComplaintService = Depends(get_complaint_service),
    current_user: User = Depends(get_current_resident)
):

    resident = current_user.penghuni

    if resident is None:
        raise HTTPException(
            status_code=404,
            detail="Profil penghuni belum ditemukan."
        )

    try:

        complaint = service.create_complaint(
            penghuni_id=resident.id,
            isi=data.isi
        )

        return {
            "success": True,
            "message": "Pengaduan berhasil dikirim dan dievaluasi.",
            "data": {
                "id": complaint.id,
                "penghuni_id": complaint.penghuni_id,
                "isi": complaint.isi,
                "status": complaint.status,
                "grade": complaint.grade,
                "similarity_score": (
                    float(complaint.similarity_score)
                    if complaint.similarity_score is not None
                    else None
                ),
                "catatan": complaint.catatan,
                "dari_fallback": complaint.dari_fallback,
                "dibuat_pada": complaint.dibuat_pada.isoformat()
            }
        }

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


# =====================================================
# PENGHUNI - MELIHAT PENGADUAN SENDIRI
# =====================================================

@router.get("/mine")
def get_my_complaints(
    service: ComplaintService = Depends(get_complaint_service),
    current_user: User = Depends(get_current_resident)
):

    resident = current_user.penghuni

    if resident is None:
        raise HTTPException(
            status_code=404,
            detail="Profil penghuni belum ditemukan."
        )

    complaints = service.get_resident_complaints(
        resident.id
    )

    return {
        "success": True,
        "data": [
            serialize_complaint(item)
            for item in complaints
        ]
    }


# =====================================================
# ADMIN - MELIHAT SELURUH PENGADUAN
# =====================================================

@router.get("/")
def get_all_complaints(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):

    complaints = (
        db.query(Pengaduan)
        .options(
            joinedload(Pengaduan.penghuni)
            .joinedload(Penghuni.user)
        )
        .order_by(Pengaduan.dibuat_pada.desc())
        .all()
    )

    return {
        "success": True,
        "message": "Data pengaduan berhasil diambil.",
        "total": len(complaints),
        "data": [
            serialize_complaint(item)
            for item in complaints
        ]
    }


# =====================================================
# ADMIN - MENGUBAH STATUS PENGADUAN
# =====================================================

@router.patch("/{complaint_id}/status")
def update_complaint_status(
    complaint_id: int,
    data: ComplaintStatusUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):

    allowed_statuses = {
        "menunggu",
        "diproses",
        "selesai"
    }

    new_status = data.status.lower().strip()

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=422,
            detail="Status pengaduan tidak valid."
        )

    complaint = (
        db.query(Pengaduan)
        .filter(Pengaduan.id == complaint_id)
        .first()
    )

    if complaint is None:
        raise HTTPException(
            status_code=404,
            detail="Pengaduan tidak ditemukan."
        )

    complaint.status = new_status

    db.commit()
    db.refresh(complaint)

    return {
        "success": True,
        "message": "Status pengaduan berhasil diperbarui.",
        "data": {
            "id": complaint.id,
            "status": complaint.status
        }
    }
