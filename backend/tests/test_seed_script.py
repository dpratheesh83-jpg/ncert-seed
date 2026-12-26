import json
from scripts import seed_ncert

class FakeCollection:
    name = "neet_physics_en"
    def __init__(self):
        self.calls = []
    def upsert(self, **kwargs):
        self.calls.append(kwargs)

class FakeStore:
    def __init__(self):
        self.collections = {}
    def get_collection(self, exam, subject, language):
        key = (exam, subject, language)
        self.collections.setdefault(key, FakeCollection())
        return self.collections[key]

def test_upsert_uses_app_namespaces_and_stable_ids(tmp_path, monkeypatch):
    data = tmp_path / "chunks.jsonl"
    data.write_text(json.dumps({"chunk_id":"stable-1", "collection":"neet_physics_ta", "topic":"இயக்கம்", "content":"இடப்பெயர்ச்சி"}, ensure_ascii=False) + "\n", encoding="utf-8")
    monkeypatch.setattr(seed_ncert, "DATA", data)
    store = FakeStore()
    seed_ncert.upsert_to_vector_store(store)
    call = store.collections[("NEET", "Physics", "ta")].calls[0]
    assert call["ids"] == ["stable-1"]
    assert call["metadatas"][0]["lang"] == "ta"
    assert call["metadatas"][0]["topic"] == "இயக்கம்"
