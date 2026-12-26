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
