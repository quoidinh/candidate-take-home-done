from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import relationship

from app.core.database import Base


class FeatureSuggestion(Base):
    __tablename__ = "feature_suggestions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(String, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    is_deleted = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    votes = relationship("Vote", back_populates="suggestion", cascade="all, delete-orphan")
    creator = relationship("User", foreign_keys=[created_by])

    # Note: Unique constraint on title for non-deleted suggestions is enforced in application logic
    # SQLite doesn't support partial unique indexes well


class Vote(Base):
    __tablename__ = "votes"

    id = Column(Integer, primary_key=True, index=True)
    suggestion_id = Column(Integer, ForeignKey("feature_suggestions.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    vote_type = Column(String, nullable=False)  # 'up' or 'down'
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    suggestion = relationship("FeatureSuggestion", back_populates="votes")
    user = relationship("User", foreign_keys=[user_id])

    # Unique constraint: one vote per user per suggestion
    __table_args__ = (
        UniqueConstraint('suggestion_id', 'user_id', name='uq_user_suggestion_vote'),
    )

