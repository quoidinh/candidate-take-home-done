from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from app.models.partners import Partner


class PartnerService:
    """Partner service handles business logic for partner operations"""

    def create_partner(
        self,
        db: Session,
        name: str,
        email: str,
        created_by: int,
        phone: Optional[str] = None,
        company: Optional[str] = None
    ) -> Partner:
        """Create a new partner"""
        # Check for duplicate email
        existing_partner = db.query(Partner).filter(Partner.email == email).first()
        if existing_partner:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Partner with this email already exists"
            )
        
        partner = Partner(
            name=name,
            email=email,
            phone=phone,
            company=company,
            created_by=created_by
        )
        db.add(partner)
        try:
            db.commit()
            db.refresh(partner)
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Partner with this email already exists"
            )
        return partner

    def get_partner_by_id(self, db: Session, partner_id: int) -> Optional[Partner]:
        """Get partner by ID"""
        return db.query(Partner).filter(Partner.id == partner_id).first()

partner_service = PartnerService()
