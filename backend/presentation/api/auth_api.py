
from fastapi import APIRouter, Depends, HTTPException, status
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
