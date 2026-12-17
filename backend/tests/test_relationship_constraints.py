from datetime import datetime, timezone
import pytest
from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError

from app.models.application_event import ApplicationEvent
from app.models.associations import application_email
from app.models.email_message import EmailMessage
from app.models.forwarding_address import ForwardingAddress
from app.models.job_application import JobApplication
from app.models.proposed_update import ProposedUpdate


def create_email(db):
    address = ForwardingAddress(
        email_address="forward@example.com"
    )
    db.add(address)
    db.flush()

    email = EmailMessage(
        forwarding_address_id=address.id,
        sender="sender@example.com",
        recipient="recipient@example.com",
        subject="Test email",
        message_body="Test body",
        received=datetime.now(timezone.utc),
    )
    db.add(email)
    db.flush()
    return email


def create_application(db):
    application = JobApplication(
        company_name="Test Company",
        job_title="Software Developer",
    )
    db.add(application)
    db.flush()
    return application


def test_duplicate_application_email_association_fails(db):
    email = create_email(db)
    application = create_application(db)

    db.execute(
        insert(application_email).values(
            job_application_id=application.id,
            email_message_id=email.id,
        )
    )

    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.execute(
                insert(application_email).values(
                    job_application_id=application.id,
                    email_message_id=email.id,
                )
            )


def test_duplicate_proposed_update_event_type_fails(db):
    email = create_email(db)
    application = create_application(db)

    first_proposal = ProposedUpdate(
        email_message_id=email.id,
        job_application_id=application.id,
        event_type="interview_scheduled",
        title="Interview scheduled",
    )
    db.add(first_proposal)
    db.flush()

    second_proposal = ProposedUpdate(
        email_message_id=email.id,
        job_application_id=application.id,
        event_type="interview_scheduled",
        title="Another interview scheduled",
    )
    db.add(second_proposal)

    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.flush()
