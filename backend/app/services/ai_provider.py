"""Modular AI Provider Orchestrator.

Supports:
  - Gemini API (google-genai SDK, Gemini Helium structured outputs)
  - Bhashini ULCA / Dhruva NMT API (when BHASHINI_* keys configured)
  - Self-hosted IndicTrans2 REST endpoint (when INDICTRANS2_ENDPOINT configured)
  - Rich local smart fallback (zero paid keys required!)
"""
from __future__ import annotations

import logging
import httpx

from app.config import LANGUAGE_MAP, settings
from app.services import gemini_service, local_fallback

logger = logging.getLogger(__name__)


def get_provider_status() -> dict:
    active_text = "local-smart"
    if settings.AI_PROVIDER in ("auto", "gemini") and settings.has_gemini:
        active_text = f"gemini ({settings.GEMINI_TEXT_MODEL})"
    elif settings.AI_PROVIDER in ("auto", "bhashini") and settings.has_bhashini:
        active_text = "bhashini"
    elif settings.AI_PROVIDER in ("auto", "indictrans2") and settings.has_indictrans2:
        active_text = "indictrans2"

    active_tts = "browser-speech"
    if settings.TTS_PROVIDER in ("auto", "gemini") and settings.has_gemini:
        active_tts = f"gemini ({settings.GEMINI_TTS_MODEL})"
    elif settings.TTS_PROVIDER in ("auto", "gtts"):
        try:
            import gtts  # noqa: F401
            active_tts = "gtts (+ browser fallback)"
        except ImportError:
            active_tts = "browser-speech"

    return {
        "active_text_provider": active_text,
        "active_tts_provider": active_tts,
        "gemini_configured": settings.has_gemini,
        "gemini_text_model": settings.GEMINI_TEXT_MODEL,
        "gemini_tts_model": settings.GEMINI_TTS_MODEL,
        "bhashini_configured": settings.has_bhashini,
        "indictrans2_configured": settings.has_indictrans2,
        "offline_ready": True,
    }


def _try_bhashini_translate(text: str, source_lang: str, target_lang: str) -> dict | None:
    if not settings.has_bhashini:
        return None
    lang_info = LANGUAGE_MAP.get(target_lang, LANGUAGE_MAP["hi"])
    payload = {
        "pipelineTasks": [
            {
                "taskType": "translation",
                "config": {
                    "language": {
                        "sourceLanguage": source_lang,
                        "targetLanguage": lang_info.get("bhashini_code", target_lang),
                    }
                },
            }
        ],
        "inputData": {"input": [{"source": text}]},
    }
    headers = {
        "userID": settings.BHASHINI_USER_ID,
        "ulcaApiKey": settings.BHASHINI_API_KEY,
        "Content-Type": "application/json",
    }
    with httpx.Client(timeout=15.0) as client:
        resp = client.post(settings.BHASHINI_INFERENCE_URL, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        translated = (
            data.get("pipelineResponse", [{}])[0]
            .get("output", [{}])[0]
            .get("target", "")
        )
        if not translated:
            return None
        key_words = local_fallback.extract_key_words(text, target_lang, limit=5)
        return {
            "translated_text": translated,
            "transliteration": " • ".join(w["transliteration"] for w in key_words[:4]),
            "cultural_note": f"Translated via Bhashini Dhruva API into {lang_info['name']}.",
            "key_words": key_words,
            "provider": "bhashini",
        }


def _try_indictrans2_translate(text: str, source_lang: str, target_lang: str) -> dict | None:
    if not settings.has_indictrans2:
        return None
    payload = {
        "text": text,
        "source_language": source_lang,
        "target_language": target_lang,
    }
    with httpx.Client(timeout=15.0) as client:
        resp = client.post(settings.INDICTRANS2_ENDPOINT, json=payload)
        resp.raise_for_status()
        data = resp.json()
        translated = data.get("translated_text") or data.get("translation")
        if not translated:
            return None
        key_words = local_fallback.extract_key_words(text, target_lang, limit=5)
        return {
            "translated_text": translated,
            "transliteration": data.get("transliteration", ""),
            "cultural_note": "Translated via IndicTrans2 endpoint.",
            "key_words": key_words,
            "provider": "indictrans2",
        }


def translate_lesson(
    text: str, source_language: str, target_language: str, grade_level: str
) -> dict:
    preferred = settings.AI_PROVIDER

    if preferred in ("auto", "gemini") and settings.has_gemini:
        try:
            return gemini_service.gemini_translate(text, source_language, target_language, grade_level)
        except Exception as exc:
            logger.warning("Gemini translation failed, falling back: %s", exc)

    if preferred in ("auto", "bhashini") and settings.has_bhashini:
        try:
            res = _try_bhashini_translate(text, source_language, target_language)
            if res:
                return res
        except Exception as exc:
            logger.warning("Bhashini translation failed, falling back: %s", exc)

    if preferred in ("auto", "indictrans2") and settings.has_indictrans2:
        try:
            res = _try_indictrans2_translate(text, source_language, target_language)
            if res:
                return res
        except Exception as exc:
            logger.warning("IndicTrans2 translation failed, falling back: %s", exc)

    return local_fallback.local_translate(text, source_language, target_language, grade_level)


def simplify_concept(
    topic: str, grade_level: str, target_language: str, flashcard_count: int = 4
) -> dict:
    preferred = settings.AI_PROVIDER

    if preferred in ("auto", "gemini") and settings.has_gemini:
        try:
            return gemini_service.gemini_simplify(topic, grade_level, target_language, flashcard_count)
        except Exception as exc:
            logger.warning("Gemini simplifier failed, falling back: %s", exc)

    return local_fallback.local_simplify(topic, grade_level, target_language, flashcard_count)


def generate_quiz(
    topic: str, grade_level: str, target_language: str, question_count: int = 4
) -> dict:
    preferred = settings.AI_PROVIDER

    if preferred in ("auto", "gemini") and settings.has_gemini:
        try:
            return gemini_service.gemini_quiz(topic, grade_level, target_language, question_count)
        except Exception as exc:
            logger.warning("Gemini quiz generation failed, falling back: %s", exc)

    return local_fallback.local_quiz(topic, grade_level, target_language, question_count)
