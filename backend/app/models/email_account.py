import uuid
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import (
    DateTime,
    String,
    Text,
    func
    )
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.email_message import EmailMessage

class EmailAccount(Base):
    __tablename__ = "email_account"

    messages: Mapped[list["EmailMessage"]] = relationship(
        back_populates="email_account",
        passive_deletes="all"
    )

    id: Mapped[uuid.UUID] = mapped_column(
        # required val
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    provider: Mapped[str] = mapped_column(
        # add enums to validate allowed email providers at a later date
        String(20),
        nullable=False,
    )

    email_address: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    access_token_ENCR: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    refresh_token_ENCR: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )

    token_expiry: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    scopes: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list
    )

    sync_ptr: Mapped[Optional[str]] = mapped_column(
        String,
        nullable=True
    )

    last_sync: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="connected"
    )

    create_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )