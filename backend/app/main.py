"""FastAPI application entrypoint for Vernacular Pedagogy AI."""
from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.middleware import RateLimitMiddleware
from app.routers import auth, crud, pedagogy
from app.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure database schema and friendly sample data exist on startup
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "AI-Powered Vernacular Pedagogy and Real-Time Translation Tool for "
        "Mother Tongue-Based Primary Education (Nursery to Class 5). "
        "Powered by modular Gemini API (Helium + 3.8 Flash TTS), Bhashini, IndicTrans2, "
        "and smart offline fallbacks."
    ),
    lifespan=lifespan,
)

app.add_middleware(RateLimitMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(pedagogy.router)
app.include_router(crud.router)


@app.get("/")
def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs",
        "health": "/api/health",
    }
