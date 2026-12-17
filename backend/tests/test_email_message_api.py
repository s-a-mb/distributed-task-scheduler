
from datetime import datetime, timezone
from uuid import uuid4

from app.models.email_message import EmailMessage
from app.models.forwarding_address import ForwardingAddress


def create_test_email(db, address="api-test@example.com"):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address=address
    )
    db.add(fw_address)
    db.flush()

    email = EmailMessage(
        forwarding_address_id=fw_address.id,
        sender="recruiter@example.com",
        recipient=fw_address.email_address,
        subject="Application confirmation",
        message_body="Thank you for applying.",
        received=now
    )
    db.add(email)
    db.flush()

    return email


# POST /email-messages

def test_create_email_message(client, db):
    now = datetime.now(timezone.utc)

    fw_address = ForwardingAddress(
        email_address="create-test@example.com"
    )
    db.add(fw_address)
    db.flush()

    response = client.post(
        "/email-messages",
        json={
            "forwarding_address_id": str(fw_address.id),
            "sender": "recruiter@example.com",
            "recipient": fw_address.email_address,
            "subject": "Application confirmation",
            "message_body": "Thank you for applying.",
            "received": now.isoformat()
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["process_state"] == "pending"
    assert data["sender"] == "recruiter@example.com"

    saved_email = db.get(EmailMessage, data["id"])

    assert saved_email is not None
    assert saved_email.process_state == "pending"


def test_create_email_message_invalid_request(client):
    response = client.post(
        "/email-messages",
        json={
            "sender": "recruiter@example.com"
        }
    )

    assert response.status_code == 422


# GET /email-messages

def test_get_email_messages(client, db):
    create_test_email(db, "list-test-1@example.com")
    create_test_email(db, "list-test-2@example.com")

    response = client.get("/email-messages")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2


def test_get_email_messages_pagination(client, db):
    create_test_email(db, "pagination-1@example.com")
    create_test_email(db, "pagination-2@example.com")
    create_test_email(db, "pagination-3@example.com")

    response = client.get(
        "/email-messages",
        params={"skip": 1, "limit": 1}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


# GET /email-messages/{id}

def test_get_email_message(client, db):
    email = create_test_email(db)

    response = client.get(
        f"/email-messages/{email.id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == str(email.id)
    assert data["sender"] == email.sender


def test_get_email_message_not_found(client):
    response = client.get(
        f"/email-messages/{uuid4()}"
    )

    assert response.status_code == 404


# PATCH /email-messages/{id}

def test_update_email_message(client, db):
    email = create_test_email(db)

    response = client.patch(
        f"/email-messages/{email.id}",
        json={"process_state": "failed"}
    )

    assert response.status_code == 200
    assert response.json()["process_state"] == "failed"

    db.refresh(email)

    assert email.process_state == "failed"


def test_update_email_message_not_found(client):
    response = client.patch(
        f"/email-messages/{uuid4()}",
        json={"process_state": "failed"}
    )

    assert response.status_code == 404


# DELETE /email-messages/{id}

def test_delete_email_message(client, db):
    email = create_test_email(db)
    email_id = email.id

    response = client.delete(
        f"/email-messages/{email_id}"
    )

    assert response.status_code == 204
    assert response.content == b""

    assert db.get(EmailMessage, email_id) is None


def test_delete_email_message_not_found(client):
    response = client.delete(
        f"/email-messages/{uuid4()}"
    )

    assert response.status_code == 404
