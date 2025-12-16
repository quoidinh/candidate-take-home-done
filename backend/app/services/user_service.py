from typing import Optional
from sqlalchemy.orm import Session

from app.models.users import User
from app.core.security import get_password_hash, verify_password


class UserService:
    """User service handles business logic for user operations"""

    def create_user(self, db: Session, email: str, password: str) -> User:
        """Create a new user"""
        hashed_password = get_password_hash(password)
        user = User(email=email, password=hashed_password)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()

    def authenticate(self, db: Session, email: str, password: str) -> Optional[User]:
        """Authenticate a user"""
        user = self.get_user_by_email(db, email)
        if not user:
            return None
        if not user.is_active:
            return None
        if not verify_password(password, user.password):
            return None
        return user

    def assign_partner(self, db: Session, user_id: int, partner_id: int) -> Optional[User]:
        """Assign a partner to a user"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        user.partner_id = partner_id
        db.commit()
        db.refresh(user)
        return user


user_service = UserService()
