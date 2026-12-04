from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from routes import analyze_router, generate_router

app = FastAPI(title="ScamAware API")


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


@app.get("/")
def health_check():
    return {"status": "ok", "message": "ScamAware backend is running"}


app.include_router(analyze_router)
app.include_router(generate_router)
