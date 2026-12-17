from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
import pytest

from app.models.application_event import ApplicationEvent
from app.models.email_message import EmailMessage
from app.models.forwarding_address import ForwardingAddress
from app.models.job_application import JobApplication
from app.models.proposed_update import ProposedUpdate

from app.services.proposed_update import approve_proposal, dismiss_proposal


@pytest.fixture
def proposal_setup(db):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address="test-forwarding@example.com"
    )
    application = JobApplication(
        company_name="Test Company",
        job_title="Software Developer"
    )

    db.add_all([fw_address, application])
    db.flush()

    email = EmailMessage(
        forwarding_address_id=fw_address.id,
        sender="recruiter@example.com",
        recipient=fw_address.email_address,
        subject="Interview Invitation",
        message_body="We would like to interview you.",
        received=now
    )
    db.add(email)
    db.flush()

    proposal = ProposedUpdate(
        email_message_id=email.id,
        job_application_id=application.id,
        event_type="interview_scheduled",
        title="Interview scheduled",
        proposed_status="interviewing",
        occurred_time=now
    )
    db.add(proposal)
    db.flush()

    return {
        "application": application,
        "email": email,
        "proposal": proposal,
        "now": now
    }


def test_approve_proposal_creates_event_and_updates_status(
        db,
        proposal_setup
):
    application = proposal_setup["application"]
    proposal = proposal_setup["proposal"]
    email = proposal_setup["email"]

    result = approve_proposal(db, proposal.id)


    # Approved proposal
    assert result is not None
    assert result.review_status == "approved"
    assert result.reviewed_time is not None

    db.refresh(application)
    assert application.status == "interviewing"

    # One event was created
    events = db.scalars(
        select(ApplicationEvent).where(
            ApplicationEvent.job_application_id == application.id
        )
    ).all()

    assert len(events) == 1
    assert events[0].event_type == "interview_scheduled"
    assert events[0].email_message_id == email.id


def test_approving_proposal_twice_does_not_duplicate_event(
        db,
        proposal_setup
):
    application = proposal_setup["application"]
    proposal = proposal_setup["proposal"]
    email = proposal_setup["email"]

    result = approve_proposal(db, proposal.id)  

    approve_proposal(db, proposal.id)
    approve_proposal(db, proposal.id)

    events = db.scalars(
        select(ApplicationEvent).where(
            ApplicationEvent.job_application_id == application.id
        )
    ).all()

    assert len(events) == 1



def test_dismiss_proposal_does_not_create_event(
        db,
        proposal_setup
):
    application = proposal_setup["application"]
    proposal = proposal_setup["proposal"]
    email = proposal_setup["email"]

    result = dismiss_proposal(db, proposal.id)

    assert result is not None
    assert result.review_status == "dismissed"
    assert result.reviewed_time is not None

    db.refresh(application)
    assert application.status == "noted"

    events = db.scalars(
        select(ApplicationEvent).where(
            ApplicationEvent.job_application_id == application.id
        )
    ).all()

    assert len(events) == 0



def test_dismissing_already_reviewed_proposal_does_not_change_it(
        db,
        proposal_setup
):
    proposal = proposal_setup["proposal"]
    now = proposal_setup["now"]

    proposal.review_status = "approved"
    proposal.reviewed_time = now
    db.flush

    result = dismiss_proposal(db, proposal.id)

    assert result is not None
    assert result.review_status == "approved"
    assert result.reviewed_time == now



def test_approve_missing_proposal_returns_none(db):
    result = approve_proposal(db, uuid4())

    assert result is None
