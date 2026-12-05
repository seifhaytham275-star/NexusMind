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
    model_base_url: str = os.getenv("MODEL_BASE_URL", "http://127.0.0.1:8001/v1").rstrip("/")
    model_name: str = os.getenv("MODEL_NAME", "Qwen/Qwen3-8B")
    model_api_key: str = os.getenv("MODEL_API_KEY", "")
    model_timeout_seconds: float = float(os.getenv("MODEL_TIMEOUT_SECONDS", "120"))
    model_max_tokens: int = int(os.getenv("MODEL_MAX_TOKENS", "1800"))
    model_temperature: float = float(os.getenv("MODEL_TEMPERATURE", "0.25"))
    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "15"))
    session_days: int = int(os.getenv("SESSION_DAYS", "7"))
    api_requests_per_minute: int = int(os.getenv("API_REQUESTS_PER_MINUTE", "60"))
    knowledge_dir: Path = ROOT / "knowledge_base"
    static_dir: Path = ROOT / "app" / "static"

@lru_cache
def get_settings() -> Settings:
    return Settings()
