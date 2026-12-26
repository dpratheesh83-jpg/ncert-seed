"""Local TF-IDF cosine vector retrieval over the canonical per-subject collections.
The JSONL file is the source of truth; document vectors are rebuilt at startup.
"""
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from app.config import DATA_PATH, MIN_RELEVANCE
from app.services.collections import collection_name

@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    collection: str
    topic: str
    content: str

    @classmethod
    def from_dict(cls, row: dict) -> "Chunk":
        required = ("chunk_id", "collection", "topic", "content")
        if any(not isinstance(row.get(key), str) or not row[key].strip() for key in required):
            raise ValueError("Chunk records require non-empty string chunk_id, collection, topic, and content")
        return cls(*(row[key].strip() for key in required))


def _terms(text: str) -> set[str]:
    return set(re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE))

class Retriever:
    def __init__(self, chunks: list[Chunk], threshold: float = MIN_RELEVANCE):
        self.chunks = chunks
        self.threshold = threshold

    @classmethod
    def from_jsonl(cls, path: Path = DATA_PATH) -> "Retriever":
        if not path.exists():
            return cls([])
        chunks: list[Chunk] = []
        with path.open(encoding="utf-8") as stream:
            for line_no, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    chunks.append(Chunk.from_dict(json.loads(line)))
                except (json.JSONDecodeError, ValueError) as exc:
                    raise ValueError(f"Invalid chunk at {path}:{line_no}: {exc}") from exc
        return cls(chunks)

    def search(self, exam: str, subject: str, language: str, query: str, limit: int = 3) -> list[tuple[Chunk, float]]:
        target = collection_name(exam, subject, language)
        query_terms = _terms(query)
        if not query_terms or limit < 1:
            return []
        documents = [(chunk, _terms(f"{chunk.topic} {chunk.content}"))
                     for chunk in self.chunks if chunk.collection == target]
        if not documents:
            return []

        # TF-IDF vectors with cosine similarity provide a deterministic, local
        # vector-search baseline without external embedding credentials/models.
        doc_frequency: dict[str, int] = {}
        for _, terms in documents:
            for term in terms:
                doc_frequency[term] = doc_frequency.get(term, 0) + 1
        total_docs = len(documents)
        idf = {term: math.log((total_docs + 1) / (freq + 1)) + 1
               for term, freq in doc_frequency.items()}
        query_vector = {term: idf.get(term, math.log(total_docs + 1) + 1)
                        for term in query_terms}
        query_norm = math.sqrt(sum(weight * weight for weight in query_vector.values()))
        scored = []
        for chunk, terms in documents:
            vector = {term: idf[term] for term in terms}
            norm = math.sqrt(sum(weight * weight for weight in vector.values()))
            if not norm:
                continue
            dot = sum(query_vector.get(term, 0.0) * weight for term, weight in vector.items())
            score = dot / (query_norm * norm) if query_norm else 0.0
            if score >= self.threshold:
                scored.append((chunk, score))
        return sorted(scored, key=lambda item: (-item[1], item[0].chunk_id))[:limit]

    def topics(self, exam: str, subject: str, language: str) -> list[str]:
        target = collection_name(exam, subject, language)
        return sorted({chunk.topic for chunk in self.chunks if chunk.collection == target}, key=str.casefold)
