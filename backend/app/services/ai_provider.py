"""Modular AI Provider Orchestrator.

Supports:
  - Gemini API (google-genai SDK, Gemini Helium structured outputs)
  - Bhashini ULCA / Dhruva NMT API (translate, simplify stories/cards, and quiz localization!)
  - Self-hosted IndicTrans2 REST endpoint (translate, simplify, and quiz localization!)
  - Rich local smart fallback (zero paid keys required!)
"""
from __future__ import annotations

import logging
import httpx

from app.config import LANGUAGE_MAP, settings
from app.services import gemini_service, local_fallback

logger = logging.getLogger(__name__)


def get_provider_status() -> dict:
    from app.services.tts_service import get_cache_stats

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
        "rate_limit_per_minute": settings.RATE_LIMIT_PER_MINUTE,
        "tts_cache": get_cache_stats(),
        "auth_enabled": True,
        "offline_ready": True,
    }


def _try_bhashini_translate_raw(text: str, source_lang: str, target_lang: str) -> str | None:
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
        return translated or None


def _try_indictrans2_translate_raw(text: str, source_lang: str, target_lang: str) -> str | None:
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
        return data.get("translated_text") or data.get("translation") or None


def _translate_via_nmt_hook(text: str, source_lang: str, target_lang: str, preferred: str) -> tuple[str, str] | None:
    """Try configured Bhashini or IndicTrans2 translation hook, returning (translated_text, provider_name)."""
    if preferred in ("auto", "bhashini") and settings.has_bhashini:
        try:
            out = _try_bhashini_translate_raw(text, source_lang, target_lang)
            if out:
                return out, "bhashini"
        except Exception as exc:
            logger.warning("Bhashini translation failed, falling back: %s", exc)

    if preferred in ("auto", "indictrans2") and settings.has_indictrans2:
        try:
            out = _try_indictrans2_translate_raw(text, source_lang, target_lang)
            if out:
                return out, "indictrans2"
        except Exception as exc:
            logger.warning("IndicTrans2 translation failed, falling back: %s", exc)
    return None


def translate_lesson(
    text: str, source_language: str, target_language: str, grade_level: str
) -> dict:
    preferred = settings.AI_PROVIDER

    if preferred in ("auto", "gemini") and settings.has_gemini:
        try:
            return gemini_service.gemini_translate(text, source_language, target_language, grade_level)
        except Exception as exc:
            logger.warning("Gemini translation failed, falling back: %s", exc)

    nmt = _translate_via_nmt_hook(text, source_language, target_language, preferred)
    if nmt:
        translated, provider_name = nmt
        lang_info = LANGUAGE_MAP.get(target_language, LANGUAGE_MAP["hi"])
        key_words = local_fallback.extract_key_words(text, target_language, limit=5)
        return {
            "translated_text": translated,
            "transliteration": " • ".join(w["transliteration"] for w in key_words[:4]),
            "cultural_note": f"Translated via {provider_name.title()} into {lang_info['name']}.",
            "key_words": key_words,
            "provider": provider_name,
        }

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

    base = local_fallback.local_simplify(topic, grade_level, target_language, flashcard_count)

    # Upgrade story text, moral & examples via Bhashini / IndicTrans2 when configured
    nmt_story = _translate_via_nmt_hook(base["story_english"] or topic, "en", target_language, preferred)
    if nmt_story:
        translated_story, provider_name = nmt_story
        base["story_text"] = translated_story
        nmt_moral = _translate_via_nmt_hook(base["moral"], "en", target_language, preferred)
        if nmt_moral:
            base["moral"] = nmt_moral[0]
        base["provider"] = f"{provider_name}+local-cards"

    return base


def generate_quiz(
    topic: str, grade_level: str, target_language: str, question_count: int = 4
) -> dict:
    preferred = settings.AI_PROVIDER

    if preferred in ("auto", "gemini") and settings.has_gemini:
        try:
            return gemini_service.gemini_quiz(topic, grade_level, target_language, question_count)
        except Exception as exc:
            logger.warning("Gemini quiz generation failed, falling back: %s", exc)

    base = local_fallback.local_quiz(topic, grade_level, target_language, question_count)

    # Localize quiz question prompts & explanations via Bhashini / IndicTrans2 when configured
    used_provider = None
    for q in base["questions"]:
        src = q.get("question_english") or q["question"]
        nmt_q = _translate_via_nmt_hook(src, "en", target_language, preferred)
        if nmt_q:
            q["question"], used_provider = nmt_q
            nmt_exp = _translate_via_nmt_hook(q["explanation"], "en", target_language, preferred)
            if nmt_exp:
                q["explanation"] = nmt_exp[0]
    if used_provider:
        base["provider"] = f"{used_provider}+local-quiz"

    return base
