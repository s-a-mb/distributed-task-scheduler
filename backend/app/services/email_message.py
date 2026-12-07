from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from collections.abc import Sequence

from app.models.email_message import EmailMessage
from app.schemas.email_message import EmailMessageCreate, EmailMessageRead

from app.utils.db import _commit

def create_email_msg(
    db: Session,
    email_msg: EmailMessageCreate
) -> EmailMessage:
    db_email_msg = EmailMessage(
        **email_msg.model_dump(),
        process_state="pending"
    )

    db.add(db_email_msg)
    _commit(db)
    db.refresh(db_email_msg)

    return db_email_msg

def get_email_msgs(
        db: Session,
        skip: int = 0,
        limit: int = 100
) -> Sequence[EmailMessage]:
    statement = (
        select(EmailMessage)
        .order_by(EmailMessage.received.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()

def get_email_msg(
        db: Session,
        email_msg_id: UUID
) -> EmailMessage | None:
    return db.get(EmailMessage, email_msg_id)