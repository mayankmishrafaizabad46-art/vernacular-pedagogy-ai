from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List
from dotenv import load_dotenv

# Resolve paths relative to project root: D:\vernacular-pedagogy-ai\
BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "database" / "pedagogy.db"

# Load .env from project root (if present) without crashing if absent
load_dotenv(PROJECT_ROOT / ".env")
load_dotenv(BACKEND_DIR / ".env")


class Settings:
    PROJECT_NAME: str = "BhashaMitra AI — Vernacular Pedagogy Studio"
    VERSION: str = "1.0.0"

    # AI / Translation Providers
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_TEXT_MODEL: str = os.getenv("GEMINI_TEXT_MODEL", "gemini-helium").strip() or "gemini-helium"
    GEMINI_TTS_MODEL: str = os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts").strip() or "gemini-3.8-flash-tts"
    GEMINI_TTS_VOICE: str = os.getenv("GEMINI_TTS_VOICE", "Kore").strip() or "Kore"

    BHASHINI_USER_ID: str = os.getenv("BHASHINI_USER_ID", "").strip()
    BHASHINI_API_KEY: str = os.getenv("BHASHINI_API_KEY", "").strip()
    BHASHINI_INFERENCE_URL: str = os.getenv(
        "BHASHINI_INFERENCE_URL",
        "https://dhruva-api.bhashini.gov.in/services/inference/pipeline",
    ).strip()

    INDICTRANS2_ENDPOINT: str = os.getenv("INDICTRANS2_ENDPOINT", "").strip()

    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "auto").strip().lower()
    TTS_PROVIDER: str = os.getenv("TTS_PROVIDER", "auto").strip().lower()

    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{DEFAULT_DB_PATH.as_posix()}",
    )

    # Server & CORS
    BACKEND_HOST: str = os.getenv("BACKEND_HOST", "127.0.0.1")
    BACKEND_PORT: int = int(os.getenv("BACKEND_PORT", "8000"))

    # Security, Auth & Production
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "dev-only-change-in-production-secret-key")
    JWT_EXPIRE_HOURS: int = int(os.getenv("JWT_EXPIRE_HOURS", "24"))
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "120"))
    TTS_CACHE_ENABLED: bool = os.getenv("TTS_CACHE_ENABLED", "true").strip().lower() in ("1", "true", "yes")
    TTS_CACHE_MAX_FILES: int = int(os.getenv("TTS_CACHE_MAX_FILES", "200"))
    TTS_CACHE_DIR: Path = BACKEND_DIR / "audio_cache"

    @property
    def cors_origins(self) -> List[str]:
        raw = os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
        )
        return [o.strip() for o in raw.split(",") if o.strip()]

    @property
    def has_gemini(self) -> bool:
        return bool(self.GEMINI_API_KEY)

    @property
    def has_bhashini(self) -> bool:
        return bool(self.BHASHINI_USER_ID and self.BHASHINI_API_KEY)

    @property
    def has_indictrans2(self) -> bool:
        return bool(self.INDICTRANS2_ENDPOINT)


settings = Settings()

SUPPORTED_LANGUAGES: List[Dict[str, str]] = [
    {
        "code": "hi",
        "name": "Hindi",
        "native_name": "हिन्दी",
        "script": "Devanagari",
        "region": "North & Central India",
        "bhashini_code": "hi",
        "gtts_code": "hi",
        "speech_lang": "hi-IN",
        "emoji": "🇮🇳",
        "color": "#FF6B6B",
    },
    {
        "code": "sat",
        "name": "Santhali",
        "native_name": "ᱥᱟᱱᱛᱟᱲᱤ",
        "script": "Ol Chiki",
        "region": "Jharkhand, Odisha & West Bengal",
        "bhashini_code": "sat",
        "gtts_code": "",
        "speech_lang": "hi-IN",
        "emoji": "🌿",
        "color": "#2ECC71",
    },
    {
        "code": "unr",
        "name": "Mundari",
        "native_name": "मुंडारी",
        "script": "Devanagari",
        "region": "Jharkhand & Odisha",
        "bhashini_code": "unr",
        "gtts_code": "hi",
        "speech_lang": "hi-IN",
        "emoji": "🌳",
        "color": "#1ABC9C",
    },
    {
        "code": "bho",
        "name": "Bhojpuri",
        "native_name": "भोजपुरी",
        "script": "Devanagari",
        "region": "Bihar, UP & Jharkhand",
        "bhashini_code": "bho",
        "gtts_code": "hi",
        "speech_lang": "hi-IN",
        "emoji": "🌻",
        "color": "#F39C12",
    },
    {
        "code": "bn",
        "name": "Bengali",
        "native_name": "বাংলা",
        "script": "Bengali",
        "region": "West Bengal & Tripura",
        "bhashini_code": "bn",
        "gtts_code": "bn",
        "speech_lang": "bn-IN",
        "emoji": "🌺",
        "color": "#9B59B6",
    },
    {
        "code": "mr",
        "name": "Marathi",
        "native_name": "मराठी",
        "script": "Devanagari",
        "region": "Maharashtra",
        "bhashini_code": "mr",
        "gtts_code": "mr",
        "speech_lang": "mr-IN",
        "emoji": "🧡",
        "color": "#E67E22",
    },
    {
        "code": "ta",
        "name": "Tamil",
        "native_name": "தமிழ்",
        "script": "Tamil",
        "region": "Tamil Nadu & Puducherry",
        "bhashini_code": "ta",
        "gtts_code": "ta",
        "speech_lang": "ta-IN",
        "emoji": "🐘",
        "color": "#3498DB",
    },
]

LANGUAGE_MAP: Dict[str, Dict[str, str]] = {lang["code"]: lang for lang in SUPPORTED_LANGUAGES}

SOURCE_LANGUAGES: List[Dict[str, str]] = [
    {"code": "en", "name": "English", "native_name": "English", "speech_lang": "en-IN"},
    {"code": "hi", "name": "Hindi", "native_name": "हिन्दी", "speech_lang": "hi-IN"},
]

GRADE_LEVELS: List[Dict[str, str]] = [
    {"id": "Nursery", "label": "Nursery", "age": "3–4 yrs", "emoji": "🐣", "style": "playful rhymes, 1-word sounds, big emojis"},
    {"id": "KG", "label": "KG", "age": "4–5 yrs", "emoji": "🦋", "style": "short joyful sentences and picture words"},
    {"id": "Class 1", "label": "Class 1", "age": "6–7 yrs", "emoji": "🌱", "style": "simple stories with everyday objects"},
    {"id": "Class 2", "label": "Class 2", "age": "7–8 yrs", "emoji": "🌻", "style": "relatable mini-stories and easy questions"},
    {"id": "Class 3", "label": "Class 3", "age": "8–9 yrs", "emoji": "🚀", "style": "curious examples from home, farm, and school"},
    {"id": "Class 4", "label": "Class 4", "age": "9–10 yrs", "emoji": "🔬", "style": "clear explanations with fun facts"},
    {"id": "Class 5", "label": "Class 5", "age": "10–11 yrs", "emoji": "🌟", "style": "conceptual clarity with real-world connections"},
]

GRADE_MAP: Dict[str, Dict[str, str]] = {g["id"]: g for g in GRADE_LEVELS}

SAMPLE_TOPICS: List[Dict[str, str]] = [
    {"id": "water-cycle", "title": "Water Cycle & Rain", "prompt": "The sun warms water in rivers and ponds. Water rises as vapor, forms clouds, and falls back as rain to help plants grow.", "emoji": "🌧️", "grade": "Class 3"},
    {"id": "colors-fruits", "title": "Colors & Fruits", "prompt": "Mango is yellow and sweet. Apple is red and crunchy. Guava is green and full of vitamins.", "emoji": "🥭", "grade": "Nursery"},
    {"id": "counting-numbers", "title": "Counting 1 to 5", "prompt": "One sun shines in the sky. Two birds sing on a tree. Three flowers bloom in the garden. Four fish swim in the pond. Five friends play together.", "emoji": "🔢", "grade": "KG"},
    {"id": "parts-of-plant", "title": "Parts of a Plant", "prompt": "Roots drink water from the soil. The stem holds the plant straight. Leaves make food using sunlight. Flowers make seeds for new plants.", "emoji": "🌿", "grade": "Class 2"},
    {"id": "healthy-habits", "title": "Clean Hands, Happy Kids", "prompt": "Wash your hands with soap before eating and after playing. Brush your teeth every morning and night to stay strong and healthy.", "emoji": "🧼", "grade": "Class 1"},
    {"id": "seasons-india", "title": "Seasons of India", "prompt": "Summer is sunny and hot. Monsoon brings cool rain and green fields. Winter is chilly in the morning and pleasant in the afternoon.", "emoji": "🌈", "grade": "Class 4"},
    {"id": "solar-system", "title": "Sun, Earth & Moon", "prompt": "The Earth moves around the Sun once every year. The Moon shines at night by reflecting sunlight. Day and night happen because Earth spins.", "emoji": "🌍", "grade": "Class 5"},
    {"id": "sharing-kindness", "title": "Sharing & Kindness", "prompt": "When we share our food, toys, and books with friends, everyone smiles and learns together happily.", "emoji": "🤝", "grade": "KG"},
]
