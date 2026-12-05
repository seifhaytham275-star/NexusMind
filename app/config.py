from functools import lru_cache
from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

class Settings:
    app_name: str = os.getenv("APP_NAME", "NexusMind")
    app_env: str = os.getenv("APP_ENV", "development")
    app_secret: str = os.getenv("APP_SECRET", "dev-only-change-this-secret-before-deploying")
    database_path: Path = Path(os.getenv("DATABASE_PATH", str(ROOT / "data" / "nexusmind.db")))
    ai_provider: str = os.getenv("AI_PROVIDER", "openrouter").lower()
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    openrouter_model: str = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "15"))
    session_days: int = int(os.getenv("SESSION_DAYS", "7"))
    knowledge_dir: Path = ROOT / "knowledge_base"
    static_dir: Path = ROOT / "app" / "static"

@lru_cache
def get_settings() -> Settings:
    return Settings()
