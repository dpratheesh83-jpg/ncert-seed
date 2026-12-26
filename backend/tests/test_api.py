from fastapi.testclient import TestClient
from app.main import app
from app.api.routes.topics import get_retriever
from app.services.retrieval import Retriever, Chunk

client = TestClient(app)

def setup_function():
    get_retriever.cache_clear()
    app.dependency_overrides[get_retriever] = lambda: Retriever([
        Chunk("motion-1", "neet_physics_en", "Motion", "Displacement is a vector quantity with magnitude and direction.")
    ])

def teardown_function():
    app.dependency_overrides.clear()
    get_retriever.cache_clear()

def test_answer_endpoint_returns_source():
    response = client.post("/api/v1/answers", json={"exam":"NEET", "subject":"Physics", "question":"What is displacement?"})
    assert response.status_code == 200
    data = response.json()
    assert data["grounded"] and data["topic"] == "Motion"
    assert data["sources"][0]["chunk_id"] == "motion-1"
    assert data["answer"] == data["sources"][0]["content"]

def test_answer_endpoint_says_when_no_match():
    response = client.post("/api/v1/answers", json={"exam":"NEET", "subject":"Physics", "question":"photosynthesis"})
    assert response.status_code == 200 and response.json()["grounded"] is False
    assert response.json()["sources"] == []

def test_invalid_subject_is_rejected():
    response = client.post("/api/v1/answers", json={"exam":"NEET", "subject":"Mathematics", "question":"motion"})
    assert response.status_code == 422

def test_blank_question_is_rejected():
    response = client.post("/api/v1/answers", json={"exam":"NEET", "subject":"Physics", "question":"   "})
    assert response.status_code == 422

def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200 and response.json()["status"] == "ok"

def test_topics_endpoint_lists_metadata():
    response = client.get("/api/v1/topics", params={"exam":"NEET", "subject":"Physics"})
    assert response.status_code == 200 and response.json()["topics"] == ["Motion"]

def test_tamil_answer_uses_tamil_collection():
    app.dependency_overrides[get_retriever] = lambda: Retriever([
        Chunk("ta-motion", "neet_physics_ta", "இயக்கம்", "இடப்பெயர்ச்சி என்பது திசையுள்ள வெக்டர் அளவு.")
    ])
    response = client.post("/api/v1/answers", json={"exam":"NEET", "subject":"Physics", "language":"ta", "question":"இடப்பெயர்ச்சி வெக்டர்"})
    assert response.status_code == 200
    assert response.json()["grounded"] is True
    assert response.json()["sources"][0]["chunk_id"] == "ta-motion"

def test_tamil_topic_list_is_available():
    app.dependency_overrides[get_retriever] = lambda: Retriever([
        Chunk("ta-motion", "neet_physics_ta", "இயக்கம்", "இடப்பெயர்ச்சி என்பது திசையுள்ள வெக்டர் அளவு.")
    ])
    response = client.get("/api/v1/topics", params={"exam":"NEET", "subject":"Physics", "language":"ta"})
    assert response.status_code == 200
    assert response.json()["topics"] == ["இயக்கம்"]

def test_register_login_and_progress_recording(tmp_path, monkeypatch):
    from app.services import accounts
    monkeypatch.setattr(accounts, "DB_PATH", tmp_path / "users.sqlite3")
    registered = client.post("/api/v1/auth/register", json={"email":"student@example.com", "password":"a-long-secure-password"})
    assert registered.status_code == 201
    token = registered.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/v1/auth/me", headers=headers).json()["email"] == "student@example.com"
    answer = client.post("/api/v1/answers", headers=headers, json={"exam":"NEET", "subject":"Physics", "question":"displacement vector"})
    assert answer.status_code == 200
    progress = client.get("/api/v1/progress", headers=headers)
    assert progress.status_code == 200
    assert progress.json()["questions_asked"] == 1
    assert progress.json()["grounded_answers"] == 1
    login = client.post("/api/v1/auth/login", json={"email":"STUDENT@example.com", "password":"a-long-secure-password"})
    assert login.status_code == 200

def test_admin_can_upload_validated_content(tmp_path, monkeypatch):
    from app.services import accounts
    from app.api.routes import admin
    monkeypatch.setattr(accounts, "DB_PATH", tmp_path / "users.sqlite3")
    monkeypatch.setattr(accounts, "ADMIN_EMAILS", {"admin@example.com"})
    monkeypatch.setattr(admin, "DATA_PATH", tmp_path / "chunks.jsonl")
    from app.services.accounts import create_user, get_user, issue_token
    admin_user = create_user("admin@example.com", "a-long-secure-password")
    token = issue_token(get_user(admin_user["id"]))
    response = client.post("/api/v1/admin/chunks", headers={"Authorization":f"Bearer {token}"}, json={"chunks":[{"chunk_id":"upload-1","collection":"neet_physics_en","topic":"Motion","content":"Velocity changes with acceleration."}]})
    assert response.status_code == 201 and response.json()["created"] == 1
    assert "upload-1" in (tmp_path / "chunks.jsonl").read_text()

def test_non_admin_upload_is_forbidden(tmp_path, monkeypatch):
    from app.services import accounts
    from app.api.routes import admin
    monkeypatch.setattr(accounts, "DB_PATH", tmp_path / "users.sqlite3")
    monkeypatch.setattr(accounts, "ADMIN_EMAILS", {"admin@example.com"})
    monkeypatch.setattr(admin, "DATA_PATH", tmp_path / "chunks.jsonl")
    registered = client.post("/api/v1/auth/register", json={"email":"student@example.com", "password":"a-long-secure-password"})
    response = client.post("/api/v1/admin/chunks", headers={"Authorization":f"Bearer {registered.json()['access_token']}"}, json={"chunks":[{"chunk_id":"upload-2","collection":"neet_physics_en","topic":"Motion","content":"A summary."}]})
    assert response.status_code == 403

def test_configured_admin_cannot_self_register(tmp_path, monkeypatch):
    from app.api.routes import auth
    from app.services import accounts
    monkeypatch.setattr(accounts, "DB_PATH", tmp_path / "users.sqlite3")
    monkeypatch.setattr(auth, "ADMIN_EMAILS", {"admin@example.com"})
    response = client.post("/api/v1/auth/register", json={"email":"admin@example.com", "password":"a-long-secure-password"})
    assert response.status_code == 403
