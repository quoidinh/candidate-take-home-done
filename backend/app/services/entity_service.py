from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from app.models.entities import Entity


class EntityService:
    """
    Entity service handles business logic for entity operations.
    """

    def create_entity(
        self,
        db: Session,
        partner_id: int,
        entity_name: str,
        registration_number: str
    ) -> Entity:
        """Create a new entity"""
        # Check for duplicate registration number
        existing_entity = db.query(Entity).filter(
            Entity.registration_number == registration_number
        ).first()
        if existing_entity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Registration number already exists"
            )
        
        entity = Entity(
            partner_id=partner_id,
            entity_name=entity_name,
            registration_number=registration_number
        )
        db.add(entity)
        try:
            db.commit()
            db.refresh(entity)
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Registration number already exists"
            )
        return entity

    def get_entity_by_id(self, db: Session, entity_id: int) -> Optional[Entity]:
        """Get entity by ID"""
        return db.query(Entity).filter(Entity.id == entity_id).first()

    def get_entities(
        self,
        db: Session,
        partner_id: Optional[int] = None
    ) -> List[Entity]:
        """Get entities, optionally filtered by partner_id"""
        query = db.query(Entity)
        if partner_id is not None:
            query = query.filter(Entity.partner_id == partner_id)
        return query.all()


entity_service = EntityService()
