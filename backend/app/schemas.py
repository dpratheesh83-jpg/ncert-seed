from typing import Literal
from pydantic import BaseModel, Field, field_validator

Exam = Literal["NEET", "JEE"]
Language = Literal["en", "ta"]

class AnswerRequest(BaseModel):
    exam: Exam
    subject: str
    language: Language = "en"
    question: str = Field(min_length=1, max_length=2000)

    @field_validator("question")
    @classmethod
    def question_must_contain_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question cannot be blank")
        return value.strip()

class Source(BaseModel):
    chunk_id: str
    topic: str
    content: str
    score: float

class AnswerResponse(BaseModel):
    answer: str
    grounded: bool
    topic: str | None
    sources: list[Source]

class TopicsResponse(BaseModel):
    exam: Exam
    subject: str
    language: Language
    topics: list[str]
