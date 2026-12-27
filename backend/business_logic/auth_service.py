
from backend.core.security import (
    verify_password,
    create_access_token
)


class AuthService:
    """Menangani proses autentikasi pengguna."""

    def __init__(self, repository):
        self.repository = repository

    def login(self, email: str, password: str):

        # Mencari akun berdasarkan email
        user = self.repository.get_by_email(email)

        # Pesan dibuat sama agar tidak membocorkan
        # apakah email terdaftar atau tidak.
        if user is None:
            return None

        # Memverifikasi password
        if not verify_password(
            password,
            user.password_hash
        ):
            return None

        # Validasi role yang diizinkan
        if user.role not in ("admin", "penghuni"):
            return None

        # Membuat JWT
        access_token = create_access_token(
            user_id=user.id
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role
            }
        }
