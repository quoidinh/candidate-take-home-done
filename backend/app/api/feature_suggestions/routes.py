from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.auth.routes import get_current_user
from app.api.feature_suggestions.schemas import (
    FeatureSuggestionCreate,
    FeatureSuggestionResponse,
    VoteRequest,
    VoteResponse
)
from app.core.database import get_db
from app.models.users import User
from app.services.feature_suggestion_service import feature_suggestion_service

router = APIRouter(prefix="/feature-suggestions", tags=["feature-suggestions"])


@router.post("/", response_model=FeatureSuggestionResponse, status_code=status.HTTP_201_CREATED)
def create_suggestion(
    suggestion_data: FeatureSuggestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new feature suggestion"""
    suggestion = feature_suggestion_service.create_suggestion(
        db=db,
        title=suggestion_data.title,
        description=suggestion_data.description,
        created_by=current_user.id
    )
    
    # Get vote counts
    vote_counts = feature_suggestion_service.get_vote_counts(db, suggestion.id)
    
    # Get user's vote
    user_vote = feature_suggestion_service.get_user_vote(db, suggestion.id, current_user.id)
    
    # Get anonymous label - need to load creator relationship
    db.refresh(suggestion)
    creator = db.query(User).filter(User.id == suggestion.created_by).first()
    creator_label = feature_suggestion_service.get_anonymous_label(creator) if creator else "an**"
    
    return FeatureSuggestionResponse(
        id=suggestion.id,
        title=suggestion.title,
        description=suggestion.description,
        created_by=suggestion.created_by,
        created_by_label=creator_label,
        upvotes=vote_counts['upvotes'],
        downvotes=vote_counts['downvotes'],
        total_votes=vote_counts['total'],
        user_vote=user_vote.vote_type if user_vote else None,
        created_at=suggestion.created_at
    )


@router.get("/", response_model=List[FeatureSuggestionResponse])
def get_all_suggestions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all feature suggestions"""
    suggestions = feature_suggestion_service.get_all_suggestions(db)
    
    result = []
    for suggestion in suggestions:
        vote_counts = feature_suggestion_service.get_vote_counts(db, suggestion.id)
        user_vote = feature_suggestion_service.get_user_vote(db, suggestion.id, current_user.id)
        # Load creator to get anonymous label
        creator = db.query(User).filter(User.id == suggestion.created_by).first()
        creator_label = feature_suggestion_service.get_anonymous_label(creator) if creator else "an**"
        
        result.append(FeatureSuggestionResponse(
            id=suggestion.id,
            title=suggestion.title,
            description=suggestion.description,
            created_by=suggestion.created_by,
            created_by_label=creator_label,
            upvotes=vote_counts['upvotes'],
            downvotes=vote_counts['downvotes'],
            total_votes=vote_counts['total'],
            user_vote=user_vote.vote_type if user_vote else None,
            created_at=suggestion.created_at
        ))
    
    return result


@router.delete("/{suggestion_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_suggestion(
    suggestion_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a feature suggestion (only creator can delete)"""
    feature_suggestion_service.delete_suggestion(db, suggestion_id, current_user.id)
    return None


@router.post("/{suggestion_id}/vote", response_model=VoteResponse)
def vote_on_suggestion(
    suggestion_id: int,
    vote_data: VoteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Vote on a feature suggestion"""
    feature_suggestion_service.vote_on_suggestion(
        db=db,
        suggestion_id=suggestion_id,
        user_id=current_user.id,
        vote_type=vote_data.vote_type
    )
    
    vote_counts = feature_suggestion_service.get_vote_counts(db, suggestion_id)
    
    return VoteResponse(
        suggestion_id=suggestion_id,
        vote_type=vote_data.vote_type,
        upvotes=vote_counts['upvotes'],
        downvotes=vote_counts['downvotes'],
        total_votes=vote_counts['total']
    )


@router.delete("/{suggestion_id}/vote", status_code=status.HTTP_204_NO_CONTENT)
def remove_vote(
    suggestion_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remove user's vote from a suggestion"""
    feature_suggestion_service.remove_vote(db, suggestion_id, current_user.id)
    return None

