from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(200), unique=True, index=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    role = Column(String(32), nullable=False, default="teacher")  # teacher | student
    preferred_language = Column(String(16), nullable=False, default="hi")
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(200), nullable=False)
    topic = Column(String(200), nullable=False, default="General Lesson")
    grade_level = Column(String(32), nullable=False, default="Class 1", index=True)
    source_language = Column(String(16), nullable=False, default="en")
    target_language = Column(String(16), nullable=False, default="hi", index=True)
    source_text = Column(Text, nullable=False)
    translated_text = Column(Text, nullable=False)
    transliteration = Column(Text, nullable=True, default="")
    cultural_note = Column(Text, nullable=True, default="")
    provider = Column(String(64), nullable=False, default="local-smart")
    is_favorite = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    flashcards = relationship("Flashcard", back_populates="lesson", cascade="all, delete-orphan")
    story_packs = relationship("StoryPack", back_populates="lesson", cascade="all, delete-orphan")


class StoryPack(Base):
    __tablename__ = "story_packs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True)
    topic = Column(String(200), nullable=False)
    grade_level = Column(String(32), nullable=False, default="Class 1", index=True)
    target_language = Column(String(16), nullable=False, default="hi", index=True)
    title = Column(String(240), nullable=False)
    story_text = Column(Text, nullable=False)
    story_english = Column(Text, nullable=True, default="")
    moral = Column(Text, nullable=True, default="")
    real_life_examples_json = Column(Text, nullable=False, default="[]")
    provider = Column(String(64), nullable=False, default="local-smart")
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    lesson = relationship("Lesson", back_populates="story_packs")
    flashcards = relationship("Flashcard", back_populates="story_pack", cascade="all, delete-orphan")


class Flashcard(Base):
    __tablename__ = "flashcards"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True)
    story_pack_id = Column(Integer, ForeignKey("story_packs.id", ondelete="SET NULL"), nullable=True)
    grade_level = Column(String(32), nullable=False, default="Class 1", index=True)
    target_language = Column(String(16), nullable=False, default="hi", index=True)
    word_native = Column(String(200), nullable=False)
    word_english = Column(String(200), nullable=False)
    transliteration = Column(String(200), nullable=True, default="")
    simple_meaning = Column(Text, nullable=False, default="")
    example_sentence = Column(Text, nullable=True, default="")
    emoji = Column(String(16), nullable=False, default="⭐")
    color_theme = Column(String(32), nullable=False, default="amber")
    mastered = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    lesson = relationship("Lesson", back_populates="flashcards")
    story_pack = relationship("StoryPack", back_populates="flashcards")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True)
    student_name = Column(String(120), nullable=False, default="Little Explorer")
    topic = Column(String(200), nullable=False)
    grade_level = Column(String(32), nullable=False, default="Class 1", index=True)
    target_language = Column(String(16), nullable=False, default="hi", index=True)
    total_questions = Column(Integer, nullable=False, default=0)
    correct_answers = Column(Integer, nullable=False, default=0)
    score_percent = Column(Float, nullable=False, default=0.0)
    stars_earned = Column(Integer, nullable=False, default=0)
    answers_json = Column(Text, nullable=False, default="[]")
    provider = Column(String(64), nullable=False, default="local-smart")
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
