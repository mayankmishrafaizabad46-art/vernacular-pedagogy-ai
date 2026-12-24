"""Official Google GenAI SDK integration (Gemini Helium + Gemini 3.8 Flash TTS).

Uses the modern Interactions API (`client.interactions.create`) with Pydantic JSON
Schema structured outputs and `speech_metadata` styling annotations for TTS.
"""
from __future__ import annotations

import base64
from typing import List, Optional
from pydantic import BaseModel, Field

from app.config import GRADE_MAP, LANGUAGE_MAP, settings


# ---------- Pydantic Structured Output Schemas for Gemini ----------
class KeyWordSchema(BaseModel):
    english: str = Field(description="Simple English word from the lesson.")
    native: str = Field(description="Accurate translation in the target mother tongue script.")
    transliteration: str = Field(description="Easy Latin phonetic pronunciation for teachers.")
    emoji: str = Field(description="One single joyful emoji representing the word.")
    meaning: str = Field(description="Very short child-friendly meaning in simple English.")


class TranslationOutputSchema(BaseModel):
    translated_text: str = Field(
        description="Warm, natural, accurate translation in the target language's native script suitable for primary school children."
    )
    transliteration: str = Field(
        description="Clear phonetic Romanized pronunciation so any teacher can read it aloud."
    )
    cultural_note: str = Field(
        description="One warm classroom tip or local village/home analogy for teaching this line."
    )
    key_words: List[KeyWordSchema] = Field(
        description="3 to 5 important vocabulary words from the lesson."
    )


class FlashcardOutputSchema(BaseModel):
    word_native: str = Field(description="Word in target language native script.")
    word_english: str = Field(description="Matching simple English word.")
    transliteration: str = Field(description="Easy Romanized pronunciation.")
    simple_meaning: str = Field(description="Child-friendly meaning (5 to 10 words).")
    example_sentence: str = Field(description="Short cheerful example sentence in the target language with brief English hint.")
    emoji: str = Field(description="Single expressive emoji matching the word.")
    color_theme: str = Field(description="One of: amber, coral, mint, sky, violet, peach.")


class SimplifyOutputSchema(BaseModel):
    title: str = Field(description="Playful story title.")
    story_text: str = Field(
        description="Age-appropriate short story in the target language native script tailored to the grade level."
    )
    story_english: str = Field(description="Short English version of the story for teacher reference.")
    moral: str = Field(description="One joyful 1-line takeaway/moral.")
    real_life_examples: List[str] = Field(
        description="Exactly 3 relatable Indian home/village/classroom examples."
    )
    flashcards: List[FlashcardOutputSchema] = Field(
        description="Interactive visual flashcards tailored to the grade level."
    )


class QuizQuestionSchema(BaseModel):
    id: str = Field(description="Short id like q1, q2, q3.")
    question: str = Field(description="Playful MCQ question written in the target language native script.")
    question_english: str = Field(description="Simple English translation of the question for teacher guidance.")
    emoji: str = Field(description="One cheerful emoji matching the question.")
    options: List[str] = Field(description="Exactly 4 clear answer choices in the target language.")
    correct_index: int = Field(description="0-based index (0 to 3) of the single correct option.")
    explanation: str = Field(description="Warm 1-line child-friendly explanation in simple language.")


class QuizOutputSchema(BaseModel):
    questions: List[QuizQuestionSchema]


# ---------- Client helpers ----------
def _get_client(api_version: Optional[str] = None):
    from google import genai

    if api_version:
        return genai.Client(api_key=settings.GEMINI_API_KEY, http_options={"api_version": api_version})
    return genai.Client(api_key=settings.GEMINI_API_KEY)


def gemini_translate(
    text: str, source_language: str, target_language: str, grade_level: str
) -> dict:
    lang = LANGUAGE_MAP.get(target_language, LANGUAGE_MAP["hi"])
    grade = GRADE_MAP.get(grade_level, GRADE_MAP["Class 1"])
    client = _get_client()

    prompt = (
        f"You are a joyful Indian primary school teacher specializing in mother tongue-based "
        f"education (NEP 2020) for {grade['label']} ({grade['age']}).\n"
        f"Translate the following lesson from '{source_language}' into '{lang['name']}' "
        f"({lang['native_name']}, script: {lang['script']}).\n"
        f"Use warm, simple, accurate, age-appropriate words ({grade['style']}).\n"
        f"For Santhali, use authentic Ol Chiki script. For Mundari/Bhojpuri/Marathi/Hindi, use Devanagari.\n"
        f"Lesson text:\n\"\"\"{text}\"\"\""
    )

    interaction = client.interactions.create(
        model=settings.GEMINI_TEXT_MODEL,
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": TranslationOutputSchema.model_json_schema(),
        },
    )
    parsed = TranslationOutputSchema.model_validate_json(interaction.output_text)
    result = parsed.model_dump()
    result["provider"] = f"gemini ({settings.GEMINI_TEXT_MODEL})"
    return result


def gemini_simplify(
    topic: str, grade_level: str, target_language: str, flashcard_count: int = 4
) -> dict:
    lang = LANGUAGE_MAP.get(target_language, LANGUAGE_MAP["hi"])
    grade = GRADE_MAP.get(grade_level, GRADE_MAP["Class 1"])
    client = _get_client()

    prompt = (
        f"You are a beloved Indian primary school storyteller designing vernacular pedagogy "
        f"for {grade['label']} ({grade['age']}). Style: {grade['style']}.\n"
        f"Target mother tongue: {lang['name']} ({lang['native_name']}, script: {lang['script']}).\n"
        f"Topic: \"\"\"{topic}\"\"\"\n\n"
        f"Create:\n"
        f"1. A joyful, memorable short story (4–7 short sentences) in {lang['name']} native script.\n"
        f"2. An English teacher summary of that story.\n"
        f"3. A warm 1-line moral.\n"
        f"4. Exactly 3 real-life examples from everyday Indian home, farm, nature, or classroom life.\n"
        f"5. Exactly {flashcard_count} visual flashcards with native word, English word, phonetic transliteration, "
        f"short meaning, cheerful example sentence, emoji, and color_theme (from amber, coral, mint, sky, violet, peach)."
    )

    interaction = client.interactions.create(
        model=settings.GEMINI_TEXT_MODEL,
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": SimplifyOutputSchema.model_json_schema(),
        },
    )
    parsed = SimplifyOutputSchema.model_validate_json(interaction.output_text)
    result = parsed.model_dump()
    result["provider"] = f"gemini ({settings.GEMINI_TEXT_MODEL})"
    return result


def gemini_quiz(
    topic: str, grade_level: str, target_language: str, question_count: int = 4
) -> dict:
    lang = LANGUAGE_MAP.get(target_language, LANGUAGE_MAP["hi"])
    grade = GRADE_MAP.get(grade_level, GRADE_MAP["Class 1"])
    client = _get_client()

    prompt = (
        f"Create {question_count} playful, encouraging multiple-choice quiz questions for "
        f"{grade['label']} ({grade['age']}) students in {lang['name']} ({lang['native_name']}, "
        f"script: {lang['script']}) about the topic:\n\"\"\"{topic}\"\"\"\n\n"
        f"Each question must have exactly 4 options, 1 single correct_index (0..3), a joyful emoji, "
        f"a simple English translation for teacher support, and a warm 1-line explanation."
    )

    interaction = client.interactions.create(
        model=settings.GEMINI_TEXT_MODEL,
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": QuizOutputSchema.model_json_schema(),
        },
    )
    parsed = QuizOutputSchema.model_validate_json(interaction.output_text)
    return {
        "questions": [q.model_dump() for q in parsed.questions[:question_count]],
        "provider": f"gemini ({settings.GEMINI_TEXT_MODEL})",
    }


def gemini_tts(text: str, language: str, voice_style: str) -> Optional[dict]:
    """Generate expressive primary-teacher WAV audio using Gemini 3.8 Flash TTS."""
    if not settings.has_gemini:
        return None
    client = _get_client(api_version="v1beta")
    lang = LANGUAGE_MAP.get(language, LANGUAGE_MAP["hi"])
    styled_note = f"{voice_style}. Speak naturally in {lang['name']}."

    interaction = client.interactions.create(
        model=settings.GEMINI_TTS_MODEL,
        input=[
            {
                "type": "user_input",
                "content": [
                    {
                        "type": "text",
                        "text": text,
                        "annotations": [
                            {
                                "type": "speech_metadata",
                                "style": styled_note,
                            }
                        ],
                    }
                ],
            }
        ],
        response_format={"type": "audio"},
        generation_config={"speech_config": [{"voice": settings.GEMINI_TTS_VOICE}]},
    )
    if interaction.output_audio and interaction.output_audio.data:
        raw_data = interaction.output_audio.data
        b64 = (
            raw_data
            if isinstance(raw_data, str)
            else base64.b64encode(raw_data).decode("utf-8")
        )
        return {
            "mode": "audio",
            "provider": f"gemini ({settings.GEMINI_TTS_MODEL})",
            "mime_type": getattr(interaction.output_audio, "mime_type", None) or "audio/wav",
            "audio_base64": b64,
            "speech_lang": lang["speech_lang"],
            "note": f"Expressive voice '{settings.GEMINI_TTS_VOICE}' synthesized via {settings.GEMINI_TTS_MODEL}",
        }
    return None
