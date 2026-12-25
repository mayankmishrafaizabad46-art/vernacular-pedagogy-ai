"""add users table and optional user_id ownership columns

Revision ID: 0002_auth_users
Revises: 0001_initial
Create Date: 2026-12-25
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0002_auth_users"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def _has_table(name: str) -> bool:
    return sa.inspect(op.get_bind()).has_table(name)


def _has_column(table: str, column: str) -> bool:
    cols = [c["name"] for c in sa.inspect(op.get_bind()).get_columns(table)]
    return column in cols


def upgrade() -> None:
    if not _has_table("users"):
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("name", sa.String(length=120), nullable=False),
            sa.Column("email", sa.String(length=200), nullable=False, unique=True),
            sa.Column("password_hash", sa.String(length=256), nullable=False),
            sa.Column("role", sa.String(length=32), nullable=False, server_default="teacher"),
            sa.Column("preferred_language", sa.String(length=16), nullable=False, server_default="hi"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )

    for tbl in ("lessons", "story_packs", "flashcards", "quiz_attempts"):
        if _has_table(tbl) and not _has_column(tbl, "user_id"):
            with op.batch_alter_table(tbl) as batch_op:
                batch_op.add_column(sa.Column("user_id", sa.Integer(), nullable=True))


def downgrade() -> None:
    for tbl in ("quiz_attempts", "flashcards", "story_packs", "lessons"):
        if _has_table(tbl) and _has_column(tbl, "user_id"):
            with op.batch_alter_table(tbl) as batch_op:
                batch_op.drop_column("user_id")
    if _has_table("users"):
        op.drop_table("users")
