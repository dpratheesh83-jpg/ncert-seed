from app.services.retrieval import Retriever
from app.services.generation import generate_grounded_answer

NO_MATCH = {
    "en": "I couldn't find relevant content in the selected subject to answer that question.",
    "ta": "தேர்ந்தெடுக்கப்பட்ட பாடத்தில் இந்தக் கேள்விக்குப் பொருத்தமான உள்ளடக்கம் கிடைக்கவில்லை.",
}

def answer_question(retriever: Retriever, exam: str, subject: str, language: str, question: str) -> dict:
    matches = retriever.search(exam, subject, language, question)
    if not matches:
        return {"answer": NO_MATCH.get(language, NO_MATCH["en"]), "grounded": False, "topic": None, "sources": []}
    # Keep the MVP strictly extractive: never invent a synthesis unsupported by a source.
    sources = [{"chunk_id": c.chunk_id, "topic": c.topic, "content": c.content, "score": round(score, 4)} for c, score in matches]
    generated = generate_grounded_answer(question, language, sources)
    return {"answer": generated or sources[0]["content"], "grounded": True, "topic": sources[0]["topic"], "sources": sources}
