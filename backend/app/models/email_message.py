import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    DateTime,
    String,
    ForeignKey,
    Text,
    UniqueConstraint,
    CheckConstraint,
    Enum,
    func
)

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

class EmailMessage(Base):
    __tablename__ = "email_message"

    __table_args__ = (
        UniqueConstraint(
            "email_account_id",
            "provider_message_id",
            name="uq_email_account_provider_message"
        ),
        CheckConstraint(
             """
            (email_account_id IS NOT NULL AND forwarding_address_id IS NULL)
            OR
            (email_account_id IS NULL AND forwarding_address_id IS NOT NULL)
            """,
            name="ck_email_message_exactly_one_source"
        )
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    email_account_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("email_account_id", ondelete="RESTRICT"),
        nullable=True
    )

    forwarding_address_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("forwarding_address_id", ondelete="RESTRICT"),
        nullable=True
    )

    provider_message_id: Mapped[Optional[str]] = mapped_column(
        String(512),
        nullable=True
    )

    message_id: Mapped[Optional[str]] = mapped_column(
        String(998),
        nullable=True
    )

    sender: Mapped[str] = mapped_column(
        String(320),
        nullable=False
    )

    recipient: Mapped[str] = mapped_column(
        String(320),
        nullable=False
    )

    subject: Mapped[Optional[str]] = mapped_column(
        String(998),
        nullable=True
    )

    message_body: Mapped[Optional[str]] = mapped_column(
        Text,   # To parse HTML later on, as well as content and attachment support
        nullable=True
    )

    received: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    process_state: Mapped[bool] = mapped_column(
        Enum(
            "pending",
            "processing",
            "processed",
            "failed"
        ),
        default="pending",
        nullable=False
    )

    create_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )



