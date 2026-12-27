from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from sqlalchemy.exc import SQLAlchemyError

from backend.business_logic.exceptions import (
    BusinessRuleError,
    DataTidakDitemukanError,
    AksesDitolakError
)


def register_exception_handlers(app: FastAPI):

    # Data tidak ditemukan
    @app.exception_handler(DataTidakDitemukanError)
    async def not_found_handler(
        request: Request, exc: DataTidakDitemukanError
    ):
        return JSONResponse(
            status_code=404,
            content={
                "success": False,
                "error": "DATA_NOT_FOUND",
                "message": str(exc)
            }
        )

    # Akses ditolak
    @app.exception_handler(AksesDitolakError)
    async def forbidden_handler(
        request: Request, exc: AksesDitolakError
    ):
        return JSONResponse(
            status_code=403,
            content={
                "success": False,
                "error": "FORBIDDEN",
                "message": str(exc)
            }
        )

    # Pelanggaran aturan bisnis
    @app.exception_handler(BusinessRuleError)
    async def business_error_handler(
        request: Request, exc: BusinessRuleError
    ):
        return JSONResponse(
            status_code=409,
            content={
                "success": False,
                "error": "BUSINESS_RULE_VIOLATION",
                "message": str(exc)
            }
        )

    # Validasi input dari request
    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, exc: RequestValidationError
    ):
        return JSONResponse(
            status_code=422,
            content=jsonable_encoder({
                "success": False,
                "error": "VALIDATION_ERROR",
                "message": "Data yang dikirim tidak valid.",
                "details": exc.errors()
            })
        )

    # Kesalahan database
    @app.exception_handler(SQLAlchemyError)
    async def database_error_handler(
        request: Request, exc: SQLAlchemyError
    ):
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": "DATABASE_ERROR",
                "message": "Terjadi kesalahan pada database."
            }
        )

    # Kesalahan sistem lainnya
    @app.exception_handler(Exception)
    async def general_error_handler(
        request: Request, exc: Exception
    ):
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": "INTERNAL_SERVER_ERROR",
                "message": "Terjadi kesalahan internal pada sistem."
            }
        )
