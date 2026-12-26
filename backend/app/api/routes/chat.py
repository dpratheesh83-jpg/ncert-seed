from fastapi import APIRouter, Depends
from app.schemas import AnswerRequest, AnswerResponse
from app.services.answering import answer_question
from app.services.retrieval import Retriever
from app.api.routes.topics import get_retriever
from app.api.routes.auth import optional_user
from app.services.accounts import record_study_event

router = APIRouter()

@router.post("/answers", response_model=AnswerResponse)
def answer(payload: AnswerRequest, retriever: Retriever = Depends(get_retriever), user: dict | None = Depends(optional_user)):
    result = answer_question(retriever, payload.exam, payload.subject, payload.language, payload.question)
    if user:
        record_study_event(user["id"], payload.exam, payload.subject, payload.language,
                           payload.question, result["topic"], result["grounded"])
    return result
