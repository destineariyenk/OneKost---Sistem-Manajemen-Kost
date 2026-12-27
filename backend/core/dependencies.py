
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import decode_access_token
from backend.models.user import User


# =====================================================
# 1. OAUTH2 CONFIGURATION
# =====================================================

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


# =====================================================
# 2. GET CURRENT USER
# =====================================================

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Memverifikasi JWT dan mengambil data User dari database.
    """

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Autentikasi gagal. Silakan login kembali.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = decode_access_token(token)

        subject = payload.get("sub")

        if not subject:
            raise credentials_exception

        try:
            user_id = int(subject)
        except (TypeError, ValueError):
            raise credentials_exception

    except ValueError:
        raise credentials_exception

    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if user is None:
        raise credentials_exception

    return user


# =====================================================
# 3. ADMIN AUTHORIZATION
# =====================================================

def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Hanya mengizinkan pengguna dengan role admin.
    """

    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak. Khusus administrator."
        )

    return current_user


# =====================================================
# 4. RESIDENT AUTHORIZATION
# =====================================================

def get_current_resident(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Hanya mengizinkan pengguna dengan role penghuni.
    """

    if current_user.role != "penghuni":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak. Khusus penghuni."
        )

    return current_user
