from datetime import datetime
from typing import Annotated, Optional

from pydantic import BaseModel, Field, ConfigDict


class InteractionTypeBase(BaseModel):
    type_name: Annotated[str, Field(min_length=1, max_length=100, examples=["Sprechstunde"])]
    description: Annotated[Optional[str], Field(default=None, examples=["Standard consultation/office visit with the patient."])]


class InteractionType(InteractionTypeBase):
    pass


class InteractionTypeRead(InteractionTypeBase):
    type_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class InteractionTypeCreate(InteractionTypeBase):
    pass


class InteractionTypeCreateInternal(InteractionTypeCreate):
    pass


class InteractionTypeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    type_name: Optional[str] = None
    description: Optional[str] = None


class InteractionTypeUpdateInternal(BaseModel):
    updated_at: datetime

