from app.services import generation

SOURCE = {"chunk_id":"p1", "topic":"Motion", "content":"Velocity is displacement per unit time."}

def test_gemini_grounded_prompt_uses_sources_and_checks_citation(monkeypatch):
    monkeypatch.setattr(generation, "LLM_PROVIDER", "gemini")
    monkeypatch.setattr(generation, "LLM_API_KEY", "test-key")
    captured = {}
    def fake_post(url, payload, headers):
        captured.update(url=url, payload=payload, headers=headers)
        return {"candidates":[{"content":{"parts":[{"text":"Velocity describes displacement per time [p1]"}]}}]}
    monkeypatch.setattr(generation, "_post_json", fake_post)
    answer = generation.generate_grounded_answer("Define velocity", "en", [SOURCE])
    assert answer.endswith("[p1]")
    assert captured["headers"] == {"x-goog-api-key":"test-key"}
    assert "Velocity is displacement per unit time." in captured["payload"]["contents"][0]["parts"][0]["text"]

def test_generation_without_valid_source_citation_falls_back(monkeypatch):
    monkeypatch.setattr(generation, "LLM_PROVIDER", "groq")
    monkeypatch.setattr(generation, "LLM_API_KEY", "test-key")
    monkeypatch.setattr(generation, "_post_json", lambda *_: {"choices":[{"message":{"content":"The answer is 42 [invented-id]"}}]})
    assert generation.generate_grounded_answer("question", "en", [SOURCE]) is None

def test_disabled_provider_makes_no_network_request(monkeypatch):
    monkeypatch.setattr(generation, "LLM_PROVIDER", "none")
    monkeypatch.setattr(generation, "_post_json", lambda *_: (_ for _ in ()).throw(AssertionError("network must stay disabled")))
    assert generation.generate_grounded_answer("question", "ta", [SOURCE]) is None
