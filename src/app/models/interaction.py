from datetime import UTC, datetime
from typing import Optional

from sqlalchemy import Boolean, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.db.database import Base


class Interaction(Base):
    __tablename__ = "interaction"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, nullable=False, init=False
    )
    # Required fields (no defaults) must come before optional fields
    interaction_id: Mapped[int] = mapped_column(Integer, unique=True, index=True, nullable=False)
    patient_id: Mapped[int] = mapped_column(
        Integer, 
        ForeignKey("patient.patient_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    type_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("interaction_type.type_id"),
        nullable=False,
        index=True
    )
    interaction_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status_id: Mapped[int] = mapped_column(Integer, nullable=False)
    created_by_user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    last_modified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default_factory=lambda: datetime.now(UTC)
    )
    # Optional fields (with defaults) come after required fields
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True, default=None)
    ebm_gop_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, default=None)
    
    # Timestamps (init=False, so they don't affect ordering)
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
    
    # Relationships (optional, for easier querying)
    # patient: Mapped["Patient"] = relationship("Patient", back_populates="interactions")
    # interaction_type: Mapped["InteractionType"] = relationship("InteractionType")

