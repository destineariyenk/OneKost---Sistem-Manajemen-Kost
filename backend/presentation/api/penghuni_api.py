
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from backend.core.security import hash_password

from backend.core.database import get_db
from backend.core.dependencies import get_current_admin

from backend.models.user import User
from backend.models.penghuni import Penghuni
from backend.models.sewa import Sewa


router = APIRouter(
    prefix="/penghuni",
    tags=["Data Penghuni"]
)


# =====================================================
# ADMIN - MENGAMBIL SELURUH DATA PENGHUNI
# =====================================================

@router.get("/")
def get_all_penghuni(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):

    penghuni_list = (
        db.query(Penghuni)
        .options(
            joinedload(Penghuni.user),
            joinedload(Penghuni.sewa).joinedload(Sewa.kamar)
        )
        .order_by(Penghuni.id.desc())
        .all()
    )

    result = []

    for penghuni in penghuni_list:

        active_rental = next(
            (
                rental
                for rental in penghuni.sewa
                if rental.aktif
            ),
            None
        )

        result.append({
            "id": penghuni.id,
            "user_id": penghuni.user_id,
            "nama": penghuni.nama,
            "email": penghuni.user.email,
            "no_hp": penghuni.no_hp,
            "role": penghuni.user.role,

            "penyewaan_aktif": (
                active_rental is not None
            ),

            "kamar": (
                {
                    "id": active_rental.kamar.id,
                    "nomor": active_rental.kamar.nomor,
                    "tipe": active_rental.kamar.tipe
                }
                if active_rental
                else None
            )
        })

    return {
        "success": True,
        "message": "Data penghuni berhasil diambil.",
        "total": len(result),
        "data": result
    }


# =====================================================
# ADMIN - DETAIL PENGHUNI
# =====================================================

@router.get("/{penghuni_id}")
def get_penghuni_detail(
    penghuni_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):

    penghuni = (
        db.query(Penghuni)
        .options(
            joinedload(Penghuni.user),
            joinedload(Penghuni.sewa).joinedload(Sewa.kamar)
        )
        .filter(Penghuni.id == penghuni_id)
        .first()
    )

    if penghuni is None:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404,
            detail="Data penghuni tidak ditemukan."
        )

    return {
        "success": True,
        "data": {
            "id": penghuni.id,
            "user_id": penghuni.user_id,
            "nama": penghuni.nama,
            "email": penghuni.user.email,
            "no_hp": penghuni.no_hp,

            "penyewaan": [
                {
                    "id": rental.id,
                    "kamar_id": rental.kamar_id,
                    "nomor_kamar": rental.kamar.nomor,
                    "tgl_masuk": rental.tgl_masuk.isoformat(),
                    "tgl_keluar": (
                        rental.tgl_keluar.isoformat()
                        if rental.tgl_keluar else None
                    ),
                    "aktif": rental.aktif
                }
                for rental in penghuni.sewa
            ]
        }
    }


# =====================================================
# ADMIN - TAMBAH PENGHUNI
# =====================================================

class PenghuniCreate(BaseModel):
    nama: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=5, max_length=255)
    no_hp: str = Field(min_length=8, max_length=20)
    password: str = Field(min_length=8, max_length=128)


class PenghuniUpdate(BaseModel):
    nama: str | None = Field(default=None, min_length=2, max_length=150)
    email: str | None = Field(default=None, min_length=5, max_length=255)
    no_hp: str | None = Field(default=None, min_length=8, max_length=20)
    password: str | None = Field(default=None, min_length=8, max_length=128)


@router.post("/")
def create_penghuni(data: PenghuniCreate, db: Session = Depends(get_db),
                    current_admin: User = Depends(get_current_admin)):
    email = data.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="Email sudah digunakan.")
    try:
        user = User(email=email, password_hash=hash_password(data.password), role="penghuni")
        db.add(user)
        db.flush()
        resident = Penghuni(user_id=user.id, nama=data.nama.strip(), no_hp=data.no_hp.strip())
        db.add(resident)
        db.commit()
        db.refresh(resident)
        return {"success": True, "message": "Penghuni berhasil ditambahkan.",
                "data": {"id": resident.id, "user_id": user.id, "nama": resident.nama, "email": user.email, "no_hp": resident.no_hp}}
    except Exception:
        db.rollback()
        raise


@router.put("/{penghuni_id}")
def update_penghuni(penghuni_id: int, data: PenghuniUpdate, db: Session = Depends(get_db),
                    current_admin: User = Depends(get_current_admin)):
    resident = db.query(Penghuni).options(joinedload(Penghuni.user)).filter(Penghuni.id == penghuni_id).first()
    if resident is None:
        raise HTTPException(status_code=404, detail="Penghuni tidak ditemukan.")
    values = data.model_dump(exclude_unset=True)
    if "email" in values and values["email"]:
        email = values["email"].strip().lower()
        duplicate = db.query(User).filter(User.email == email, User.id != resident.user_id).first()
        if duplicate:
            raise HTTPException(status_code=409, detail="Email sudah digunakan akun lain.")
        resident.user.email = email
    if values.get("nama") is not None:
        resident.nama = values["nama"].strip()
    if values.get("no_hp") is not None:
        resident.no_hp = values["no_hp"].strip()
    if values.get("password"):
        resident.user.password_hash = hash_password(values["password"])
    try:
        db.commit()
        db.refresh(resident)
        return {"success": True, "message": "Data penghuni berhasil diperbarui.",
                "data": {"id": resident.id, "nama": resident.nama, "email": resident.user.email, "no_hp": resident.no_hp}}
    except Exception:
        db.rollback()
        raise
