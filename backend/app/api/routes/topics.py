from functools import lru_cache
from fastapi import APIRouter, Depends, HTTPException, Query
from app.schemas import TopicsResponse
from app.services.collections import SUBJECTS
from app.services.retrieval import Retriever

router = APIRouter()

@lru_cache(maxsize=1)
def get_retriever() -> Retriever:
    return Retriever.from_jsonl()

@router.get("/topics", response_model=TopicsResponse)
def topics(exam: str = Query(...), subject: str = Query(...), language: str = Query("en"), retriever: Retriever = Depends(get_retriever)):
    if exam not in SUBJECTS or subject not in SUBJECTS[exam]:
        raise HTTPException(status_code=422, detail="Unsupported exam/subject combination")
    if language not in ("en", "ta"):
        raise HTTPException(status_code=422, detail="Language is not available")
    return {"exam": exam, "subject": subject, "language": language,
            "topics": retriever.topics(exam, subject, language)}
