from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


# ---------- Translation ----------
class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=4000, description="Teacher lesson text to translate.")
    source_language: str = Field("en", description="Source language code: en or hi")
    target_language: str = Field("hi", description="Target language code: hi, sat, unr, bho, bn, mr, ta")
    grade_level: str = Field("Class 1", description="Grade level from Nursery to Class 5")
    title: Optional[str] = Field(None, max_length=200)
    save_to_db: bool = Field(True, description="Automatically save the translated lesson to SQLite")


class TranslateResponse(BaseModel):
    lesson_id: Optional[int] = None
    title: str
    source_language: str
    target_language: str
    target_language_name: str
    target_native_name: str
    grade_level: str
    source_text: str
    translated_text: str
    transliteration: str = ""
    cultural_note: str = ""
    key_words: List[dict] = Field(default_factory=list)
    provider: str


# ---------- Concept Simplifier (Story + Examples + Flashcards) ----------
class SimplifyRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=1000)
    grade_level: str = Field("Class 1")
    target_language: str = Field("hi")
    source_language: str = Field("en")
    flashcard_count: int = Field(4, ge=3, le=6)
    save_to_db: bool = Field(True)
    lesson_id: Optional[int] = None


class FlashcardDraft(BaseModel):
    word_native: str
    word_english: str
    transliteration: str = ""
    simple_meaning: str
    example_sentence: str = ""
    emoji: str = "⭐"
    color_theme: str = "amber"


class FlashcardOut(FlashcardDraft):
    id: int
    lesson_id: Optional[int] = None
    story_pack_id: Optional[int] = None
    grade_level: str
    target_language: str
    mastered: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FlashcardCreate(FlashcardDraft):
    grade_level: str = "Class 1"
    target_language: str = "hi"
    lesson_id: Optional[int] = None
    story_pack_id: Optional[int] = None


class FlashcardUpdate(BaseModel):
    mastered: Optional[bool] = None
    word_native: Optional[str] = None
    word_english: Optional[str] = None
    simple_meaning: Optional[str] = None
    example_sentence: Optional[str] = None
    emoji: Optional[str] = None


class SimplifyResponse(BaseModel):
    story_pack_id: Optional[int] = None
    topic: str
    grade_level: str
    target_language: str
    title: str
    story_text: str
    story_english: str = ""
    moral: str = ""
    real_life_examples: List[str] = Field(default_factory=list)
    flashcards: List[FlashcardOut] = Field(default_factory=list)
    provider: str


# ---------- Quiz ----------
class QuizGenerateRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=1000)
    grade_level: str = Field("Class 1")
    target_language: str = Field("hi")
    question_count: int = Field(4, ge=3, le=5)


class QuizQuestion(BaseModel):
    id: str
    question: str
    question_english: str = ""
    emoji: str = "❓"
    options: List[str]
    correct_index: int
    explanation: str


class QuizGenerateResponse(BaseModel):
    topic: str
    grade_level: str
    target_language: str
    questions: List[QuizQuestion]
    provider: str


class QuizAnswerItem(BaseModel):
    question_id: str
    question: str
    selected_index: int
    correct_index: int
    is_correct: bool
    explanation: str = ""


class QuizSubmitRequest(BaseModel):
    student_name: str = Field("Little Explorer", max_length=120)
    topic: str = Field(..., max_length=200)
    grade_level: str = Field("Class 1")
    target_language: str = Field("hi")
    lesson_id: Optional[int] = None
    provider: str = Field("local-smart")
    answers: List[QuizAnswerItem]


class QuizAttemptOut(BaseModel):
    id: int
    student_name: str
    topic: str
    grade_level: str
    target_language: str
    total_questions: int
    correct_answers: int
    score_percent: float
    stars_earned: int
    provider: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- TTS ----------
class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    language: str = Field("hi")
    voice_style: str = Field(
        "warm, joyful, gentle primary school teacher speaking clearly and slowly for young children",
        max_length=250,
    )


class TTSResponse(BaseModel):
    mode: str  # "audio" | "browser"
    provider: str
    mime_type: Optional[str] = None
    audio_base64: Optional[str] = None
    speech_lang: str = "hi-IN"
    note: str = ""
    cached: bool = False


# ---------- Authentication ----------
class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=200)
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field("teacher", description="teacher or student")
    preferred_language: str = Field("hi")


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=200)
    password: str = Field(..., min_length=1, max_length=128)


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: str
    preferred_language: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Lesson CRUD ----------
class LessonCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    topic: Optional[str] = Field(None, max_length=200)
    grade_level: str = Field("Class 1")
    source_language: str = Field("en")
    target_language: str = Field("hi")
    source_text: str = Field(..., min_length=1)
    translated_text: str = Field(..., min_length=1)
    transliteration: str = ""
    cultural_note: str = ""
    provider: str = "manual"
    is_favorite: bool = False


class LessonUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    topic: Optional[str] = Field(None, max_length=200)
    grade_level: Optional[str] = None
    source_language: Optional[str] = None
    target_language: Optional[str] = None
    source_text: Optional[str] = None
    translated_text: Optional[str] = None
    transliteration: Optional[str] = None
    cultural_note: Optional[str] = None
    is_favorite: Optional[bool] = None


class LessonOut(BaseModel):
    id: int
    title: str
    topic: str
    grade_level: str
    source_language: str
    target_language: str
    source_text: str
    translated_text: str
    transliteration: str = ""
    cultural_note: str = ""
    provider: str
    is_favorite: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StoryPackOut(BaseModel):
    id: int
    lesson_id: Optional[int] = None
    topic: str
    grade_level: str
    target_language: str
    title: str
    story_text: str
    story_english: str = ""
    moral: str = ""
    real_life_examples: List[str] = Field(default_factory=list)
    provider: str
    created_at: datetime


class StatsOut(BaseModel):
    total_lessons: int
    favorite_lessons: int
    total_flashcards: int
    mastered_flashcards: int
    total_stories: int
    total_quizzes: int
    total_stars: int
    average_score: float
    languages_used: int
