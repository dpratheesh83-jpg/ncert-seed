from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import chat, topics
from app.services.collections import SUBJECTS
from app.services.retrieval import Retriever

app = FastAPI(title="Vinaval AI", version="0.1.0", description="NCERT-aligned, source-grounded exam prep API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["GET", "POST"], allow_headers=["*"])
app.include_router(chat.router, prefix="/api/v1", tags=["answers"])
app.include_router(topics.router, prefix="/api/v1", tags=["topics"])

@app.get("/api/v1/health")
def health():
    return {"status": "ok"}

@app.get("/api/v1/catalog")
def catalog():
    return {"exams": {exam: list(subjects) for exam, subjects in SUBJECTS.items()}, "languages": ["en", "ta"]}

@app.exception_handler(ValueError)
def invalid_collection(_request: Request, exc: ValueError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})
