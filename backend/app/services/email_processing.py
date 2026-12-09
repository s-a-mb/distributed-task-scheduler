from uuid import UUID

from sqlalchemy.orm import Session

from app.models.email_message import EmailMessage

from app.utils.db import _commit
from app.utils.email import normalize_text

# Handles:
    # Email retrieval and validation
    # Email content preparation
    # Email classification -> new file
    # Info extraction -> new file
    # Application matching -> new file
    # Proposed application updates -> new file
    # User review and confirmation
    # Finalization and error handling

def process_email_msg(
        db: Session,
        email_msg_id: UUID
) -> EmailMessage | None:
    email = db.get(EmailMessage, email_msg_id)

    if email is None:
        return None

    if email.process_state != "pending":
        return email

    norm_subject = normalize_text(email.subject)
    norm_body = normalize_text(email.message_body)

    print("Subject:", norm_subject)
    print("Body:", norm_body)

    email.process_state = "processing"

    _commit(db)
    db.refresh(email)

    # include further processing logic here

    return email