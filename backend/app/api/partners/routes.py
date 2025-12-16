from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.auth.routes import get_current_user
from app.api.partners.schemas import PartnerCreate, PartnerResponse
from app.core.database import get_db
from app.models.users import User
from app.services.partner_service import partner_service
from app.services.user_service import user_service

router = APIRouter(prefix="/partners", tags=["partners"])


@router.post("/", response_model=PartnerResponse, status_code=status.HTTP_201_CREATED)
def create_partner(
    partner_data: PartnerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new partner and assign it to the current user"""
    # Check if user already has a partner
    if current_user.partner_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already has a partner assigned"
        )

    # Create the partner
    partner = partner_service.create_partner(
        db=db,
        name=partner_data.name,
        email=partner_data.email,
        phone=partner_data.phone,
        company=partner_data.company,
        created_by=current_user.id
    )

    # Assign partner to user
    user_service.assign_partner(db, current_user.id, partner.id)

    return partner


@router.get("/me", response_model=PartnerResponse)
def get_my_partner(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user's partner"""
    if not current_user.partner_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User has no partner assigned"
        )

    partner = partner_service.get_partner_by_id(db, current_user.partner_id)
    if not partner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Partner not found"
        )
    return partner
