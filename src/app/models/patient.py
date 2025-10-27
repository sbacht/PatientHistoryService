from datetime import UTC, datetime
from typing import Optional

from sqlalchemy import Boolean, Integer, String, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.database import Base


class Patient(Base):
    __tablename__ = "patient"

    id: Mapped[int] = mapped_column(
        "id", autoincrement=True, nullable=False, unique=True, primary_key=True, init=False
    )
    patient_id: Mapped[int] = mapped_column(Integer, unique=True, index=True, nullable=False)
    
    # Nested data stored as JSONB
    personal_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    contact_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    billing_and_insurance: Mapped[dict] = mapped_column(JSONB, nullable=False)
    clinical_context: Mapped[dict] = mapped_column(JSONB, nullable=False)
    administrative: Mapped[dict] = mapped_column(JSONB, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default_factory=lambda: datetime.now(UTC),
        init=False
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), 
        default=None,
        init=False
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), 
        default=None,
        init=False
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, index=True, init=False)

