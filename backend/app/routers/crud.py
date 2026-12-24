"""Full CRUD APIs for Lessons, Flashcards, Story Packs, Quiz History, and Dashboard Stats."""
from __future__ import annotations

import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Flashcard, Lesson, QuizAttempt, StoryPack
from app.schemas import (
    FlashcardCreate,
    FlashcardOut,
    FlashcardUpdate,
    LessonCreate,
    LessonOut,
    LessonUpdate,
    QuizAttemptOut,
    StatsOut,
    StoryPackOut,
)

router = APIRouter(prefix="/api", tags=["History & CRUD"])


# ---------- Dashboard Stats ----------
@router.get("/stats", response_model=StatsOut)
def get_stats(db: Session = Depends(get_db)):
    total_lessons = db.query(func.count(Lesson.id)).scalar() or 0
    favorite_lessons = db.query(func.count(Lesson.id)).filter(Lesson.is_favorite.is_(True)).scalar() or 0
    total_flashcards = db.query(func.count(Flashcard.id)).scalar() or 0
    mastered_flashcards = db.query(func.count(Flashcard.id)).filter(Flashcard.mastered.is_(True)).scalar() or 0
    total_stories = db.query(func.count(StoryPack.id)).scalar() or 0
    total_quizzes = db.query(func.count(QuizAttempt.id)).scalar() or 0
    total_stars = db.query(func.coalesce(func.sum(QuizAttempt.stars_earned), 0)).scalar() or 0
    avg_score = db.query(func.coalesce(func.avg(QuizAttempt.score_percent), 0.0)).scalar() or 0.0
    langs = {
        r[0]
        for r in db.query(Lesson.target_language).distinct().all()
    }
    return StatsOut(
        total_lessons=int(total_lessons),
        favorite_lessons=int(favorite_lessons),
        total_flashcards=int(total_flashcards),
        mastered_flashcards=int(mastered_flashcards),
        total_stories=int(total_stories),
        total_quizzes=int(total_quizzes),
        total_stars=int(total_stars),
        average_score=round(float(avg_score), 1),
        languages_used=len(langs),
    )


# ---------- Lessons CRUD ----------
@router.get("/lessons", response_model=List[LessonOut])
def list_lessons(
    grade_level: Optional[str] = Query(None),
    target_language: Optional[str] = Query(None),
    favorite: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Lesson)
    if grade_level:
        q = q.filter(Lesson.grade_level == grade_level)
    if target_language:
        q = q.filter(Lesson.target_language == target_language)
    if favorite is not None:
        q = q.filter(Lesson.is_favorite.is_(favorite))
    if search:
        term = f"%{search.strip()}%"
        q = q.filter(
            (Lesson.title.ilike(term))
            | (Lesson.source_text.ilike(term))
            | (Lesson.translated_text.ilike(term))
        )
    return q.order_by(Lesson.created_at.desc()).all()


@router.get("/lessons/{lesson_id}", response_model=LessonOut)
def get_lesson(lesson_id: int, db: Session = Depends(get_db)):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.post("/lessons", response_model=LessonOut, status_code=201)
def create_lesson(payload: LessonCreate, db: Session = Depends(get_db)):
    lesson = Lesson(
        title=payload.title.strip(),
        topic=(payload.topic or payload.title).strip(),
        grade_level=payload.grade_level,
        source_language=payload.source_language,
        target_language=payload.target_language,
        source_text=payload.source_text.strip(),
        translated_text=payload.translated_text.strip(),
        transliteration=payload.transliteration,
        cultural_note=payload.cultural_note,
        provider=payload.provider,
        is_favorite=payload.is_favorite,
    )
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.put("/lessons/{lesson_id}", response_model=LessonOut)
def update_lesson(lesson_id: int, payload: LessonUpdate, db: Session = Depends(get_db)):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(lesson, field, value)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.delete("/lessons/{lesson_id}")
def delete_lesson(lesson_id: int, db: Session = Depends(get_db)):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    db.delete(lesson)
    db.commit()
    return {"deleted": True, "id": lesson_id}


# ---------- Flashcards CRUD ----------
@router.get("/flashcards", response_model=List[FlashcardOut])
def list_flashcards(
    grade_level: Optional[str] = Query(None),
    target_language: Optional[str] = Query(None),
    lesson_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Flashcard)
    if grade_level:
        q = q.filter(Flashcard.grade_level == grade_level)
    if target_language:
        q = q.filter(Flashcard.target_language == target_language)
    if lesson_id is not None:
        q = q.filter(Flashcard.lesson_id == lesson_id)
    return q.order_by(Flashcard.created_at.desc()).all()


@router.post("/flashcards", response_model=FlashcardOut, status_code=201)
def create_flashcard(payload: FlashcardCreate, db: Session = Depends(get_db)):
    card = Flashcard(**payload.model_dump())
    db.add(card)
    db.commit()
    db.refresh(card)
    return card


@router.patch("/flashcards/{card_id}", response_model=FlashcardOut)
def update_flashcard(card_id: int, payload: FlashcardUpdate, db: Session = Depends(get_db)):
    card = db.query(Flashcard).filter(Flashcard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Flashcard not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(card, field, value)
    db.commit()
    db.refresh(card)
    return card


@router.delete("/flashcards/{card_id}")
def delete_flashcard(card_id: int, db: Session = Depends(get_db)):
    card = db.query(Flashcard).filter(Flashcard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Flashcard not found")
    db.delete(card)
    db.commit()
    return {"deleted": True, "id": card_id}


# ---------- Story Packs ----------
@router.get("/stories", response_model=List[StoryPackOut])
def list_stories(
    grade_level: Optional[str] = Query(None),
    target_language: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(StoryPack)
    if grade_level:
        q = q.filter(StoryPack.grade_level == grade_level)
    if target_language:
        q = q.filter(StoryPack.target_language == target_language)
    rows = q.order_by(StoryPack.created_at.desc()).all()
    out = []
    for r in rows:
        try:
            examples = json.loads(r.real_life_examples_json or "[]")
        except json.JSONDecodeError:
            examples = []
        out.append(
            StoryPackOut(
                id=r.id,
                lesson_id=r.lesson_id,
                topic=r.topic,
                grade_level=r.grade_level,
                target_language=r.target_language,
                title=r.title,
                story_text=r.story_text,
                story_english=r.story_english or "",
                moral=r.moral or "",
                real_life_examples=examples,
                provider=r.provider,
                created_at=r.created_at,
            )
        )
    return out


@router.delete("/stories/{story_id}")
def delete_story(story_id: int, db: Session = Depends(get_db)):
    sp = db.query(StoryPack).filter(StoryPack.id == story_id).first()
    if not sp:
        raise HTTPException(status_code=404, detail="Story pack not found")
    db.delete(sp)
    db.commit()
    return {"deleted": True, "id": story_id}


# ---------- Quiz History ----------
@router.get("/quiz/history", response_model=List[QuizAttemptOut])
def list_quiz_history(
    target_language: Optional[str] = Query(None),
    grade_level: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(QuizAttempt)
    if target_language:
        q = q.filter(QuizAttempt.target_language == target_language)
    if grade_level:
        q = q.filter(QuizAttempt.grade_level == grade_level)
    return q.order_by(QuizAttempt.created_at.desc()).all()


@router.delete("/quiz/history/{attempt_id}")
def delete_quiz_attempt(attempt_id: int, db: Session = Depends(get_db)):
    row = db.query(QuizAttempt).filter(QuizAttempt.id == attempt_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Quiz attempt not found")
    db.delete(row)
    db.commit()
    return {"deleted": True, "id": attempt_id}
