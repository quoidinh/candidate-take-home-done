from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from fastapi import HTTPException, status

from app.models.feature_suggestions import FeatureSuggestion, Vote
from app.models.users import User


class FeatureSuggestionService:
    """Service for managing feature suggestions and votes"""

    def create_suggestion(
        self,
        db: Session,
        title: str,
        description: Optional[str],
        created_by: int
    ) -> FeatureSuggestion:
        """Create a new feature suggestion"""
        # Check for duplicate title among active (non-deleted) suggestions
        existing = db.query(FeatureSuggestion).filter(
            and_(
                FeatureSuggestion.title == title,
                FeatureSuggestion.is_deleted == False
            )
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A suggestion with this title already exists"
            )
        
        suggestion = FeatureSuggestion(
            title=title,
            description=description,
            created_by=created_by
        )
        db.add(suggestion)
        db.commit()
        db.refresh(suggestion)
        return suggestion

    def get_all_suggestions(self, db: Session) -> List[FeatureSuggestion]:
        """Get all non-deleted suggestions"""
        return db.query(FeatureSuggestion).filter(
            FeatureSuggestion.is_deleted == False
        ).order_by(FeatureSuggestion.created_at.desc()).all()

    def get_suggestion_by_id(self, db: Session, suggestion_id: int) -> Optional[FeatureSuggestion]:
        """Get a suggestion by ID"""
        return db.query(FeatureSuggestion).filter(
            and_(
                FeatureSuggestion.id == suggestion_id,
                FeatureSuggestion.is_deleted == False
            )
        ).first()

    def delete_suggestion(self, db: Session, suggestion_id: int, user_id: int) -> bool:
        """Soft delete a suggestion (only if user is the creator)"""
        suggestion = db.query(FeatureSuggestion).filter(
            FeatureSuggestion.id == suggestion_id
        ).first()
        
        if not suggestion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Suggestion not found"
            )
        
        if suggestion.created_by != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own suggestions"
            )
        
        suggestion.is_deleted = True
        db.commit()
        return True

    def vote_on_suggestion(
        self,
        db: Session,
        suggestion_id: int,
        user_id: int,
        vote_type: str
    ) -> Vote:
        """Vote on a suggestion (up or down)"""
        if vote_type not in ['up', 'down']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Vote type must be 'up' or 'down'"
            )
        
        # Check if suggestion exists and is not deleted
        suggestion = self.get_suggestion_by_id(db, suggestion_id)
        if not suggestion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Suggestion not found"
            )
        
        # Check if user already voted
        existing_vote = db.query(Vote).filter(
            and_(
                Vote.suggestion_id == suggestion_id,
                Vote.user_id == user_id
            )
        ).first()
        
        if existing_vote:
            # Update existing vote
            existing_vote.vote_type = vote_type
            db.commit()
            db.refresh(existing_vote)
            return existing_vote
        else:
            # Create new vote
            vote = Vote(
                suggestion_id=suggestion_id,
                user_id=user_id,
                vote_type=vote_type
            )
            db.add(vote)
            db.commit()
            db.refresh(vote)
            return vote

    def remove_vote(self, db: Session, suggestion_id: int, user_id: int) -> bool:
        """Remove a user's vote from a suggestion"""
        vote = db.query(Vote).filter(
            and_(
                Vote.suggestion_id == suggestion_id,
                Vote.user_id == user_id
            )
        ).first()
        
        if vote:
            db.delete(vote)
            db.commit()
            return True
        return False

    def get_vote_counts(self, db: Session, suggestion_id: int) -> dict:
        """Get vote counts for a suggestion"""
        upvotes = db.query(func.count(Vote.id)).filter(
            and_(
                Vote.suggestion_id == suggestion_id,
                Vote.vote_type == 'up'
            )
        ).scalar() or 0
        
        downvotes = db.query(func.count(Vote.id)).filter(
            and_(
                Vote.suggestion_id == suggestion_id,
                Vote.vote_type == 'down'
            )
        ).scalar() or 0
        
        return {
            'upvotes': upvotes,
            'downvotes': downvotes,
            'total': upvotes - downvotes
        }

    def get_user_vote(self, db: Session, suggestion_id: int, user_id: int) -> Optional[Vote]:
        """Get a user's vote on a suggestion"""
        return db.query(Vote).filter(
            and_(
                Vote.suggestion_id == suggestion_id,
                Vote.user_id == user_id
            )
        ).first()

    def get_anonymous_label(self, user: User) -> str:
        """Generate anonymous label from user email"""
        if not user.email:
            return "an**"
        
        email_parts = user.email.split('@')
        username = email_parts[0]
        
        if len(username) <= 2:
            return f"{username}**"
        
        return f"{username[:2]}**"


feature_suggestion_service = FeatureSuggestionService()

