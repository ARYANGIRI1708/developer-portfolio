from contextlib import asynccontextmanager
import hashlib
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.routers import admin, contact, health, portfolio

settings = get_settings()
logger = logging.getLogger("uvicorn.error")


def _service_role_key_diagnostic(raw_key: str) -> str:
    """Return a safe, non-reversible startup diagnostic for SUPABASE_SERVICE_ROLE_KEY."""
    if not raw_key:
        return "[DIAG] SUPABASE_SERVICE_ROLE_KEY format=unknown len=0 sha256_12=none"
    if raw_key.count(".") == 2:
        fmt = "legacy JWT"
    elif raw_key.startswith("sb_secret_"):
        fmt = "sb_secret"
    else:
        fmt = "unknown"
    digest = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:12]
    return f"[DIAG] SUPABASE_SERVICE_ROLE_KEY format={fmt} len={len(raw_key)} sha256_12={digest}"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info(_service_role_key_diagnostic(get_settings().supabase_service_role_key))
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

# Register API routers
app.include_router(health.router)
app.include_router(portfolio.router)
app.include_router(contact.router)
app.include_router(admin.router)

# Serve compiled Vite frontend in production (Docker / Render)
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

if STATIC_DIR.exists():
    assets_dir = STATIC_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found.")

        static_root = STATIC_DIR.resolve()
        candidate = (STATIC_DIR / full_path).resolve()
        if candidate.is_file() and candidate.is_relative_to(static_root):
            return FileResponse(str(candidate))

        index_file = STATIC_DIR / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))

        raise HTTPException(status_code=404, detail="Frontend build not found.")
