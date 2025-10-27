from datetime import UTC, datetime
from typing import Optional

from sqlalchemy import Integer, String, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..core.db.database import Base


class InteractionType(Base):
    __tablename__ = "interaction_type"

    type_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, nullable=False, init=False
    )
    type_name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True, default=None)
    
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

