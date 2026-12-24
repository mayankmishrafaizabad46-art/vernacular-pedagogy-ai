# System Architecture & Gemini API Integration

## Modular AI Provider Chain

Every pedagogy operation routes through `backend/app/services/ai_provider.py`:

1. **Gemini API (`gemini_service.py`)** — Primary neural engine when `GEMINI_API_KEY` is configured:
   - Uses `google-genai >= 3.8.0` and the **Interactions API** (`client.interactions.create`).
   - Text model: `gemini-helium` with Pydantic JSON Schema `response_format` (`type: "text"`, `mime_type: "application/json"`, `schema: ...`).
   - TTS model: `gemini-3.8-flash-tts` on `v1beta` with `speech_metadata` style annotation and prebuilt voice `Kore`.
2. **Bhashini ULCA / Dhruva API** — Optional translation hook when `BHASHINI_USER_ID` & `BHASHINI_API_KEY` are set.
3. **IndicTrans2 REST Hook** — Optional self-hosted endpoint via `INDICTRANS2_ENDPOINT`.
4. **Local Smart Fallback (`local_fallback.py`)** — Zero-key curated multilingual vocabulary bank, stories, real-life examples, flashcards, and quizzes covering Hindi, Santhali (Ol Chiki), Mundari, Bhojpuri, Bengali, Marathi, and Tamil.

## Audio Playback (TTS) Chain

`backend/app/services/tts_service.py`:
1. `gemini-3.8-flash-tts` (returns base64 `audio/wav`)
2. `gTTS` (returns base64 `audio/mpeg` for languages supported by gTTS)
3. Browser `SpeechSynthesis` API fallback (`mode: "browser"` with BCP-47 `speech_lang` hint)
