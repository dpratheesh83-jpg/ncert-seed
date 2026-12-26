from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import chat, topics, auth, progress, admin
from app.services.collections import SUBJECTS
from app.services.retrieval import Retriever
from app.config import APP_ENV, CORS_ORIGINS, JWT_SECRET
from app.services.accounts import init_db
from app.services.content_store import initialize_content

@asynccontextmanager
async def lifespan(_app: FastAPI):
    if APP_ENV == "production" and (len(JWT_SECRET) < 32 or JWT_SECRET == "unsafe-development-secret-change-before-deploy"):
        raise RuntimeError("Set a unique VINAVAL_JWT_SECRET of at least 32 characters in production")
    init_db()
    initialize_content()
    yield

app = FastAPI(title="Vinaval AI", version="0.1.0", description="NCERT-aligned, source-grounded exam prep API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["GET", "POST"], allow_headers=["*"])
app.include_router(chat.router, prefix="/api/v1", tags=["answers"])
app.include_router(topics.router, prefix="/api/v1", tags=["topics"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(progress.router, prefix="/api/v1", tags=["progress"])
app.include_router(admin.router, prefix="/api/v1", tags=["admin"])

@app.get("/api/v1/health")
def health():
    return {"status": "ok"}

@app.get("/api/v1/catalog")
def catalog():
    return {"exams": {exam: list(subjects) for exam, subjects in SUBJECTS.items()}, "languages": ["en", "ta"]}

@app.exception_handler(ValueError)
def invalid_collection(_request: Request, exc: ValueError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})
