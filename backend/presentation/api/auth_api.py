
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.dependencies import get_current_user
from backend.data_access.auth_repository import AuthRepository
from backend.business_logic.auth_service import AuthService
from backend.models.user import User


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


def get_auth_service(db: Session = Depends(get_db)):
    repository = AuthRepository(db)
    return AuthService(repository)


# =====================================================
# LOGIN
# =====================================================

@router.post("/login")
def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    service: AuthService = Depends(get_auth_service)
):
    # OAuth2 menggunakan field username.
    # Pada OneKost, field tersebut diisi dengan email.

    result = service.login(
        email=form_data.username,
        password=form_data.password
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau password salah.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # HttpOnly cookie digunakan oleh halaman SSR; JWT response tetap dipertahankan
    # agar kompatibel dengan API client dan mekanisme CSR yang sudah ada.
    response.set_cookie(
        key="onekost_access_token",
        value=result["access_token"],
        httponly=True,
        secure=False,  # aktifkan True saat deployment HTTPS
        samesite="lax",
        max_age=1800,
        path="/"
    )
    return {
        "success": True,
        "message": "Login berhasil.",
        **result
    }


# =====================================================
# CURRENT USER
# =====================================================

@router.get("/me")
def get_me(
    current_user: User = Depends(get_current_user)
):
    return {
        "success": True,
        "message": "Identitas pengguna berhasil diambil.",
        "data": {
            "id": current_user.id,
            "email": current_user.email,
            "role": current_user.role
        }
    }


@router.post("/logout")
def logout(response: Response):
    """Menghapus cookie autentikasi yang dipakai untuk SSR."""
    response.delete_cookie(
        key="onekost_access_token",
        path="/",
        httponly=True,
        samesite="lax"
    )
    return {"success": True, "message": "Logout berhasil."}
