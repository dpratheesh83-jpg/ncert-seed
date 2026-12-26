import json
import os
import tempfile
from pathlib import Path
from threading import Lock
from fastapi import APIRouter, Depends, HTTPException
from app.api.routes.auth import admin_user
from app.api.routes.topics import get_retriever
from app.config import DATA_PATH, RETRIEVAL_BACKEND
from app.schemas import ChunkUploadRequest
from app.services.collections import collection_name
from app.services.retrieval import Chunk

router = APIRouter()
_upload_lock = Lock()

def _upsert_vector_chunks(chunks: list[Chunk]) -> None:
    try:
        from app.core.vector_store import get_vector_store
    except ImportError as exc:
        raise HTTPException(status_code=503, detail="Configured vector-store adapter is unavailable") from exc
    grouped: dict[tuple[str, str, str], list[Chunk]] = {}
    for chunk in chunks:
        exam, subject, language = chunk.collection.rsplit("_", 2)
        grouped.setdefault((exam.upper(), subject.title(), language), []).append(chunk)
    store = get_vector_store()
    try:
        for (exam, subject, language), rows in grouped.items():
            collection = store.get_collection(exam, subject, language)
            collection.upsert(
                ids=[row.chunk_id for row in rows],
                documents=[row.content for row in rows],
                metadatas=[{"source":"book", "exam":exam, "subject":subject, "lang":language,
                            "book_title":"NCERT-aligned curated summaries", "topic":row.topic} for row in rows],
            )
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Vector-store upsert failed; retry the same chunk IDs") from exc

@router.post("/admin/chunks", status_code=201)
def upload_chunks(payload: ChunkUploadRequest, _admin: dict = Depends(admin_user)):
    path: Path = DATA_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        new_chunks = [Chunk.from_dict(chunk.model_dump()) for chunk in payload.chunks]
        for chunk in new_chunks:
            exam, subject, language = chunk.collection.rsplit("_", 2)
            if collection_name(exam, subject, language) != chunk.collection:
                raise ValueError(f"Invalid collection namespace: {chunk.collection}")
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    if len({chunk.chunk_id for chunk in new_chunks}) != len(new_chunks):
        raise HTTPException(status_code=409, detail="Duplicate chunk IDs in upload")

    # Serialize read/modify/write to avoid lost uploads across request threads.
    with _upload_lock:
        existing = []
        if path.exists():
            with path.open(encoding="utf-8") as stream:
                existing = [json.loads(line) for line in stream if line.strip()]
        known_ids = {row["chunk_id"] for row in existing}
        duplicate_ids = [chunk.chunk_id for chunk in new_chunks if chunk.chunk_id in known_ids]
        if duplicate_ids:
            raise HTTPException(status_code=409, detail=f"Chunk IDs already exist: {', '.join(duplicate_ids[:10])}")
        if RETRIEVAL_BACKEND == "vinaval":
            _upsert_vector_chunks(new_chunks)

        combined = existing + [chunk.__dict__ for chunk in new_chunks]
        temp_name = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as temp:
                temp_name = temp.name
                for row in combined:
                    temp.write(json.dumps(row, ensure_ascii=False) + "\n")
                temp.flush()
                os.fsync(temp.fileno())
            os.replace(temp_name, path)
        except OSError as exc:
            if temp_name and os.path.exists(temp_name):
                os.unlink(temp_name)
            raise HTTPException(status_code=500, detail="Unable to persist uploaded content") from exc
    get_retriever.cache_clear()
    return {"created": len(new_chunks), "collections": sorted({chunk.collection for chunk in new_chunks})}
