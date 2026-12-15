import uuid
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import (
    String,
    ForeignKey,
    DateTime, 
    Enum,
    Text,
    func,
    UniqueConstraint
)

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.email_message import EmailMessage
    from app.models.job_application import JobApplication



class ProposedUpdate(Base):
    __tablename__ = "proposed_update"


    __table_args__ = (
        UniqueConstraint(
            "email_message_id",
            "event_type",
            name="uq_proposed_update_email_event"
        ),
    )

    email_message: Mapped["EmailMessage"] = relationship(
        back_populates="proposed_updates"
    )

    job_application: Mapped["JobApplication"] = relationship(
        back_populates="proposed_updates"
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    email_message_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("email_message.id", ondelete="CASCADE"),
        nullable=False
    )

    job_application_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("job_application.id", ondelete="CASCADE"),
        nullable=False
    )

    event_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )

    occurred_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    proposed_status: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True
    )

    review_status: Mapped[str] = mapped_column(
        Enum(
            "pending",
            "approved",
            "dismissed",
            name="proposed_update_review_status"
        ),
        nullable=False,
        default="pending"
    )

    create_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    reviewed_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )