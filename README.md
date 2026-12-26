# 🦚 BhashaMitra AI — Vernacular Pedagogy & Real-Time Translation Studio

**AI-Powered Vernacular Pedagogy and Real-Time Translation Tool for Mother Tongue-Based Primary Education (Nursery to Class 5)**

[![Live Interactive Demo](https://img.shields.io/badge/🚀%20OPEN%20LIVE%20DEMO-Click%20Here%20to%20Try-FF8C42?style=for-the-badge)](https://mayankmishrafaizabad46-art.github.io/vernacular-pedagogy-ai/)
[![GitHub Pages](https://img.shields.io/badge/Hosted%20on-GitHub%20Pages-22C55E?style=for-the-badge)](https://mayankmishrafaizabad46-art.github.io/vernacular-pedagogy-ai/)
[![FastAPI + React](https://img.shields.io/badge/Stack-FastAPI%20%2B%20React%20%2B%20Gemini-38BDF8?style=for-the-badge)](#%EF%B8%8F-architecture)

> **👉 Try it instantly (1 click, no setup):** **https://mayankmishrafaizabad46-art.github.io/vernacular-pedagogy-ai/**  
> *(The GitHub Pages link runs in **Interactive Browser Demo Mode** with all 7 languages, stories, 3D flip flashcards, confetti quizzes, browser voice audio, and `localStorage` persistence. Clone & run the FastAPI backend locally—or deploy via `render.yaml`—for full SQLite DB, JWT Auth, TTS disk caching, Alembic migrations, and live Gemini API / Bhashini / IndicTrans2!)*

Built for joyful Indian classrooms aligned with **NEP 2020**, enabling teachers to teach in Hindi or English while young learners understand lessons, listen to warm audio, flip visual flashcards, and play confetti-filled quizzes in **7 Indian mother tongues**:

- **Hindi** (`हिन्दी` — Devanagari)
- **Santhali** (`ᱥᱟᱱᱛᱟᱲᱤ` — Ol Chiki)
- **Mundari** (`मुंडारी` — Devanagari)
- **Bhojpuri** (`भोजपुरी` — Devanagari)
- **Bengali** (`বাংলা` — Bengali)
- **Marathi** (`मराठी` — Devanagari)
- **Tamil** (`தமிழ்` — Tamil)

---

## ✨ Core Features

1. **🌐 Real-Time Lesson Translator** — Side-by-side Teacher Input (typing **or voice mic**) → Instant mother-tongue translation with phonetic pronunciation guide, cultural classroom tips, and tappable magic word cards.
2. **🔊 Voice & Audio Playback (TTS)** — One-click audio playback using a 3-tier chain: **Gemini 3.8 Flash TTS** (`gemini-3.8-flash-tts`, expressive warm teacher voice) → **gTTS** → offline **Browser SpeechSynthesis** fallback.
3. **📖 Vernacular Concept Simplifier (Nursery – Class 5)** — Converts any lesson topic into an age-appropriate short story, 3 relatable home/village examples, and **interactive 3D flip flashcards** with mastery star toggles.
4. **🎮 Interactive Micro-Quiz** — Auto-generates 3–5 playful MCQs in the target language with instant feedback, **celebratory confetti & stars**, and warm 1-line explanations.
5. **📚 Teacher & Student History (SQLite)** — Full CRUD persistence for translated lessons, flashcards, story packs, and quiz scoreboards with search, language/grade filters, and favorites.

### 🌟 Featured Gemini API Integration
Uses the **official current `google-genai` SDK (>= 3.8.0)** and the modern **Interactions API** (`client.interactions.create`):
- **`gemini-helium`** with Pydantic JSON Schema `response_format` for reliable structured translations, age-calibrated stories, visual flashcards, and MCQs.
- **`gemini-3.8-flash-tts`** (`v1beta`) with `speech_metadata` style annotations (`"warm, joyful, gentle primary school teacher speaking clearly and slowly"`) for natural classroom audio.
- **Zero-key ready:** Works out-of-the-box with a rich **local smart fallback** across all 7 languages and Nursery–Class 5 grades. Add `GEMINI_API_KEY` in `.env` anytime to unlock live neural generation & TTS.

---

## 🏗️ Architecture

```
D:\vernacular-pedagogy-ai\
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entrypoint, CORS, startup seed
│   │   ├── config.py            # Env config, 7 languages, Nursery–Class 5 metadata
│   │   ├── database.py          # SQLAlchemy + SQLite engine
│   │   ├── models.py            # Lesson, StoryPack, Flashcard, QuizAttempt ORM
│   │   ├── schemas.py           # Pydantic v2 request/response models
│   │   ├── seed.py              # Pre-loaded Nursery–Class 5 demo data
│   │   ├── routers/
│   │   │   ├── pedagogy.py      # /translate, /simplify, /quiz/*, /tts, /meta, /health
│   │   │   └── crud.py          # Full CRUD for /lessons, /flashcards, /stories, /stats
│   │   └── services/
│   │       ├── ai_provider.py   # Modular chain: Gemini → Bhashini → IndicTrans2 → Local
│   │       ├── gemini_service.py# Official google-genai Interactions API & 3.8 TTS
│   │       ├── local_fallback.py# Rich offline dictionary, stories, cards & quizzes
│   │       └── tts_service.py   # Gemini TTS → gTTS → Browser SpeechSynthesis
│   ├── tests/test_api.py        # Automated pytest suite
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Header, AI status badge, 4 big visual nav cards
│   │   ├── components/          # SelectorBar, 3D FlashcardTile
│   │   ├── pages/               # TranslatePage, StoryFlashcardsPage, QuizPage, SavedLessonsPage
│   │   └── services/            # api.js, audio.js (server + browser TTS)
│   ├── package.json
│   ├── vite.config.js
│   └── Dockerfile
├── database/                    # SQLite storage (pedagogy.db created on startup)
├── docs/ARCHITECTURE.md         # System design & API provider notes
├── docker-compose.yml
└── .env.example
```

---

## 📸 Screenshots

### 1. Mitra Peacock Hero Banner & Classroom Controls
![BhashaMitra AI Hero Banner](docs/screenshot-hero.png)

### 2. Story Studio & Interactive 3D Flip Flashcards (Printable!)
![Story and 3D Flip Flashcards](docs/screenshot-flashcards.png)

### 3. Saved Lessons, Stats & Quiz Scoreboard
![Saved Lessons and Quiz Scoreboard](docs/screenshot-saved.png)

---

## 🔌 REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service, DB & active AI/TTS provider status |
| `GET` | `/api/meta` | Supported languages, grade levels, sample topics |
| `GET` | `/api/stats` | Dashboard counters (lessons, flashcards, stars) |
| `POST` | `/api/translate` | Translate lesson & optionally save to SQLite |
| `POST` | `/api/simplify` | Generate story, real-life examples & flashcards |
| `POST` | `/api/quiz/generate` | Generate 3–5 playful MCQs in target language |
| `POST` | `/api/quiz/submit` | Save quiz answers, score & stars earned |
| `POST` | `/api/tts` | Synthesize audio (`gemini-3.8-flash-tts` / `gTTS` / browser fallback) |
| `GET/POST` | `/api/lessons` | List (filtered/searchable) or create lessons |
| `GET/PUT/DELETE` | `/api/lessons/{id}` | Retrieve, update (e.g. favorite), or delete a lesson |
| `GET/POST` | `/api/flashcards` | List or create flashcards |
| `PATCH/DELETE` | `/api/flashcards/{id}` | Toggle mastery or delete flashcard |
| `GET/DELETE` | `/api/stories` / `/{id}` | List or delete saved story packs |
| `GET/DELETE` | `/api/quiz/history` / `/{id}` | List or delete quiz attempt history |

Interactive Swagger docs: **http://127.0.0.1:8000/docs**

---

## 🚀 Local Setup & Usage

### 1. Optional API Keys
```bash
copy .env.example .env
# Add GEMINI_API_KEY=... (optional — works without any keys!)
```

### 2. Backend (FastAPI + SQLite)
```bash
cd D:\vernacular-pedagogy-ai\backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Frontend (React + Vite + Tailwind CSS)
```bash
cd D:\vernacular-pedagogy-ai\frontend
npm install
npm run dev
```

Open **http://127.0.0.1:5173** in your browser!

### 4. Run Automated Tests
```bash
cd D:\vernacular-pedagogy-ai\backend
.venv\Scripts\pytest -v
```

### 5. Database Migrations (Alembic)
```bash
cd D:\vernacular-pedagogy-ai\backend
.venv\Scripts\alembic.exe upgrade head
```

### 6. Docker Compose (Optional)
```bash
cd D:\vernacular-pedagogy-ai
docker compose up --build
```

### 7. Cloud Deployment (Render + Vercel / Railway)
Ready-to-use deployment blueprints are included in the repository:
- **Backend (Render):** Push repo → on [Render](https://render.com) click **New → Blueprint** and select this repo. [`render.yaml`](render.yaml) auto-runs `alembic upgrade head`, starts FastAPI on `$PORT`, mounts a persistent SQLite disk, and generates `JWT_SECRET_KEY`. Set `GEMINI_API_KEY` (and optional `BHASHINI_*` / `INDICTRANS2_ENDPOINT`) in Render's Environment dashboard.
- **Backend Alternative (Railway):** [`railway.json`](railway.json) and [`backend/Procfile`](backend/Procfile) are preconfigured.
- **Frontend (Vercel):** Import the repo on [Vercel](https://vercel.com), set **Root Directory** to `frontend`, and set env var `VITE_API_BASE_URL=https://<your-render-backend>.onrender.com/api`. [`frontend/vercel.json`](frontend/vercel.json) handles SPA routing automatically.

### 8. Production Features Included
- **Optional JWT Auth:** `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me` (PBKDF2-HMAC password hashing + HS256 JWT; classroom works openly in demo mode too!).
- **Rate Limiting:** Per-IP sliding-window middleware (`RATE_LIMIT_PER_MINUTE`, returns `429` + `Retry-After` + `X-RateLimit-Remaining`).
- **TTS Disk Audio Cache:** SHA-256 keyed cache inside `backend/audio_cache/` (`TTS_CACHE_ENABLED=true`) for instant replay with zero duplicate API cost.
- **Full Bhashini / IndicTrans2 Hooks:** Wired into `/api/translate`, `/api/simplify`, and `/api/quiz/generate`.
- **Alembic Migrations:** Versioned migrations (`0001_initial`, `0002_auth_users`).

---

## 📜 License
MIT License — Built for open educational impact across India.
