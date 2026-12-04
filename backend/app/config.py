from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from pathlib import Path
import os

BACKEND_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SQLITE_PATH = (BACKEND_DIR / "ai_mentor.db").as_posix()


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = f"sqlite:///{DEFAULT_SQLITE_PATH}"

    # Security
    SECRET_KEY: str = "dev-secret-key-please-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # AI Provider
    AI_PROVIDER: str = "mock"  # mock | openai | gemini
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-3.5-flash"

    # Admin
    ADMIN_EMAIL: str = "admin@example.com"
    ADMIN_PASSWORD: str = "admin123"

    # CORS
    FRONTEND_URL: str = "*"

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def get_database_url(self) -> str:
        # Clean whitespace and accidental surrounding quotes from Render/env inputs
        url = (self.DATABASE_URL or "").strip().strip('"').strip("'")
        # Convert legacy postgres:// to postgresql:// (Render PostgreSQL standard)
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        # If relative sqlite path in .env, resolve to BACKEND_DIR
        elif url.startswith("sqlite:///./"):
            rel_file = url.replace("sqlite:///./", "")
            return f"sqlite:///{(BACKEND_DIR / rel_file).as_posix()}"

        # Ensure SSL for remote Supabase PostgreSQL connections
        if ("supabase.co" in url or "supabase.com" in url) and "sslmode=" not in url:
            sep = "&" if "?" in url else "?"
            url = f"{url}{sep}sslmode=require"

        if "db." in url and ".supabase.co" in url:
            print(
                "[CONFIG] Warning: Direct db.<ref>.supabase.co host uses IPv6 and may fail on Render. "
                "Use the Supabase IPv4 Session Pooler URL (aws-0-<region>.pooler.supabase.com:5432) instead."
            )
        return url


settings = Settings()
settings.DATABASE_URL = settings.get_database_url()
