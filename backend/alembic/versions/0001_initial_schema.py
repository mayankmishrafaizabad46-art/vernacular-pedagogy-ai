"""initial pedagogy schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-25
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def _has_table(name: str) -> bool:
    return sa.inspect(op.get_bind()).has_table(name)


def upgrade() -> None:
    if not _has_table("lessons"):
        op.create_table(
            "lessons",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("title", sa.String(length=200), nullable=False),
            sa.Column("topic", sa.String(length=200), nullable=False, server_default="General Lesson"),
            sa.Column("grade_level", sa.String(length=32), nullable=False, server_default="Class 1"),
            sa.Column("source_language", sa.String(length=16), nullable=False, server_default="en"),
            sa.Column("target_language", sa.String(length=16), nullable=False, server_default="hi"),
            sa.Column("source_text", sa.Text(), nullable=False),
            sa.Column("translated_text", sa.Text(), nullable=False),
            sa.Column("transliteration", sa.Text(), nullable=True),
            sa.Column("cultural_note", sa.Text(), nullable=True),
            sa.Column("provider", sa.String(length=64), nullable=False, server_default="local-smart"),
            sa.Column("is_favorite", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        )

    if not _has_table("story_packs"):
        op.create_table(
            "story_packs",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("lesson_id", sa.Integer(), sa.ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True),
            sa.Column("topic", sa.String(length=200), nullable=False),
            sa.Column("grade_level", sa.String(length=32), nullable=False, server_default="Class 1"),
            sa.Column("target_language", sa.String(length=16), nullable=False, server_default="hi"),
            sa.Column("title", sa.String(length=240), nullable=False),
            sa.Column("story_text", sa.Text(), nullable=False),
            sa.Column("story_english", sa.Text(), nullable=True),
            sa.Column("moral", sa.Text(), nullable=True),
            sa.Column("real_life_examples_json", sa.Text(), nullable=False, server_default="[]"),
            sa.Column("provider", sa.String(length=64), nullable=False, server_default="local-smart"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )

    if not _has_table("flashcards"):
        op.create_table(
            "flashcards",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("lesson_id", sa.Integer(), sa.ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True),
            sa.Column("story_pack_id", sa.Integer(), sa.ForeignKey("story_packs.id", ondelete="SET NULL"), nullable=True),
            sa.Column("grade_level", sa.String(length=32), nullable=False, server_default="Class 1"),
            sa.Column("target_language", sa.String(length=16), nullable=False, server_default="hi"),
            sa.Column("word_native", sa.String(length=200), nullable=False),
            sa.Column("word_english", sa.String(length=200), nullable=False),
            sa.Column("transliteration", sa.String(length=200), nullable=True),
            sa.Column("simple_meaning", sa.Text(), nullable=False, server_default=""),
            sa.Column("example_sentence", sa.Text(), nullable=True),
            sa.Column("emoji", sa.String(length=16), nullable=False, server_default="⭐"),
            sa.Column("color_theme", sa.String(length=32), nullable=False, server_default="amber"),
            sa.Column("mastered", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )

    if not _has_table("quiz_attempts"):
        op.create_table(
            "quiz_attempts",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("lesson_id", sa.Integer(), sa.ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True),
            sa.Column("student_name", sa.String(length=120), nullable=False, server_default="Little Explorer"),
            sa.Column("topic", sa.String(length=200), nullable=False),
            sa.Column("grade_level", sa.String(length=32), nullable=False, server_default="Class 1"),
            sa.Column("target_language", sa.String(length=16), nullable=False, server_default="hi"),
            sa.Column("total_questions", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("correct_answers", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("score_percent", sa.Float(), nullable=False, server_default="0"),
            sa.Column("stars_earned", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("answers_json", sa.Text(), nullable=False, server_default="[]"),
            sa.Column("provider", sa.String(length=64), nullable=False, server_default="local-smart"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )


def downgrade() -> None:
    op.drop_table("quiz_attempts")
    op.drop_table("flashcards")
    op.drop_table("story_packs")
    op.drop_table("lessons")
