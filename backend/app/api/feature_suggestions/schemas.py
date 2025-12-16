from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class FeatureSuggestionCreate(BaseModel):
    title: str
    description: Optional[str] = None


class FeatureSuggestionResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    created_by: int
    created_by_label: str
    upvotes: int
    downvotes: int
    total_votes: int
    user_vote: Optional[str] = None  # 'up', 'down', or None
    created_at: datetime

    class Config:
        from_attributes = True


class VoteRequest(BaseModel):
    vote_type: str  # 'up' or 'down'


class VoteResponse(BaseModel):
    suggestion_id: int
    vote_type: str
    upvotes: int
    downvotes: int
    total_votes: int

