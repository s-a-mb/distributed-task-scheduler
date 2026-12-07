from sqlalchemy.orm import Session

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