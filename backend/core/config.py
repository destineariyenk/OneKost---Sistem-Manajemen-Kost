
import os
from dotenv import load_dotenv

# Membaca konfigurasi dari .env
load_dotenv()


class Settings:
    APP_NAME = os.getenv("APP_NAME", "OneKost")
    APP_ENV = os.getenv("APP_ENV", "development")
    APP_DEBUG = os.getenv("APP_DEBUG", "False").lower() == "true"

    # Database
    DATABASE_URL = os.getenv("DATABASE_URL")
    DATABASE_NAME = os.getenv("DATABASE_NAME", "onekost_db")

    # JWT Security
    SECRET_KEY = os.getenv("SECRET_KEY")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")

    ACCESS_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )

    @property
    def database_url(self):
        if not self.DATABASE_URL:
            raise ValueError(
                "DATABASE_URL belum dikonfigurasi di file .env"
            )

        return self.DATABASE_URL


settings = Settings()


if __name__ == "__main__":
    print("=== KONFIGURASI ONEKOST ===")
    print("Nama Aplikasi:", settings.APP_NAME)
    print("Environment:", settings.APP_ENV)
    print("Debug:", settings.APP_DEBUG)
    print("Database Name:", settings.DATABASE_NAME)
    print("DATABASE_URL tersedia:", bool(settings.DATABASE_URL))
    print("SECRET_KEY tersedia:", bool(settings.SECRET_KEY))
    print("ALGORITHM:", settings.ALGORITHM)
    print(
        "Token Expiration:",
        settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
