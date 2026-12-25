"""Voice & Audio Playback (TTS) service with SHA-256 disk caching.

Provider chain:
  1. Disk Cache (`backend/audio_cache/`) — instant replay, zero duplicate API cost!
  2. Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`) — expressive primary teacher voice (WAV)
  3. gTTS (Google Translate TTS, free Python library) — MP3 for supported languages
  4. Browser Web Speech API (`SpeechSynthesis`) fallback signal — works 100% offline!
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import logging
from pathlib import Path

from app.config import LANGUAGE_MAP, settings
from app.services import gemini_service

logger = logging.getLogger(__name__)


def _cache_key(text: str, language: str, voice_style: str) -> str:
    digest = hashlib.sha256(
        f"{language}|{settings.GEMINI_TTS_MODEL}|{voice_style}|{text[:1200]}".encode("utf-8")
    ).hexdigest()
    return digest


def _read_cache(key: str) -> dict | None:
    if not settings.TTS_CACHE_ENABLED:
        return None
    cache_path = settings.TTS_CACHE_DIR / f"{key}.json"
    if not cache_path.exists():
        return None
    try:
        data = json.loads(cache_path.read_text(encoding="utf-8"))
        if data.get("audio_base64"):
            data["cached"] = True
            data["note"] = f"Instant replay from audio cache ({data.get('provider', 'cache')})."
            return data
    except Exception as exc:
        logger.warning("TTS cache read failed for %s: %s", key, exc)
    return None


def _write_cache(key: str, payload: dict) -> None:
    if not settings.TTS_CACHE_ENABLED or payload.get("mode") != "audio" or not payload.get("audio_base64"):
        return
    try:
        settings.TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        # Simple oldest-first eviction when over max files
        existing = sorted(settings.TTS_CACHE_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime)
        overflow = len(existing) - settings.TTS_CACHE_MAX_FILES + 1
        for old_file in existing[: max(0, overflow)]:
            try:
                old_file.unlink()
            except OSError:
                pass
        cache_path = settings.TTS_CACHE_DIR / f"{key}.json"
        to_store = {k: v for k, v in payload.items() if k != "cached"}
        cache_path.write_text(json.dumps(to_store), encoding="utf-8")
    except Exception as exc:
        logger.warning("TTS cache write failed: %s", exc)


def get_cache_stats() -> dict:
    if not settings.TTS_CACHE_DIR.exists():
        return {"enabled": settings.TTS_CACHE_ENABLED, "entries": 0}
    entries = len(list(settings.TTS_CACHE_DIR.glob("*.json")))
    return {"enabled": settings.TTS_CACHE_ENABLED, "entries": entries}


def synthesize_speech(text: str, language: str, voice_style: str) -> dict:
    lang = LANGUAGE_MAP.get(language, LANGUAGE_MAP["hi"])
    preferred = settings.TTS_PROVIDER
    key = _cache_key(text, language, voice_style)

    # 0. Check disk audio cache first (only when server-side audio provider enabled)
    if preferred in ("auto", "gemini", "gtts"):
        cached = _read_cache(key)
        if cached:
            return cached

    # 1. Try Gemini 3.8 Flash TTS when configured
    if preferred in ("auto", "gemini") and settings.has_gemini:
        try:
            res = gemini_service.gemini_tts(text, language, voice_style)
            if res:
                res["cached"] = False
                _write_cache(key, res)
                return res
        except Exception as exc:
            logger.warning("Gemini TTS failed, falling back: %s", exc)

    # 2. Try gTTS for supported Indic languages
    gtts_code = lang.get("gtts_code", "")
    if preferred in ("auto", "gtts") and gtts_code:
        try:
            from gtts import gTTS

            buf = io.BytesIO()
            tts = gTTS(text=text[:600], lang=gtts_code, slow=False)
            tts.write_to_fp(buf)
            audio_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
            res = {
                "mode": "audio",
                "provider": "gtts",
                "mime_type": "audio/mpeg",
                "audio_base64": audio_b64,
                "speech_lang": lang["speech_lang"],
                "note": f"Synthesized with gTTS ({gtts_code}).",
                "cached": False,
            }
            _write_cache(key, res)
            return res
        except Exception as exc:
            logger.info("gTTS unavailable or offline, using browser SpeechSynthesis: %s", exc)

    # 3. Graceful browser SpeechSynthesis fallback (works offline & for Ol Chiki / custom scripts)
    return {
        "mode": "browser",
        "provider": "browser-speech-synthesis",
        "mime_type": None,
        "audio_base64": None,
        "speech_lang": lang["speech_lang"],
        "note": (
            f"Playing via browser SpeechSynthesis ({lang['speech_lang']}). "
            "Set GEMINI_API_KEY in .env to unlock expressive Gemini 3.8 Flash TTS teacher voice!"
        ),
        "cached": False,
    }
