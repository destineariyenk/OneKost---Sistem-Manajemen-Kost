
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from backend.core.config import settings


# =====================================================
# 1. PASSWORD HASHING
# =====================================================

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Mengubah password menjadi hash menggunakan Argon2.
    Password asli tidak disimpan di database.
    """
    if not password:
        raise ValueError("Password tidak boleh kosong.")

    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """
    Memeriksa password yang dimasukkan dengan hash database.
    """
    if not plain_password or not hashed_password:
        return False

    return password_hash.verify(
        plain_password,
        hashed_password
    )


# =====================================================
# 2. JWT CONFIGURATION
# =====================================================

def get_secret_key() -> str:
    secret = settings.SECRET_KEY

    if not secret:
        raise RuntimeError(
            "SECRET_KEY belum dikonfigurasi di file .env"
        )

    return secret


# =====================================================
# 3. CREATE ACCESS TOKEN
# =====================================================

def create_access_token(
    user_id: int,
    expires_delta: timedelta | None = None
) -> str:
    """
    Membuat JWT access token.
    Subject berisi ID pengguna.
    """

    now = datetime.now(timezone.utc)

    if expires_delta is None:
        expires_delta = timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    expire = now + expires_delta

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expire
    }

    token = jwt.encode(
        payload,
        get_secret_key(),
        algorithm=settings.ALGORITHM
    )

    return token


# =====================================================
# 4. VERIFY ACCESS TOKEN
# =====================================================

def decode_access_token(token: str) -> dict:
    """
    Memverifikasi signature dan masa berlaku JWT.
    """

    try:
        payload = jwt.decode(
            token,
            get_secret_key(),
            algorithms=[settings.ALGORITHM],
            options={
                "require": ["sub", "iat", "exp"]
            }
        )

        return payload

    except jwt.ExpiredSignatureError:
        raise ValueError("Token sudah kedaluwarsa.")

    except jwt.InvalidTokenError:
        raise ValueError("Token tidak valid.")
