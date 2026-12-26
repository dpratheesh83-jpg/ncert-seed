"""Validate the bilingual NCERT-aligned original-summary JSONL seed.

The API reads the same local JSONL file, and collection_name follows Vinaval AI's
lowercase namespace contract (e.g. neet_physics_en and neet_physics_ta). In the
full Vinaval AI backend, pass --upsert to write the validated chunks to its existing
vector store. Keep IDs stable when content is edited or reordered.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.services.collections import collection_name
from app.services.retrieval import Chunk

DATA = ROOT / "data" / "chunks.jsonl"

def validate() -> int:
    seen: set[str] = set()
    counts: dict[str, int] = {}
    with DATA.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                chunk = Chunk.from_dict(row)
                exam, subject, language = chunk.collection.rsplit("_", 2)
                if collection_name(exam, subject, language) != chunk.collection:
                    raise ValueError("non-canonical collection name")
                if chunk.chunk_id in seen:
                    raise ValueError(f"duplicate chunk_id {chunk.chunk_id}")
                seen.add(chunk.chunk_id)
                counts[chunk.collection] = counts.get(chunk.collection, 0) + 1
            except Exception as exc:
                raise SystemExit(f"{DATA}:{line_no}: {exc}") from exc
    print(f"Validated {len(seen)} chunks across {len(counts)} collections in {DATA}")
    for name, count in sorted(counts.items()):
        print(f"  {name}: {count} chunks")
    return len(seen)

def upsert_to_vector_store(store=None) -> None:
    """Idempotently write the validated JSONL chunks to Vinaval AI's store."""
    if store is None:
        # Imported only by --upsert inside the full Vinaval AI backend.
        from app.core.vector_store import get_vector_store
        store = get_vector_store()

    grouped: dict[tuple[str, str, str], list[Chunk]] = {}
    with DATA.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            chunk = Chunk.from_dict(json.loads(line))
            exam, subject, language = chunk.collection.rsplit("_", 2)
            grouped.setdefault((exam.upper(), subject.title(), language), []).append(chunk)

    for (exam, subject, language), chunks in sorted(grouped.items()):
        collection = store.get_collection(exam, subject, language)
        collection.upsert(
            ids=[chunk.chunk_id for chunk in chunks],
            documents=[chunk.content for chunk in chunks],
            metadatas=[{
                "source": "book",
                "exam": exam,
                "subject": subject,
                "lang": language,
                "book_title": "NCERT-aligned curated summaries",
                "topic": chunk.topic,
            } for chunk in chunks],
        )
        print(f"Upserted {len(chunks)} chunks into {collection.name}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Validate or upsert Vinaval AI NCERT seed chunks")
    parser.add_argument("--upsert", action="store_true", help="upsert to the full app's vector store")
    args = parser.parse_args()
    validate()
    if args.upsert:
        upsert_to_vector_store()
