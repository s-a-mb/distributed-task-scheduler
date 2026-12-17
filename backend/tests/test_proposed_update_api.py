
from datetime import datetime, timezone
from uuid import uuid4

from app.models.email_message import EmailMessage
from app.models.forwarding_address import ForwardingAddress
from app.models.job_application import JobApplication
from app.models.proposed_update import ProposedUpdate


def create_test_proposal(db, address):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address=address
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

    return proposal


# GET /proposed-updates

def test_get_proposed_updates(client, db):
    create_test_proposal(db, "list-1@example.com")
    create_test_proposal(db, "list-2@example.com")

    response = client.get("/proposed-updates")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]["event_type"] == "interview_scheduled"


def test_get_proposed_updates_filter_by_status(client, db):
    pending = create_test_proposal(
        db, "filter-pending@example.com"
    )
    approved = create_test_proposal(
        db, "filter-approved@example.com"
    )

    approved.review_status = "approved"
    approved.reviewed_time = datetime.now(timezone.utc)

    db.flush()
        
    response = client.get(
        "/proposed-updates",
        params={"review_status": "pending"}
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == str(pending.id)


def test_get_proposed_updates_pagination(client, db):
    create_test_proposal(db, "page-1@example.com")
    create_test_proposal(db, "page-2@example.com")
    create_test_proposal(db, "page-3@example.com")

    response = client.get(
        "/proposed-updates",
        params={"skip": 1, "limit": 1}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_proposed_updates_invalid_status(client):
    response = client.get(
        "/proposed-updates",
        params={"review_status": "invalid"}
    )

    assert response.status_code == 422


# POST /proposed-updates/{id}/approve

def test_approve_proposed_update(client, db):
    proposal = create_test_proposal(
        db, "approve-api@example.com"
    )

    response = client.post(
        f"/proposed-updates/{proposal.id}/approve"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == str(proposal.id)
    assert data["review_status"] == "approved"
    assert data["reviewed_time"] is not None

    db.refresh(proposal.job_application)

    assert proposal.job_application.status == "interviewing"


def test_approve_proposed_update_not_found(client):
    response = client.post(
        f"/proposed-updates/{uuid4()}/approve"
    )

    assert response.status_code == 404


# PATCH /proposed-updates/{id}/dismiss

def test_dismiss_proposed_update(client, db):
    proposal = create_test_proposal(
        db, "dismiss-api@example.com"
    )

    response = client.patch(
        f"/proposed-updates/{proposal.id}/dismiss"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == str(proposal.id)
    assert data["review_status"] == "dismissed"
    assert data["reviewed_time"] is not None

    db.refresh(proposal.job_application)

    assert proposal.job_application.status == "noted"


def test_dismiss_proposed_update_not_found(client):
    response = client.patch(
        f"/proposed-updates/{uuid4()}/dismiss"
    )

    assert response.status_code == 404
