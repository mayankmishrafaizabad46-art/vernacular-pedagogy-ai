"""Comprehensive automated API test suite for Vernacular Pedagogy AI."""
from __future__ import annotations

import base64
import os
import shutil
import sys
from pathlib import Path
from unittest.mock import patch

# Isolate test DB & audio cache so dev data stays completely clean
BACKEND_ROOT = Path(__file__).resolve().parent.parent
TEST_DB = BACKEND_ROOT / "tests" / "test_pedagogy.db"
TEST_CACHE = BACKEND_ROOT / "tests" / "test_audio_cache"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["AI_PROVIDER"] = "local"
os.environ["TTS_PROVIDER"] = "browser"
os.environ["RATE_LIMIT_PER_MINUTE"] = "120"
sys.path.insert(0, str(BACKEND_ROOT))

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.middleware import RateLimitMiddleware
from app.services import ai_provider, tts_service


@pytest.fixture(scope="module")
def client():
    if TEST_DB.exists():
        TEST_DB.unlink()
    if TEST_CACHE.exists():
        shutil.rmtree(TEST_CACHE, ignore_errors=True)
    settings.TTS_CACHE_DIR = TEST_CACHE
    with TestClient(app) as c:
        yield c
    if TEST_DB.exists():
        try:
            TEST_DB.unlink()
        except OSError:
            pass
    if TEST_CACHE.exists():
        shutil.rmtree(TEST_CACHE, ignore_errors=True)


def test_health_and_meta(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["database"] == "ok"
    assert data["providers"]["auth_enabled"] is True
    assert "tts_cache" in data["providers"]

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
    assert "X-RateLimit-Remaining" in r.headers
    data = r.json()
    assert data["lesson_id"] is not None
    assert data["translated_text"]
    assert data["target_language"] == "sat"
    assert len(data["key_words"]) >= 1


def test_simplify_and_story_flashcard_crud(client):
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
    story_id = data["story_pack_id"]
    assert story_id is not None
    assert len(data["real_life_examples"]) == 3
    assert len(data["flashcards"]) == 4

    # Flashcard PATCH mastery toggle + manual CREATE + DELETE
    card_id = data["flashcards"][0]["id"]
    p = client.patch(f"/api/flashcards/{card_id}", json={"mastered": True})
    assert p.status_code == 200
    assert p.json()["mastered"] is True

    new_fc = client.post(
        "/api/flashcards",
        json={
            "grade_level": "Class 1",
            "target_language": "bn",
            "word_native": "জল",
            "word_english": "Water",
            "simple_meaning": "Cool drink",
            "emoji": "💧",
        },
    )
    assert new_fc.status_code == 201
    fc_id = new_fc.json()["id"]
    assert client.delete(f"/api/flashcards/{fc_id}").status_code == 200

    # Story list & DELETE /api/stories/{id}
    stories = client.get("/api/stories").json()
    assert any(s["id"] == story_id for s in stories)
    assert client.delete(f"/api/stories/{story_id}").status_code == 200
    assert client.delete(f"/api/stories/{story_id}").status_code == 404


def test_quiz_generate_submit_and_delete(client):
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
    attempt_id = sub.json()["id"]
    assert sub.json()["stars_earned"] == 5
    assert client.delete(f"/api/quiz/history/{attempt_id}").status_code == 200


def test_tts_fallback_and_disk_cache(client):
    r = client.post("/api/tts", json={"text": "नमस्ते बच्चों", "language": "hi"})
    assert r.status_code == 200
    assert r.json()["mode"] == "browser"
    assert r.json()["speech_lang"] == "hi-IN"

    # Test disk audio cache hit using mocked Gemini TTS
    fake_wav = base64.b64encode(b"RIFFfakewavbytes").decode("ascii")
    mock_audio = {
        "mode": "audio",
        "provider": "gemini (gemini-3.8-flash-tts)",
        "mime_type": "audio/wav",
        "audio_base64": fake_wav,
        "speech_lang": "hi-IN",
        "note": "mocked",
    }
    with patch.object(settings, "TTS_PROVIDER", "gemini"), \
         patch.object(settings, "GEMINI_API_KEY", "test-key"), \
         patch.object(tts_service.gemini_service, "gemini_tts", return_value=mock_audio) as mock_fn:
        first = client.post("/api/tts", json={"text": "Cache test line", "language": "hi"}).json()
        second = client.post("/api/tts", json={"text": "Cache test line", "language": "hi"}).json()
        assert first["mode"] == "audio" and first["cached"] is False
        assert second["mode"] == "audio" and second["cached"] is True
        assert mock_fn.call_count == 1  # second call served straight from disk cache!


def test_lessons_crud_and_stats(client):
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
    assert client.get(f"/api/lessons/{lesson_id}").status_code == 200
    u = client.put(f"/api/lessons/{lesson_id}", json={"is_favorite": True})
    assert u.status_code == 200 and u.json()["is_favorite"] is True
    assert client.delete(f"/api/lessons/{lesson_id}").status_code == 200
    assert client.get(f"/api/lessons/{lesson_id}").status_code == 404
    assert client.get("/api/stats").json()["total_lessons"] >= 7


def test_jwt_auth_register_login_me(client):
    # Unauthorized check
    assert client.get("/api/auth/me").status_code == 401

    reg = client.post(
        "/api/auth/register",
        json={
            "name": "Priya Teacher",
            "email": "priya@school.in",
            "password": "secretpassword",
            "role": "teacher",
            "preferred_language": "hi",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    assert reg.json()["user"]["role"] == "teacher"

    # Duplicate email returns 409
    dup = client.post(
        "/api/auth/register",
        json={"name": "Priya 2", "email": "priya@school.in", "password": "secretpassword"},
    )
    assert dup.status_code == 409

    # Wrong password returns 401
    bad = client.post(
        "/api/auth/login", json={"email": "priya@school.in", "password": "wrong"}
    )
    assert bad.status_code == 401

    # Valid login + /me
    login = client.post(
        "/api/auth/login", json={"email": "priya@school.in", "password": "secretpassword"}
    )
    assert login.status_code == 200
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "priya@school.in"


def test_mocked_gemini_and_bhashini_orchestration():
    # Mocked Gemini translate / simplify / quiz
    fake_tr = {
        "translated_text": "सूरज पानी गरम करता है",
        "transliteration": "sooraj paani garam karta hai",
        "cultural_note": "Ask kids about puddles!",
        "key_words": [{"english": "Sun", "native": "सूरज", "transliteration": "sooraj", "emoji": "☀️", "meaning": "Warm star"}],
        "provider": "gemini (gemini-helium)",
    }
    with patch.object(settings, "AI_PROVIDER", "gemini"), \
         patch.object(settings, "GEMINI_API_KEY", "test-key"), \
         patch.object(ai_provider.gemini_service, "gemini_translate", return_value=fake_tr):
        res = ai_provider.translate_lesson("Sun warms water", "en", "hi", "Class 2")
        assert res["provider"] == "gemini (gemini-helium)"
        assert res["translated_text"] == fake_tr["translated_text"]

    # Mocked Bhashini across translate, simplify, and quiz!
    with patch.object(settings, "AI_PROVIDER", "bhashini"), \
         patch.object(settings, "BHASHINI_USER_ID", "uid"), \
         patch.object(settings, "BHASHINI_API_KEY", "bkey"), \
         patch.object(ai_provider, "_try_bhashini_translate_raw", return_value="Bhashini Translated"):
        tr = ai_provider.translate_lesson("Hello", "en", "bn", "Class 1")
        assert tr["provider"] == "bhashini"
        simp = ai_provider.simplify_concept("Water cycle", "Class 2", "bn", 3)
        assert simp["provider"].startswith("bhashini")
        assert simp["story_text"] == "Bhashini Translated"
        qz = ai_provider.generate_quiz("Water cycle", "Class 2", "bn", 3)
        assert qz["provider"].startswith("bhashini")
        assert qz["questions"][0]["question"] == "Bhashini Translated"


def test_rate_limit_middleware():
    from fastapi import FastAPI

    mini = FastAPI()
    mini.add_middleware(RateLimitMiddleware, max_requests_per_minute=2)

    @mini.get("/api/ping")
    def ping():
        return {"pong": True}

    with TestClient(mini) as mc:
        assert mc.get("/api/ping").status_code == 200
        assert mc.get("/api/ping").status_code == 200
        blocked = mc.get("/api/ping")
        assert blocked.status_code == 429
        assert "Retry-After" in blocked.headers
