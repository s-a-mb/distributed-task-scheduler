
from datetime import datetime, timezone

from sqlalchemy import select

from app.models.associations import application_email
from app.models.application_event import ApplicationEvent
from app.models.email_message import EmailMessage
from app.models.email_processing import EmailProcessing
from app.models.forwarding_address import ForwardingAddress
from app.models.job_application import JobApplication
from app.models.proposed_update import ProposedUpdate
from app.services.email_message import delete_email_msg
from app.services.job_application import delete_application


def create_email(db, address):
    forwarding_address = ForwardingAddress(email_address=address)
    db.add(forwarding_address)
    db.flush()

    email = EmailMessage(
        forwarding_address_id=forwarding_address.id,
        sender="recruiter@example.com",
        recipient=address,
        subject="Interview Invitation",
        message_body="We would like to interview you.",
        received=datetime.now(timezone.utc)
    )
    db.add(email)
    db.flush()

    return email


def create_application(db):
    application = JobApplication(
        company_name="Test Company",
        job_title="Software Developer"
    )
    db.add(application)
    db.flush()

    return application


def create_event(db, application, email=None):
    event = ApplicationEvent(
        job_application_id=application.id,
        email_message_id=email.id if email else None,
        event_type="interview_scheduled",
        title="Interview scheduled",
        occurred_time=datetime.now(timezone.utc)
    )
    db.add(event)
    db.flush()

    return event


def create_proposal(db, application, email):
    proposal = ProposedUpdate(
        email_message_id=email.id,
        job_application_id=application.id,
        event_type="interview_scheduled",
        title="Interview scheduled",
        proposed_status="interviewing"
    )
    db.add(proposal)
    db.flush()

    return proposal


def test_delete_application_cascades_events_and_proposals(db):
    application = create_application(db)
    email = create_email(db, "application-delete@example.com")

    event = create_event(db, application, email)
    proposal = create_proposal(db, application, email)

    application_id = application.id
    event_id = event.id
    proposal_id = proposal.id

    assert delete_application(db, application_id) is True

    assert db.get(JobApplication, application_id) is None
    assert db.get(ApplicationEvent, event_id) is None
    assert db.get(ProposedUpdate, proposal_id) is None


def test_delete_application_preserves_emails(db):
    application = create_application(db)
    email = create_email(db, "application-email@example.com")

    application.emails.append(email)
    db.flush()

    application_id = application.id
    email_id = email.id

    assert delete_application(db, application_id) is True

    assert db.get(JobApplication, application_id) is None
    assert db.get(EmailMessage, email_id) is not None

    association = db.execute(
        select(application_email).where(
            application_email.c.job_application_id == application_id,
            application_email.c.email_message_id == email_id
        )
    ).first()

    assert association is None


def test_delete_email_cascades_processing_and_proposals(db):
    application = create_application(db)
    email = create_email(db, "email-delete@example.com")

    processing = EmailProcessing(
        email_message_id=email.id,
        category="interview_invitation",
        classification_method="rule"
    )
    db.add(processing)

    proposal = create_proposal(db, application, email)

    db.flush()

    email_id = email.id
    proposal_id = proposal.id
    processing_id = processing.id

    assert delete_email_msg(db, email_id) is True

    assert db.get(EmailMessage, email_id) is None
    assert db.get(EmailProcessing, processing_id) is None
    assert db.get(ProposedUpdate, proposal_id) is None


def test_delete_email_preserves_event_and_nulls_email_reference(db):
    application = create_application(db)
    email = create_email(db, "email-event@example.com")

    event = create_event(db, application, email)

    email_id = email.id
    event_id = event.id

    assert delete_email_msg(db, email_id) is True

    db.expire_all()

    assert db.get(EmailMessage, email_id) is None

    remaining_event = db.get(ApplicationEvent, event_id)

    assert remaining_event is not None
    assert remaining_event.email_message_id is None
