"""Core AI & Pedagogy API endpoints: translate, simplify, quiz, tts, meta, health."""
from __future__ import annotations

import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.auth import get_optional_user
from app.config import GRADE_LEVELS, LANGUAGE_MAP, SAMPLE_TOPICS, SOURCE_LANGUAGES, SUPPORTED_LANGUAGES
from app.database import get_db
from app.models import Flashcard, Lesson, QuizAttempt, StoryPack, User
from app.schemas import (
    FlashcardOut,
    QuizAttemptOut,
    QuizGenerateRequest,
    QuizGenerateResponse,
    QuizSubmitRequest,
    SimplifyRequest,
    SimplifyResponse,
    TranslateRequest,
    TranslateResponse,
    TTSRequest,
    TTSResponse,
)
from app.services import ai_provider, tts_service

router = APIRouter(prefix="/api", tags=["Pedagogy & AI"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Database error: {exc}") from exc
    return {
        "status": "ok",
        "database": db_status,
        "providers": ai_provider.get_provider_status(),
    }


@router.get("/meta")
def get_metadata():
    return {
        "languages": SUPPORTED_LANGUAGES,
        "source_languages": SOURCE_LANGUAGES,
        "grades": GRADE_LEVELS,
        "sample_topics": SAMPLE_TOPICS,
        "providers": ai_provider.get_provider_status(),
    }


@router.post("/translate", response_model=TranslateResponse)
def translate_endpoint(
    payload: TranslateRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    if payload.target_language not in LANGUAGE_MAP:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported target_language '{payload.target_language}'. Supported: {list(LANGUAGE_MAP.keys())}",
        )
    lang = LANGUAGE_MAP[payload.target_language]
    result = ai_provider.translate_lesson(
        text=payload.text,
        source_language=payload.source_language,
        target_language=payload.target_language,
        grade_level=payload.grade_level,
    )
    title = (payload.title or "").strip() or (payload.text.strip()[:48] + ("..." if len(payload.text.strip()) > 48 else ""))

    lesson_id = None
    if payload.save_to_db:
        lesson = Lesson(
            user_id=current_user.id if current_user else None,
            title=title,
            topic=title,
            grade_level=payload.grade_level,
            source_language=payload.source_language,
            target_language=payload.target_language,
            source_text=payload.text.strip(),
            translated_text=result["translated_text"],
            transliteration=result.get("transliteration", ""),
            cultural_note=result.get("cultural_note", ""),
            provider=result.get("provider", "local-smart"),
        )
        db.add(lesson)
        db.commit()
        db.refresh(lesson)
        lesson_id = lesson.id

    return TranslateResponse(
        lesson_id=lesson_id,
        title=title,
        source_language=payload.source_language,
        target_language=payload.target_language,
        target_language_name=lang["name"],
        target_native_name=lang["native_name"],
        grade_level=payload.grade_level,
        source_text=payload.text.strip(),
        translated_text=result["translated_text"],
        transliteration=result.get("transliteration", ""),
        cultural_note=result.get("cultural_note", ""),
        key_words=result.get("key_words", []),
        provider=result.get("provider", "local-smart"),
    )


@router.post("/simplify", response_model=SimplifyResponse)
def simplify_endpoint(
    payload: SimplifyRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    if payload.target_language not in LANGUAGE_MAP:
        raise HTTPException(status_code=400, detail="Unsupported target_language")

    result = ai_provider.simplify_concept(
        topic=payload.topic,
        grade_level=payload.grade_level,
        target_language=payload.target_language,
        flashcard_count=payload.flashcard_count,
    )

    story_pack_id = None
    saved_cards = []
    if payload.save_to_db:
        sp = StoryPack(
            user_id=current_user.id if current_user else None,
            lesson_id=payload.lesson_id,
            topic=payload.topic.strip(),
            grade_level=payload.grade_level,
            target_language=payload.target_language,
            title=result["title"],
            story_text=result["story_text"],
            story_english=result.get("story_english", ""),
            moral=result.get("moral", ""),
            real_life_examples_json=json.dumps(result.get("real_life_examples", []), ensure_ascii=False),
            provider=result.get("provider", "local-smart"),
        )
        db.add(sp)
        db.flush()
        story_pack_id = sp.id

        for fc in result.get("flashcards", []):
            row = Flashcard(
                user_id=current_user.id if current_user else None,
                lesson_id=payload.lesson_id,
                story_pack_id=sp.id,
                grade_level=payload.grade_level,
                target_language=payload.target_language,
                word_native=fc["word_native"],
                word_english=fc["word_english"],
                transliteration=fc.get("transliteration", ""),
                simple_meaning=fc.get("simple_meaning", ""),
                example_sentence=fc.get("example_sentence", ""),
                emoji=fc.get("emoji", "⭐"),
                color_theme=fc.get("color_theme", "amber"),
                mastered=False,
            )
            db.add(row)
            db.flush()
            saved_cards.append(FlashcardOut.model_validate(row))
        db.commit()
    else:
        from datetime import datetime, timezone

        now = datetime.now(timezone.utc)
        for idx, fc in enumerate(result.get("flashcards", [])):
            saved_cards.append(
                FlashcardOut(
                    id=-(idx + 1),
                    lesson_id=payload.lesson_id,
                    story_pack_id=None,
                    grade_level=payload.grade_level,
                    target_language=payload.target_language,
                    word_native=fc["word_native"],
                    word_english=fc["word_english"],
                    transliteration=fc.get("transliteration", ""),
                    simple_meaning=fc.get("simple_meaning", ""),
                    example_sentence=fc.get("example_sentence", ""),
                    emoji=fc.get("emoji", "⭐"),
                    color_theme=fc.get("color_theme", "amber"),
                    mastered=False,
                    created_at=now,
                )
            )

    return SimplifyResponse(
        story_pack_id=story_pack_id,
        topic=payload.topic.strip(),
        grade_level=payload.grade_level,
        target_language=payload.target_language,
        title=result["title"],
        story_text=result["story_text"],
        story_english=result.get("story_english", ""),
        moral=result.get("moral", ""),
        real_life_examples=result.get("real_life_examples", []),
        flashcards=saved_cards,
        provider=result.get("provider", "local-smart"),
    )


@router.post("/quiz/generate", response_model=QuizGenerateResponse)
def quiz_generate_endpoint(payload: QuizGenerateRequest):
    if payload.target_language not in LANGUAGE_MAP:
        raise HTTPException(status_code=400, detail="Unsupported target_language")
    result = ai_provider.generate_quiz(
        topic=payload.topic,
        grade_level=payload.grade_level,
        target_language=payload.target_language,
        question_count=payload.question_count,
    )
    return QuizGenerateResponse(
        topic=payload.topic.strip(),
        grade_level=payload.grade_level,
        target_language=payload.target_language,
        questions=result["questions"],
        provider=result.get("provider", "local-smart"),
    )


@router.post("/quiz/submit", response_model=QuizAttemptOut)
def quiz_submit_endpoint(
    payload: QuizSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    total = len(payload.answers)
    if total == 0:
        raise HTTPException(status_code=400, detail="Quiz answers cannot be empty")
    correct = sum(1 for a in payload.answers if a.is_correct)
    pct = round((correct / total) * 100.0, 1)
    # Generous joyful star system for Nursery–Class 5!
    stars = max(1, correct + (1 if correct == total else 0))

    attempt = QuizAttempt(
        user_id=current_user.id if current_user else None,
        lesson_id=payload.lesson_id,
        student_name=(payload.student_name or (current_user.name if current_user else "Little Explorer")).strip(),
        topic=payload.topic.strip(),
        grade_level=payload.grade_level,
        target_language=payload.target_language,
        total_questions=total,
        correct_answers=correct,
        score_percent=pct,
        stars_earned=stars,
        answers_json=json.dumps([a.model_dump() for a in payload.answers], ensure_ascii=False),
        provider=payload.provider,
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return QuizAttemptOut.model_validate(attempt)


@router.post("/tts", response_model=TTSResponse)
def tts_endpoint(payload: TTSRequest):
    if payload.language not in LANGUAGE_MAP:
        raise HTTPException(status_code=400, detail="Unsupported language")
    result = tts_service.synthesize_speech(
        text=payload.text,
        language=payload.language,
        voice_style=payload.voice_style,
    )
    return TTSResponse(**result)
