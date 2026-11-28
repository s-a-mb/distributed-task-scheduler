import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.email_message import EmailMessage

class ForwardingAddress(Base):
    __tablename__ = "forwarding_address"

    messages: Mapped[list["EmailMessage"]] = relationship(
            back_populates="forwarding_address",
            passive_deletes="all"
        )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    email_address: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True
    )

    # Add proper authentication later

    # secret: Mapped[str] = mapped_column(
    #     String(255),
    #     nullable=False
    # )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )

    create_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )