from datetime import datetime
from pydantic import BaseModel


class EntityCreate(BaseModel):
    entity_name: str
    registration_number: str


class EntityResponse(BaseModel):
    id: int
    partner_id: int
    entity_name: str
    registration_number: str
    created_at: datetime

    class Config:
        from_attributes = True
