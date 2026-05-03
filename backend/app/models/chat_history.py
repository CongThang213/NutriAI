"""
Chat history model for per-user chatbot memory.
"""

import uuid

from sqlalchemy import CheckConstraint, Column, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.database import Base
from app.models.base import SoftDeleteMixin, TimestampMixin


class ChatHistory(Base, TimestampMixin, SoftDeleteMixin):
    """Stores one question-answer turn for a specific user."""

    __tablename__ = "chat_histories"

    chat_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique chat history identifier",
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Owner user",
    )

    session_id = Column(
        String(100),
        nullable=True,
        index=True,
        comment="Conversation session identifier from AI service",
    )

    message = Column(
        Text,
        nullable=False,
        comment="User message",
    )

    response = Column(
        Text,
        nullable=False,
        comment="Assistant response",
    )

    keywords = Column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
        comment="Extracted keywords for personalization",
    )

    ai_sources = Column(
        JSONB,
        nullable=False,
        default=list,
        server_default=text("'[]'::jsonb"),
        comment="Source documents returned by AI service",
    )

    processing_time_ms = Column(
        Integer,
        nullable=True,
        comment="AI response time in milliseconds",
    )

    user = relationship("User", back_populates="chat_histories")

    __table_args__ = (
        CheckConstraint(
            "processing_time_ms IS NULL OR processing_time_ms >= 0",
            name="valid_chat_processing_time",
        ),
        Index("idx_chat_histories_user_created_at", "user_id", "created_at"),
    )
