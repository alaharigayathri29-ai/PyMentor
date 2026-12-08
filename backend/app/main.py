import threading
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from app.config import settings
from app.database import check_db_connection, engine
from app.models.models import Base
from app.routers import auth, assessment, learning_path, mentor, practice, progress, admin, workspace
from app.seed_data import seed


def _init_db_and_seed() -> None:
    """Run table creation, migrations, and idempotent seeding without blocking port binding."""
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"[STARTUP] Table creation notice: {e}")

    try:
        from app.migrate import migrate_database
        if settings.DATABASE_URL.startswith("sqlite:///"):
            db_path = settings.DATABASE_URL.replace("sqlite:///", "")
            migrate_database(db_path)
    except Exception as e:
        print(f"[STARTUP] Migration warning: {e}")

    try:
        seed()
    except Exception as e:
        print(f"[STARTUP] Seed warning: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start DB init/seed in a daemon thread so Render's port binding succeeds immediately
    init_thread = threading.Thread(target=_init_db_and_seed, daemon=True)
    init_thread.start()
    yield


app = FastAPI(
    title="AI Programming Mentor API",
    description="Full-stack API for the AI Programming Mentor platform.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


@app.exception_handler(OperationalError)
async def sqlalchemy_operational_error_handler(request: Request, exc: OperationalError):
    print(f"[DB ERROR] {request.url.path}: {exc}")
    return JSONResponse(
        status_code=503,
        content={
            "detail": (
                "Database temporarily unavailable. Please ensure your Supabase project is active "
                "(not paused) and DATABASE_URL uses the Supabase IPv4 Session Pooler."
            )
        },
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    print(f"[SQL ERROR] {request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "A database error occurred. Please retry in a moment."},
    )


# ── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        settings.FRONTEND_URL,
    ],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1|.*\.onrender\.com)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── No-Cache Middleware for Development & Fresh Asset Delivery ───────────────
@app.middleware("http")
async def add_cache_control_headers(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if (
        path.endswith((".html", ".css", ".js", ".json"))
        or path == "/"
        or path.startswith("/api/")
    ):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response


# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(assessment.router)
app.include_router(learning_path.router)
app.include_router(mentor.router)
app.include_router(practice.router)
app.include_router(progress.router)
app.include_router(admin.router)
app.include_router(workspace.router)


# ── Health ────────────────────────────────────────────────────────────────────
@app.get("/health", tags=["health"])
def health():
    return {"status": "healthy"}


@app.get("/api/health", tags=["health"])
def api_health():
    db_ok, db_detail = check_db_connection()
    return {
        "status": "healthy" if db_ok else "degraded",
        "database": "connected" if db_ok else f"error: {db_detail}",
        "backend": settings.get_database_backend_label(),
    }


# ── Frontend Static Files Mount ──────────────────────────────────────────────
class NoCacheStaticFiles(StaticFiles):
    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response


FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", NoCacheStaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
