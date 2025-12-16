from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.api.auth.routes import get_current_user
from app.api.entities.schemas import EntityCreate, EntityResponse
from app.core.database import get_db
from app.models.users import User
from app.services.entity_service import entity_service

router = APIRouter(prefix="/entities", tags=["entities"])


@router.post("/", response_model=EntityResponse, status_code=status.HTTP_201_CREATED)
def create_entity(
    entity_data: EntityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new entity for the current user's partner"""
    # Check if user has a partner assigned
    if not current_user.partner_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must have a partner assigned before creating entities"
        )

    entity = entity_service.create_entity(
        db=db,
        partner_id=current_user.partner_id,
        entity_name=entity_data.entity_name,
        registration_number=entity_data.registration_number
    )
    return entity


@router.get("/", response_model=List[EntityResponse])
def get_entities(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of entities for the current user's partner"""
    # Return empty list if user has no partner
    if not current_user.partner_id:
        return []

    entities = entity_service.get_entities(db, partner_id=current_user.partner_id)
    return entities


