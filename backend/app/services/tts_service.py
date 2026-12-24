"""Voice & Audio Playback (TTS) service.

Provider chain:
  1. Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`) — expressive primary teacher voice (WAV)
  2. gTTS (Google Translate TTS, free Python library) — MP3 for supported languages
  3. Browser Web Speech API (`SpeechSynthesis`) fallback signal — works 100% offline!
"""
from __future__ import annotations

import base64
import io
import logging

from app.config import LANGUAGE_MAP, settings
from app.services import gemini_service

logger = logging.getLogger(__name__)


def synthesize_speech(text: str, language: str, voice_style: str) -> dict:
    lang = LANGUAGE_MAP.get(language, LANGUAGE_MAP["hi"])
    preferred = settings.TTS_PROVIDER

    # 1. Try Gemini 3.8 Flash TTS when configured
    if preferred in ("auto", "gemini") and settings.has_gemini:
        try:
            res = gemini_service.gemini_tts(text, language, voice_style)
            if res:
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
            return {
                "mode": "audio",
                "provider": "gtts",
                "mime_type": "audio/mpeg",
                "audio_base64": audio_b64,
                "speech_lang": lang["speech_lang"],
                "note": f"Synthesized with gTTS ({gtts_code}).",
            }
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
    }
