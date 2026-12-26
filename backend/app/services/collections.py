SUBJECTS: dict[str, tuple[str, ...]] = {
    "NEET": ("Physics", "Chemistry", "Biology"),
    "JEE": ("Physics", "Chemistry", "Mathematics"),
}


def collection_name(exam: str, subject: str, language: str = "en") -> str:
    """Canonical name shared by the seed process and all retrieval routes."""
    exam = exam.upper()
    subject = next((name for name in SUBJECTS.get(exam, ()) if name.casefold() == subject.casefold()), subject)
    if exam not in SUBJECTS or subject not in SUBJECTS[exam]:
        raise ValueError(f"Unsupported exam/subject combination: {exam}/{subject}")
    if language not in ("en", "ta"):
        raise ValueError(f"Unsupported language: {language}")
    # Match Vinaval AI's Chroma/Pinecone namespace convention.
    return f"{exam}_{subject}_{language}".lower().replace(" ", "_").replace("-", "_")
