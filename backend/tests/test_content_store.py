import json
from app.services import content_store

def test_seed_sync_updates_base_and_preserves_uploaded_chunks(tmp_path, monkeypatch):
    seed = tmp_path / "seed.jsonl"
    runtime = tmp_path / "runtime" / "chunks.jsonl"
    seed.write_text(json.dumps({"chunk_id":"base-1","content":"reviewed v1"}) + "\n", encoding="utf-8")
    runtime.parent.mkdir()
    runtime.write_text(json.dumps({"chunk_id":"admin-1","content":"uploaded"}) + "\n", encoding="utf-8")
    monkeypatch.setattr(content_store, "SEED_PATH", seed)
    monkeypatch.setattr(content_store, "DATA_PATH", runtime)
    content_store.initialize_content()
    seed.write_text(json.dumps({"chunk_id":"base-1","content":"reviewed v2"}) + "\n", encoding="utf-8")
    content_store.initialize_content()
    rows = {row["chunk_id"]: row for row in map(json.loads, runtime.read_text(encoding="utf-8").splitlines())}
    assert rows["base-1"]["content"] == "reviewed v2"
    assert rows["admin-1"]["content"] == "uploaded"
    assert len(rows) == 2
