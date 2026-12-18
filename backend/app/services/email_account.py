from sqlalchemy.orm import Session

from app.models.email_account import EmailAccount
from app.utils.db import _commit
from app.utils.token_encryption import encrypt_token


def save_gmail_account(
        db: Session,
        email_address: str,
        credentials
) -> EmailAccount:
    account = (
        db.query(EmailAccount)
        .filter(
            EmailAccount.provider == "gmail", # might later support other types, could become a var
            EmailAccount.email_address == email_address
        )
        .first()
    )

    if account is None:
        account = EmailAccount(
            provider="gmail",
            email_address=email_address,
        )
        db.add(account)

    account.access_token_ENCR = encrypt_token(credentials.token)

    if credentials.refresh_token:
        account.refresh_token_ENCR = encrypt_token(
            credentials.refresh_token
        )

    account.token_expiry = credentials.expiry
    account.scopes = credentials.scopes or [
        "https://www.googleapis.com/auth/gmail.readonly"
    ]
    account.status = "connected"

    _commit(db)

    return account