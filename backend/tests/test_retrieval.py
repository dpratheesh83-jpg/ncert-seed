import json
from app.services.collections import collection_name
from app.services.retrieval import Chunk, Retriever
from app.services.answering import answer_question, NO_MATCH

def sample():
    return [Chunk("p1", "neet_physics_en", "Motion", "Velocity is displacement divided by time."),
            Chunk("c1", "neet_chemistry_en", "Atoms", "Atoms contain protons and electrons.")]

def test_collection_naming_shared():
    assert collection_name("NEET", "Physics", "en") == "neet_physics_en"

def test_search_scopes_by_collection_and_ranks_matches():
    results = Retriever(sample()).search("NEET", "Physics", "en", "velocity displacement")
    assert results[0][0].chunk_id == "p1"
    assert len(results) == 1

def test_answer_is_source_text_or_explicit_no_match():
    retriever = Retriever(sample(), threshold=0.3)
    found = answer_question(retriever, "NEET", "Physics", "en", "velocity displacement")
    assert found["grounded"] and found["answer"] == found["sources"][0]["content"]
    missing = answer_question(retriever, "NEET", "Physics", "en", "photosynthesis")
    assert missing["answer"] == NO_MATCH["en"] and missing["sources"] == []
    missing_ta = answer_question(retriever, "NEET", "Physics", "ta", "ஒளிச்சேர்க்கை")
    assert missing_ta["answer"] == NO_MATCH["ta"] and missing_ta["grounded"] is False

def test_tamil_unicode_retrieval_uses_tamil_collection():
    tamil = Chunk("ta1", "neet_physics_ta", "இயக்கம்", "இடப்பெயர்ச்சி என்பது திசையுள்ள வெக்டர் அளவு.")
    results = Retriever([tamil], threshold=0.5).search("NEET", "Physics", "ta", "இடப்பெயர்ச்சி வெக்டர்")
    assert results and results[0][0].chunk_id == "ta1"


def test_jsonl_loader_rejects_bad_records(tmp_path):
    file = tmp_path / "bad.jsonl"
    file.write_text(json.dumps({"chunk_id": "x"}) + "\n")
    try:
        Retriever.from_jsonl(file)
    except ValueError as error:
        assert "Invalid chunk" in str(error)
    else:
        raise AssertionError("invalid record should fail")

def test_cosine_ranking_prefers_relevant_chunk_and_honors_limit():
    chunks = [
        Chunk("relevant", "neet_physics_en", "Motion", "Velocity is displacement per unit time."),
        Chunk("weak", "neet_physics_en", "Waves", "Waves transfer energy through a medium."),
        Chunk("other-subject", "neet_chemistry_en", "Atoms", "Displacement and velocity are not chemistry topics.")
    ]
    result = Retriever(chunks, threshold=0.0).search("NEET", "Physics", "en", "velocity displacement", limit=1)
    assert len(result) == 1
    assert result[0][0].chunk_id == "relevant"
    assert 0 <= result[0][1] <= 1
