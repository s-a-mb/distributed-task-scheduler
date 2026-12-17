from uuid import UUID
from sqlalchemy import select

from app.database import session_local
from app.services.email_processing import process_email_msg
from app.models.proposed_update import ProposedUpdate

email_id = UUID("fca5796b-90cf-4a82-a0c3-7e08e2a6fa0d")

with session_local() as db:
    result = process_email_msg(db, email_id)
    
    proposal = db.scalar(
    select(ProposedUpdate).where(
        ProposedUpdate.email_message_id == email_id
        )
    )

    if proposal:
        print(proposal.event_type)
        print(proposal.title)
        print(proposal.proposed_status)
        print(proposal.review_status)
        print(proposal.occurred_time)
    else:
        print("No proposal created")

    if result is None:
        print("Email not found.")
    else:
        print(f"Processing state: {result.process_state}")