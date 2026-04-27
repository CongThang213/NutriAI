import uuid

from sqlalchemy import Column, Integer, ForeignKey, Text, JSON, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base

class UserMemory(Base):
    __tablename__ = "user_memory"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True, unique=True)
    knowledge = Column(JSON, nullable=True)  # Kiến thức, sở thích, thực đơn cá nhân dạng JSON
    notes = Column(Text, nullable=True)      # Ghi chú tự do
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="user_memory")
