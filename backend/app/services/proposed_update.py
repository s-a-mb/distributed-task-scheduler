from sqlalchemy.orm import Session
from datetime import datetime
from sqlalchemy import select

from app.models.job_application import JobApplication
from app.models.proposed_update import ProposedUpdate
from app.models.email_message import EmailMessage
from app.models.enums import EmailCategory


PROPOSAL_MAPPING = {
    EmailCategory.APPLICATION_CONFIRMATION: {
        "event_type": "application_received",
        "title": "Application received",
        "proposed_status": None
    },
    EmailCategory.ASSESSMENT_INVITATION: {
        "event_type": "assessment_received",
        "title": "Assessment invitation received",
        "proposed_status": "assessment"
    },
    EmailCategory.INTERVIEW_INVITATION: {
        "event_type": "interview_scheduled",
        "title": "Interview scheduled",
        "proposed_status": "interviewing"
    },
    EmailCategory.REJECTION: {
        "event_type": "rejection_received",
        "title": "Application rejected",
        "proposed_status": "rejected"
    },
    EmailCategory.OFFER: {
        "event_type": "offer_received",
        "title": "Offer received",
        "proposed_status": "offer"
    }
}

def get_extracted_source(
          extraction_result: dict | None,
          field: str
) -> str | None:
     return (extraction_result or {}).get(field, {}).get("source_text")

def create_proposal(
        db: Session,
        email: EmailMessage,
        application: JobApplication,
        category: EmailCategory,
        extraction_result: dict | None
) -> ProposedUpdate | None:
    mapping = PROPOSAL_MAPPING.get(category)

    if mapping is None:
        return None

    proposal = db.scalar(
        select(ProposedUpdate).where(
            ProposedUpdate.email_message_id == email.id,
            ProposedUpdate.event_type == mapping["event_type"]
        )
    )

    if proposal is not None and proposal.review_status != "pending":
            return proposal

    if proposal is None:
        proposal = ProposedUpdate(
            email_message_id=email.id,
            job_application_id=application.id,
            event_type=mapping["event_type"],
        )
        db.add(proposal)

    proposal.title=mapping["title"]
    proposal.proposed_status=mapping["proposed_status"]

    proposal.description = (
         get_extracted_source(extraction_result, "interview_datetime")
         if category == EmailCategory.INTERVIEW_INVITATION
         else None
    )

    proposal.occurred_time = email.received

    return proposal



# for api endpoints

def get_proposed_updates(
    db: Session,
    review_status: str | None = None,
    skip: int = 0,
    limit: int = 100
) -> list[ProposedUpdate]:
    statement = select(ProposedUpdate)

    if review_status is not None:
        statement = statement.where(
            ProposedUpdate.review_status == review_status
        )

    statement = (
         statement
         .order_by(ProposedUpdate.create_time.desc())
         .offset(skip)
         .limit(limit)
    )

    return list(db.scalars(statement).all())
    