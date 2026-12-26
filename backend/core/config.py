import os
from dotenv import load_dotenv

# Membaca file .env dari root proyek
load_dotenv()


class Settings:
    APP_NAME = os.getenv("APP_NAME", "OneKost")
    APP_ENV = os.getenv("APP_ENV", "development")
    APP_DEBUG = os.getenv("APP_DEBUG", "False").lower() == "true"

    DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
    DATABASE_PORT = os.getenv("DATABASE_PORT", "5432")
    DATABASE_NAME = os.getenv("DATABASE_NAME", "onekost_db")
    DATABASE_USER = os.getenv("DATABASE_USER", "postgres")
    DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "")

    @property
    def database_url(self):
        return (
            f"postgresql+psycopg://"
            f"{self.DATABASE_USER}:{self.DATABASE_PASSWORD}"
            f"@{self.DATABASE_HOST}:{self.DATABASE_PORT}"
            f"/{self.DATABASE_NAME}"
        )


settings = Settings()


if __name__ == "__main__":
    print("=== KONFIGURASI ONEKOST ===")
    print("Nama Aplikasi:", settings.APP_NAME)
    print("Environment:", settings.APP_ENV)
    print("Debug:", settings.APP_DEBUG)
    print("Database Host:", settings.DATABASE_HOST)
    print("Database Port:", settings.DATABASE_PORT)
    print("Database Name:", settings.DATABASE_NAME)
    print("Database User:", settings.DATABASE_USER)
    print("Database URL: berhasil dibentuk")
