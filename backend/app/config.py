import os
from pathlib import Path

SEED_PATH = Path(os.getenv("VINAVAL_SEED_PATH", Path(__file__).resolve().parents[1] / "data" / "chunks.jsonl"))
DATA_PATH = Path(os.getenv("VINAVAL_DATA_PATH", SEED_PATH))
MIN_RELEVANCE = float(os.getenv("VINAVAL_MIN_RELEVANCE", "0.15"))
CORS_ORIGINS = [origin.strip() for origin in os.getenv("VINAVAL_CORS_ORIGINS", "http://localhost:5173").split(",") if origin.strip()]
DB_PATH = Path(os.getenv("VINAVAL_DB_PATH", Path(__file__).resolve().parents[1] / "data" / "vinaval.sqlite3"))
APP_ENV = os.getenv("VINAVAL_ENV", "development").casefold()
JWT_SECRET = os.getenv("VINAVAL_JWT_SECRET", "unsafe-development-secret-change-before-deploy")
JWT_TTL_MINUTES = int(os.getenv("VINAVAL_JWT_TTL_MINUTES", "720"))
ADMIN_EMAILS = {email.strip().casefold() for email in os.getenv("VINAVAL_ADMIN_EMAILS", "").split(",") if email.strip()}
RETRIEVAL_BACKEND = os.getenv("VINAVAL_RETRIEVAL_BACKEND", "tfidf").casefold()
VECTOR_SCORE_MODE = os.getenv("VINAVAL_VECTOR_SCORE_MODE", "distance").casefold()
LLM_PROVIDER = os.getenv("VINAVAL_LLM_PROVIDER", "none").casefold()
LLM_API_KEY = os.getenv("VINAVAL_LLM_API_KEY", "")
LLM_MODEL = os.getenv("VINAVAL_LLM_MODEL", "")
