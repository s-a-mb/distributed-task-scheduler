import uuid
from datetime import datetime
from typing import Optional, TYPE_CHECKING
from decimal import Decimal

from sqlalchemy import (
    Text,
    Numeric,
    DateTime,
    Enum,
    String,
    func
)

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.email_message import EmailMessage
    from app.models.application_event import ApplicationEvent
    from app.models.proposed_update import ProposedUpdate

class JobApplication(Base):
    __tablename__ = "job_application"

    emails: Mapped[list["EmailMessage"]] = relationship(
        secondary="application_email",
        back_populates="applications"
    )

    events: Mapped[list["ApplicationEvent"]] = relationship(
        back_populates="job_application",
        cascade="all, delete-orphan"
    )

    proposed_updates: Mapped[list["ProposedUpdate"]] = relationship(
        back_populates="job_application",
        cascade="all, delete-orphan"
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    company_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    job_title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    job_url: Mapped[Optional[str]] = mapped_column(
        String(2048),
        nullable=True
    )

    location: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True
    )

    employment_type: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True
    )

    salary_min: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2),
        nullable=True
    )

    salary_max: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        Enum(
            "noted",
            "applied",
            "assessment",
            "interviewing",
            "offer",
            "rejected",
            "withdraw",
            "archived",
            name="job_application_status"
        ),
        nullable=False,
        default="noted"
    )

    applied_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    follow_up_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    notes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )

    create_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    update_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )