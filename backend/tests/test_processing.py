from datetime import datetime, timezone

import pytest
from sqlalchemy import select, func

from app.models.email_message import EmailMessage
from app.models.email_processing import EmailProcessing
from app.models.forwarding_address import ForwardingAddress
from app.models.proposed_update import ProposedUpdate
from app.models.job_application import JobApplication

from app.models.enums import EmailCategory

from app.services.email_processing import process_email_msg



def test_process_email_marks_email_processed(db):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address="processing-test@example.com"
    )
    db.add(fw_address)
    db.flush()

    email = EmailMessage(
        forwarding_address_id=fw_address.id,
        sender="newsletter@example.com",
        recipient=fw_address.email_address,
        subject="Weekly Newsletter",
        message_body="Here is your weekly newsletter.",
        received=now
    )
    db.add(email)
    db.flush()

    result = process_email_msg(db, email.id)

    assert result is not None
    assert result.process_state == "processed"

    processing = db.scalar(
        select(EmailProcessing).where(
            EmailProcessing.email_message_id == email.id
        )
    )

    assert processing is not None
    assert processing.category == "unknown"
    assert processing.classification_method == "rule_based"
    assert processing.classifier_version == "1.0"
    assert processing.extraction_result is not None



def test_process_email_does_not_reprocess_processed_email(db):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address="already-processed@example.com"
    )
    db.add(fw_address)
    db.flush()

    email = EmailMessage(
        forwarding_address_id=fw_address.id,
        sender="newsletter@example.com",
        recipient=fw_address.email_address,
        subject="Weekly Newsletter",
        message_body="Here is your weekly newsletter.",
        received=now,
        process_state="processed"
    )
    db.add(email)
    db.flush()

    result = process_email_msg(db, email.id)

    assert result is not None
    assert result.process_state == "processed"

    processing_records = db.scalars(
        select(EmailProcessing).where(
            EmailProcessing.email_message_id == email.id
        )
    ).all()

    assert len(processing_records) == 0



def test_process_email_retries_failed_email(db):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address="retry-test@example.com"
    )
    db.add(fw_address)
    db.flush()

    email = EmailMessage(
        forwarding_address_id=fw_address.id,
        sender="newsletter@example.com",
        recipient=fw_address.email_address,
        subject="Weekly Newsletter",
        message_body="Here is your weekly newsletter.",
        received=now,
        process_state="failed"
    )
    db.add(email)
    db.flush()

    result = process_email_msg(db, email.id)

    assert result is not None
    assert result.process_state == "processed"

    processing = db.scalar(
        select(EmailProcessing).where(
            EmailProcessing.email_message_id == email.id
        )
    )

    assert processing is not None



def test_process_email_without_matching_application(db):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address="no-match-test@example.com"
    )
    db.add(fw_address)
    db.flush()

    email = EmailMessage(
        forwarding_address_id=fw_address.id,
        sender="recruiter@example.com",
        recipient=fw_address.email_address,
        subject="Opportunity at Example Corp",
        message_body="We have an opportunity for you.",
        received=now
    )
    db.add(email)
    db.flush()

    result = process_email_msg(db, email.id)

    assert result is not None
    assert result.process_state == "processed"
    assert len(result.applications) == 0

    processing = db.scalar(
        select(EmailProcessing).where(
            EmailProcessing.email_message_id == email.id
        )
    )
    assert processing is not None

    proposals = db.scalars(
        select(ProposedUpdate).where(
            ProposedUpdate.email_message_id == email.id
        )
    ).all()

    assert len(proposals) == 0



def test_process_email_updates_existing_processing_record(db):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address="existing-processing-test@example.com"
    )
    db.add(fw_address)
    db.flush()

    email = EmailMessage(
        forwarding_address_id=fw_address.id,
        sender="newsletter@example.com",
        recipient=fw_address.email_address,
        subject="Weekly Newsletter",
        message_body="Here is your weekly newsletter.",
        received=now,
        process_state="failed"
    )
    db.add(email)
    db.flush()

    processing = EmailProcessing(
        email_message_id=email.id,
        category=EmailCategory.APPLICATION_CONFIRMATION,
        classification_method="old_method",
        classifier_version="old_version",
        extraction_result={"old": "data"}
    )
    db.add(processing)
    db.flush()

    original_processing_id = processing.id

    result = process_email_msg(db, email.id)

    assert result is not None
    assert result.process_state == "processed"

    updated_processing = db.scalar(
        select(EmailProcessing).where(
            EmailProcessing.email_message_id == email.id
        )
    )

    assert updated_processing is not None
    assert updated_processing.id == original_processing_id
    assert updated_processing.classification_method == "rule_based"
    assert updated_processing.classifier_version == "1.0"
    assert updated_processing.extraction_result != {"old": "data"}

    processing_count = db.scalar(
        select(func.count()).select_from(EmailProcessing).where(
            EmailProcessing.email_message_id == email.id
        )
    )
    assert processing_count == 1



def test_process_email_marks_email_failed_on_exception(db, monkeypatch):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address="failure-test@example.com"
    )
    db.add(fw_address)
    db.flush()

    email = EmailMessage(
        forwarding_address_id=fw_address.id,
        sender="newsletter@example.com",
        recipient=fw_address.email_address,
        subject="Weekly Newsletter",
        message_body="Here is your weekly newsletter.",
        received=now
    )
    db.add(email)
    db.flush()

    def raise_error(*args, **kwargs):
        raise ValueError("Simulated processing failure")

    monkeypatch.setattr(
        "app.services.email_processing.classify_email",
        raise_error
    )

    with pytest.raises(ValueError, match="Simulated processing failure"):
        process_email_msg(db, email.id)

    db.refresh(email)
    assert email.process_state == "failed"




def test_process_email_matches_application_and_creates_proposal(db):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address="matching-test@example.com"
    )
    application = JobApplication(
        company_name="Vertex Systems",
        job_title="Python Software Engineer"
    )

    db.add_all([fw_address, application])
    db.flush()

    email = EmailMessage(
        forwarding_address_id=fw_address.id,
        sender="recruiter@vertexsystems.ca",
        recipient=fw_address.email_address,
        subject="Interview Invitation - Vertex Systems",
        message_body=(
            "Thank you for your application for the "
            "Python Software Engineer position at Vertex Systems. "
            "We would like to invite you to interview."
        ),
        received=now
    )
    db.add(email)
    db.flush()

    result = process_email_msg(db, email.id)

    assert result is not None
    assert result.process_state == "processed"

    assert len(result.applications) == 1
    assert result.applications[0].id == application.id

    proposal = db.scalar(
        select(ProposedUpdate).where(
            ProposedUpdate.email_message_id == email.id
        )
    )

    assert proposal is not None
    assert proposal.job_application_id == application.id
    assert proposal.event_type == "interview_scheduled"
    assert proposal.proposed_status == "interviewing"
