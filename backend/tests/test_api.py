"""Automated API test suite for Vernacular Pedagogy AI."""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Use an isolated temporary SQLite database for tests so seed/dev DB stays clean
BACKEND_ROOT = Path(__file__).resolve().parent.parent
TEST_DB = BACKEND_ROOT / "tests" / "test_pedagogy.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["AI_PROVIDER"] = "local"
os.environ["TTS_PROVIDER"] = "browser"
sys.path.insert(0, str(BACKEND_ROOT))

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    if TEST_DB.exists():
        TEST_DB.unlink()
    with TestClient(app) as c:
        yield c
    if TEST_DB.exists():
        try:
            TEST_DB.unlink()
        except OSError:
            pass


def test_health_and_meta(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["database"] == "ok"

    m = client.get("/api/meta")
    assert m.status_code == 200
    meta = m.json()
    lang_codes = [l["code"] for l in meta["languages"]]
    for expected in ["hi", "sat", "unr", "bho", "bn", "mr", "ta"]:
        assert expected in lang_codes
    assert len(meta["grades"]) == 7


def test_translate_and_persist(client):
    payload = {
        "text": "The sun warms water in rivers and ponds and makes rain clouds.",
        "source_language": "en",
        "target_language": "sat",
        "grade_level": "Class 2",
        "title": "Santhali Rain Test",
        "save_to_db": True,
    }
    r = client.post("/api/translate", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["lesson_id"] is not None
    assert data["translated_text"]
    assert data["target_language"] == "sat"
    assert len(data["key_words"]) >= 1


def test_simplify_creates_story_and_flashcards(client):
    r = client.post(
        "/api/simplify",
        json={
            "topic": "Parts of a plant: roots drink water and leaves make food.",
            "grade_level": "Class 1",
            "target_language": "bn",
            "flashcard_count": 4,
            "save_to_db": True,
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["story_pack_id"] is not None
    assert len(data["real_life_examples"]) == 3
    assert len(data["flashcards"]) == 4


def test_quiz_generate_and_submit(client):
    gen = client.post(
        "/api/quiz/generate",
        json={
            "topic": "Mango is yellow and apple is red.",
            "grade_level": "Nursery",
            "target_language": "bho",
            "question_count": 4,
        },
    )
    assert gen.status_code == 200
    qdata = gen.json()
    assert len(qdata["questions"]) == 4

    answers = [
        {
            "question_id": q["id"],
            "question": q["question"],
            "selected_index": q["correct_index"],
            "correct_index": q["correct_index"],
            "is_correct": True,
            "explanation": q["explanation"],
        }
        for q in qdata["questions"]
    ]
    sub = client.post(
        "/api/quiz/submit",
        json={
            "student_name": "Kavi",
            "topic": "Colors & Fruits",
            "grade_level": "Nursery",
            "target_language": "bho",
            "answers": answers,
        },
    )
    assert sub.status_code == 200
    sdata = sub.json()
    assert sdata["correct_answers"] == 4
    assert sdata["score_percent"] == 100.0
    assert sdata["stars_earned"] == 5


def test_tts_fallback_response(client):
    r = client.post("/api/tts", json={"text": "नमस्ते बच्चों", "language": "hi"})
    assert r.status_code == 200
    data = r.json()
    assert data["mode"] == "browser"
    assert data["speech_lang"] == "hi-IN"


def test_lessons_crud_and_stats(client):
    # Create
    c = client.post(
        "/api/lessons",
        json={
            "title": "CRUD Smoke Lesson",
            "grade_level": "KG",
            "source_language": "en",
            "target_language": "ta",
            "source_text": "One sun shines.",
            "translated_text": "ஒரு சூரியன் ஒளிர்கிறது.",
        },
    )
    assert c.status_code == 201
    lesson_id = c.json()["id"]

    # Read
    g = client.get(f"/api/lessons/{lesson_id}")
    assert g.status_code == 200

    # Update favorite
    u = client.put(f"/api/lessons/{lesson_id}", json={"is_favorite": True})
    assert u.status_code == 200
    assert u.json()["is_favorite"] is True

    # Delete
    d = client.delete(f"/api/lessons/{lesson_id}")
    assert d.status_code == 200
    assert client.get(f"/api/lessons/{lesson_id}").status_code == 404

    # Stats
    st = client.get("/api/stats")
    assert st.status_code == 200
    assert st.json()["total_lessons"] >= 7
