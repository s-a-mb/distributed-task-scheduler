import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    DateTime,
    Float,
    String,
    ForeignKey,
    CheckConstraint,
    Enum as SAEnum,
    func
)

from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import EmailCategory

if TYPE_CHECKING:
    from app.models.email_message import EmailMessage

class EmailProcessing(Base):
    __tablename__ = "email_processing"

    __table_args__ = (
        CheckConstraint(
            "confidence IS NULL or confidence BETWEEN 0 AND 1",
            name="ck_email_processing_confidence"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    email_message_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("email_message.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    email_message: Mapped["EmailMessage"] = relationship(
        back_populates="processing_result"
    )

    category : Mapped[EmailCategory] = mapped_column(
        SAEnum(
            EmailCategory,
            name="email_category",
            values_callable=lambda categories: [
                category.value for category in categories
            ],
        ),
        nullable=False
    )

    confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    classification_method: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    classifier_version: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    create_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    processed_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    extraction_result: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True
    )