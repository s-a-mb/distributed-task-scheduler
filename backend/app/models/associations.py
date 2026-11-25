from sqlalchemy import Column, ForeignKey, Table
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base

application_email = Table(
    "application_email",
    Base.metadata,
    Column(
        "job_application_id",
        UUID(as_uuid=True),
        ForeignKey("job_application.id", ondelete="CASCADE"),
        primary_key=True
    ),
    Column(
        "email_message_id",
        UUID(as_uuid=True),
        ForeignKey("email_message.id", ondelete="CASCADE"),
        primary_key=True
    )
)