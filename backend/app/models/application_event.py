import uuid
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import (
    String,
    ForeignKey,
    DateTime,
    Enum,
    Text,
    func
)

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.email_message import EmailMessage
    from app.models.job_application import JobApplication

class ApplicationEvent(Base):
    __tablename__ = "application_event"

    job_application: Mapped["JobApplication"] = relationship(
        back_populates="events"
    )

    email_message: Mapped[Optional["EmailMessage"]] = relationship(
        back_populates="application_event"
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    job_application_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("job_application.id", ondelete="CASCADE"),
        nullable=False
    )

    email_message_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("email_message.id", ondelete="SET NULL"),
        nullable=True
    )

    event_type: Mapped[str] = mapped_column(
        Enum(
            "application_submitted",
            "application_received",
            "assessment_received",
            "interview_scheduled",
            "interview_completed",
            "follow_up_sent",
            "rejection_received",
            "offer_received",
            "status_changed",
            "note_added",
            name="application_event_type",
        ),
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )

    occurred_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    create_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )