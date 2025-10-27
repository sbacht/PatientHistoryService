from datetime import datetime
from typing import Annotated, Optional

from pydantic import BaseModel, Field, ConfigDict


class InteractionBase(BaseModel):
    interaction_id: Annotated[int, Field(gt=0, examples=[987])]
    patient_id: Annotated[int, Field(gt=0, examples=[12345])]
    type_id: Annotated[int, Field(gt=0, examples=[1])]
    interaction_date: Annotated[datetime, Field(examples=["2025-10-27T14:45:00Z"])]
    notes: Annotated[Optional[str], Field(default=None, examples=["Patient presented with flu-like symptoms..."])]
    status_id: Annotated[int, Field(gt=0, examples=[3])]
    ebm_gop_code: Annotated[Optional[str], Field(default=None, max_length=20, examples=["03220"])]
    created_by_user_id: Annotated[int, Field(gt=0, examples=[42])]
    last_modified_at: Annotated[datetime, Field(examples=["2025-10-27T14:50:27Z"])]


class Interaction(InteractionBase):
    pass


class InteractionRead(InteractionBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class InteractionCreate(BaseModel):
    interaction_id: Annotated[int, Field(gt=0, examples=[987])]
    type_id: Annotated[int, Field(gt=0, examples=[1])]
    interaction_date: Annotated[datetime, Field(examples=["2025-10-27T14:45:00Z"])]
    notes: Annotated[Optional[str], Field(default=None, examples=["Patient presented with flu-like symptoms..."])]
    status_id: Annotated[int, Field(gt=0, examples=[3])]
    ebm_gop_code: Annotated[Optional[str], Field(default=None, max_length=20, examples=["03220"])]
    created_by_user_id: Annotated[int, Field(gt=0, examples=[42])]
    last_modified_at: Annotated[datetime, Field(examples=["2025-10-27T14:50:27Z"])]


class InteractionCreateInternal(InteractionCreate):
    patient_id: int


class InteractionUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    type_id: Optional[int] = None
    interaction_date: Optional[datetime] = None
    notes: Optional[str] = None
    status_id: Optional[int] = None
    ebm_gop_code: Optional[str] = None
    last_modified_at: Optional[datetime] = None


class InteractionUpdateInternal(BaseModel):
    updated_at: datetime


class InteractionDelete(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    is_deleted: bool
    deleted_at: datetime

