from fastapi import APIRouter, Depends
from app.schemas import AnswerRequest, AnswerResponse
from app.services.answering import answer_question
from app.services.retrieval import Retriever
from app.api.routes.topics import get_retriever

router = APIRouter()

@router.post("/answers", response_model=AnswerResponse)
def answer(payload: AnswerRequest, retriever: Retriever = Depends(get_retriever)):
    return answer_question(retriever, payload.exam, payload.subject, payload.language, payload.question.strip())
