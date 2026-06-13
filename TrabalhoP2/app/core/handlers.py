from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app.services.exceptions import BusinessRuleError, NotFoundError


def _payload(error: str, message: str, details: object | None = None) -> dict:
    return {"error": error, "message": message, "details": details}


def _http_error_code(status_code: int) -> str:
    mapping = {
        status.HTTP_400_BAD_REQUEST: "BAD_REQUEST",
        status.HTTP_401_UNAUTHORIZED: "UNAUTHORIZED",
        status.HTTP_403_FORBIDDEN: "FORBIDDEN",
        status.HTTP_404_NOT_FOUND: "NOT_FOUND",
        status.HTTP_409_CONFLICT: "CONFLICT",
        422: "VALIDATION_ERROR",
    }
    return mapping.get(status_code, f"HTTP_{status_code}")


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(BusinessRuleError)
    async def business_rule_error_handler(request: Request, exc: BusinessRuleError):
        status_code = getattr(exc, "status_code", status.HTTP_400_BAD_REQUEST)
        return JSONResponse(
            status_code=status_code,
            content=_payload(
                getattr(exc, "error_code", "BUSINESS_RULE_ERROR"),
                exc.message,
                getattr(exc, "details", None),
            ),
        )

    @app.exception_handler(NotFoundError)
    async def not_found_error_handler(request: Request, exc: NotFoundError):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=_payload(exc.error_code, exc.message, exc.details),
        )

    @app.exception_handler(RequestValidationError)
    async def request_validation_error_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content=_payload("VALIDATION_ERROR", "Dados inválidos", exc.errors()),
        )

    @app.exception_handler(ValidationError)
    async def pydantic_validation_error_handler(request: Request, exc: ValidationError):
        return JSONResponse(
            status_code=422,
            content=_payload("VALIDATION_ERROR", "Dados inválidos", exc.errors()),
        )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        if isinstance(exc.detail, dict) and {"error", "message"}.issubset(exc.detail):
            content = exc.detail
        elif isinstance(exc.detail, str):
            content = _payload(_http_error_code(exc.status_code), exc.detail, None)
        else:
            content = _payload(_http_error_code(exc.status_code), "Erro HTTP", exc.detail)
        return JSONResponse(status_code=exc.status_code, content=content)

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=_payload(
                "INTEGRITY_ERROR",
                "Violação de integridade no banco de dados",
                str(exc.orig) if exc.orig else None,
            ),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_payload("INTERNAL_SERVER_ERROR", "Erro interno do servidor", None),
        )