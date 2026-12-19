from googleapiclient.discovery import build
from sqlalchemy.orm import Session

from app.models.email_account import EmailAccount
from app.services.email_account import get_gmail_creds



# Returns a gmail api client to make API requests
def get_email_service(
        db: Session,
        account: EmailAccount
):
    creds = get_gmail_creds(db, account)

    return build(
        "gmail",
        "v1",
        credentials=creds,
        cache_discovery=False
    )

