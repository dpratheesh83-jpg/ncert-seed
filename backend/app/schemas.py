import re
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

class RegisterRequest(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=10, max_length=128)

    @field_validator("email")
    @classmethod
    def valid_email(cls, value: str) -> str:
        value = value.strip().casefold()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("Enter a valid email address")
        return value

class AuthRequest(RegisterRequest):
    pass

class UserResponse(BaseModel):
    id: str
    email: str
    created_at: str
    is_admin: bool

class AuthResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserResponse

class ChunkUpload(BaseModel):
    chunk_id: str = Field(min_length=1, max_length=150)
    collection: str = Field(min_length=1, max_length=80)
    topic: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=8000)

class ChunkUploadRequest(BaseModel):
    chunks: list[ChunkUpload] = Field(min_length=1, max_length=100)
