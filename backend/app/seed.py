"""Seed realistic Nursery–Class 5 vernacular lessons, flashcards, stories, and quiz history."""
from __future__ import annotations

import json
from sqlalchemy.orm import Session

from app.models import Flashcard, Lesson, QuizAttempt, StoryPack
from app.services import local_fallback


def seed_database(db: Session) -> None:
    if db.query(Lesson).count() > 0:
        return

    samples = [
        (
            "Colors & Sweet Fruits",
            "Colors & Fruits",
            "Nursery",
            "en",
            "sat",
            "Mango is yellow and sweet. Apple is red and crunchy. Guava is green and full of vitamins.",
            True,
        ),
        (
            "Counting 1 to 5 in the Garden",
            "Counting 1 to 5",
            "KG",
            "en",
            "bho",
            "One sun shines in the sky. Two birds sing on a tree. Three flowers bloom in the garden. Four fish swim in the pond. Five friends play together.",
            True,
        ),
        (
            "Clean Hands, Happy Kids",
            "Healthy Habits",
            "Class 1",
            "en",
            "hi",
            "Wash your hands with soap before eating and after playing. Brush your teeth every morning and night to stay strong and healthy.",
            False,
        ),
        (
            "Parts of a Plant",
            "Parts of a Plant",
            "Class 2",
            "en",
            "mr",
            "Roots drink water from the soil. The stem holds the plant straight. Leaves make food using sunlight. Flowers make seeds for new plants.",
            True,
        ),
        (
            "Water Cycle & Monsoon Rain",
            "Water Cycle & Rain",
            "Class 3",
            "en",
            "bn",
            "The sun warms water in rivers and ponds. Water rises as vapor, forms clouds, and falls back as rain to help plants grow.",
            True,
        ),
        (
            "Nature's Green Friends",
            "Water Cycle & Rain",
            "Class 4",
            "en",
            "unr",
            "The sun warms water in rivers and ponds. Water rises as vapor, forms clouds, and falls back as rain to help plants grow.",
            False,
        ),
        (
            "Sun, Earth & Moon Dance",
            "Solar System",
            "Class 5",
            "en",
            "ta",
            "The Earth moves around the Sun once every year. The Moon shines at night by reflecting sunlight. Day and night happen because Earth spins.",
            True,
        ),
    ]

    first_lesson = None
    for title, topic, grade, src_lang, tgt_lang, src_text, fav in samples:
        tr = local_fallback.local_translate(src_text, src_lang, tgt_lang, grade)
        lesson = Lesson(
            title=title,
            topic=topic,
            grade_level=grade,
            source_language=src_lang,
            target_language=tgt_lang,
            source_text=src_text,
            translated_text=tr["translated_text"],
            transliteration=tr["transliteration"],
            cultural_note=tr["cultural_note"],
            provider="seed-curated",
            is_favorite=fav,
        )
        db.add(lesson)
        db.flush()
        if first_lesson is None:
            first_lesson = lesson

        # Seed a Story Pack + 4 flashcards for two diverse featured lessons
        if tgt_lang in ("hi", "bn", "sat"):
            simp = local_fallback.local_simplify(src_text, grade, tgt_lang, flashcard_count=4)
            sp = StoryPack(
                lesson_id=lesson.id,
                topic=topic,
                grade_level=grade,
                target_language=tgt_lang,
                title=simp["title"],
                story_text=simp["story_text"],
                story_english=simp["story_english"],
                moral=simp["moral"],
                real_life_examples_json=json.dumps(simp["real_life_examples"], ensure_ascii=False),
                provider="seed-curated",
            )
            db.add(sp)
            db.flush()
            for idx, fc in enumerate(simp["flashcards"]):
                db.add(
                    Flashcard(
                        lesson_id=lesson.id,
                        story_pack_id=sp.id,
                        grade_level=grade,
                        target_language=tgt_lang,
                        word_native=fc["word_native"],
                        word_english=fc["word_english"],
                        transliteration=fc["transliteration"],
                        simple_meaning=fc["simple_meaning"],
                        example_sentence=fc["example_sentence"],
                        emoji=fc["emoji"],
                        color_theme=fc["color_theme"],
                        mastered=(idx == 0),
                    )
                )

    # Seed sample quiz history so the Saved Lessons & Stars board looks alive
    demo_quizzes = [
        ("Aarav", "Water Cycle & Rain", "Class 3", "bn", 4, 4, 100.0, 5),
        ("Sanvi", "Colors & Fruits", "Nursery", "sat", 4, 3, 75.0, 4),
        ("Rohan", "Clean Hands, Happy Kids", "Class 1", "hi", 4, 4, 100.0, 5),
    ]
    for student, topic, grade, lang, total, correct, pct, stars in demo_quizzes:
        db.add(
            QuizAttempt(
                lesson_id=first_lesson.id if first_lesson else None,
                student_name=student,
                topic=topic,
                grade_level=grade,
                target_language=lang,
                total_questions=total,
                correct_answers=correct,
                score_percent=pct,
                stars_earned=stars,
                answers_json="[]",
                provider="seed-curated",
            )
        )

    db.commit()
