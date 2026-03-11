"""Lender Matching Platform API entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import applications, lenders, matching
from app.config import get_settings
from app.core.exceptions import AppException, NotFoundError, ValidationError

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield


app = FastAPI(
    title="Lender Matching Platform API",
    description="Loan underwriting and lender matching",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(applications.router, prefix="/api/v1")
app.include_router(matching.router, prefix="/api/v1")
app.include_router(lenders.router, prefix="/api/v1")


def _exception_body(exc: AppException) -> dict:
    return {"detail": exc.message, **exc.details}


@app.exception_handler(NotFoundError)
def _handle_not_found(_request, exc: NotFoundError):
    return JSONResponse(status_code=404, content=_exception_body(exc))


@app.exception_handler(ValidationError)
def _handle_validation(_request, exc: ValidationError):
    return JSONResponse(status_code=400, content=_exception_body(exc))


@app.exception_handler(AppException)
def _handle_app_exception(_request, exc: AppException):
    return JSONResponse(status_code=400, content=_exception_body(exc))


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
