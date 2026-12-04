import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Load backend/.env before importing routes/services
load_dotenv(Path(__file__).resolve().parent / ".env")

from routes import analyze_router, batch_router, generate_router, render_router
from services.ocr_service import OCRUnavailableError
from services.renderers import MediaRenderError
from utils.validators import InputValidationError

app = FastAPI(title="ScamAware API")

_raw_origins = os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
)
_cors_origins = [
    origin.strip().rstrip("/")
    for origin in _raw_origins.split(",")
    if origin.strip() and origin.strip() != "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return clean, readable validation error details."""
    errors = []
    for err in exc.errors():
        loc = [str(part) for part in err.get("loc", []) if part != "body"]
        field = ".".join(loc) if loc else "request"
        errors.append(
            {
                "field": field,
                "message": err.get("msg", "Invalid input"),
            }
        )

    return JSONResponse(
        status_code=422,
        content={
            "status": "error",
            "message": "Invalid request input.",
            "errors": errors,
        },
    )


@app.exception_handler(InputValidationError)
async def input_validation_exception_handler(
    request: Request, exc: InputValidationError
) -> JSONResponse:
    """Return structured errors for invalid text, image, or URL inputs."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "message": exc.message,
        },
    )


@app.exception_handler(OCRUnavailableError)
async def ocr_unavailable_exception_handler(
    request: Request, exc: OCRUnavailableError
) -> JSONResponse:
    """Return 503 when Tesseract OCR is missing from the system."""
    return JSONResponse(
        status_code=503,
        content={
            "status": "error",
            "message": str(exc),
        },
    )


@app.exception_handler(MediaRenderError)
async def media_render_exception_handler(
    request: Request, exc: MediaRenderError
) -> JSONResponse:
    """Return 500/503 details when local visual or audio rendering fails."""
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": str(exc),
        },
    )


@app.get("/")
@app.get("/health")
def health_check():
    return {"status": "ok", "message": "ScamAware backend is running"}


app.include_router(analyze_router)
app.include_router(batch_router)
app.include_router(generate_router)
app.include_router(render_router)
