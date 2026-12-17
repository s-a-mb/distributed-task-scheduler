
from datetime import datetime, timezone

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.email_account import EmailAccount
from app.models.email_message import EmailMessage
from app.models.forwarding_address import ForwardingAddress


def create_email_account(db, email_address):
    account = EmailAccount(
        provider="gmail",
        email_address=email_address,
        access_token_ENCR="test-token",
    )
    db.add(account)
    db.flush()
    return account


def create_forwarding_address(db, email_address):
    address = ForwardingAddress(email_address=email_address)
    db.add(address)
    db.flush()
    return address


def create_email(**kwargs):
    defaults = {
        "sender": "sender@example.com",
        "recipient": "recipient@example.com",
        "subject": "Test email",
        "message_body": "Test body",
        "received": datetime.now(timezone.utc),
    }
    return EmailMessage(**(defaults | kwargs))


def test_email_requires_exactly_one_source(db):
    db.add(create_email())

    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.flush()


def test_email_cannot_have_both_sources(db):
    account = create_email_account(db, "account@example.com")
    address = create_forwarding_address(db, "forward@example.com")

    db.add(create_email(
        email_account_id=account.id,
        forwarding_address_id=address.id,
    ))

    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.flush()


def test_duplicate_provider_message_id_in_same_account_fails(db):
    account = create_email_account(db, "account@example.com")

    db.add(create_email(
        email_account_id=account.id,
        provider_message_id="duplicate-id",
    ))
    db.flush()

    db.add(create_email(
        email_account_id=account.id,
        provider_message_id="duplicate-id",
    ))

    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.flush()


def test_same_provider_message_id_allowed_across_accounts(db):
    first_account = create_email_account(db, "first@example.com")
    second_account = create_email_account(db, "second@example.com")

    db.add_all([
        create_email(
            email_account_id=first_account.id,
            provider_message_id="shared-id",
        ),
        create_email(
            email_account_id=second_account.id,
            provider_message_id="shared-id",
        ),
    ])

    db.flush()
