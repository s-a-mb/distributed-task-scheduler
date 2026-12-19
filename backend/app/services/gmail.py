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


# pulls a list of emails based on an EmailAccount. 
# page_token refers to emails on a specific page for faster lookup

def list_gmail_messages(
        db: Session,
        account: EmailAccount,
        page_token: str | None = None,
        max_results: int = 100
):
    service = get_email_service(db, account)

    response = (
        service().users
        .messages()
        .list(
            userId="me",
            maxResults=max_results,
            pageToken=page_token
        )
        .execute()
    )

    return response

def get_gmail_message(
        db: Session,
        account: EmailAccount,
        message_id: str
):
    service = get_email_service(db, account)

    return(
        service.users()
        .messages()
        .get(
            userId="me",
            id=message_id,
            format="full"
        )
        .execute()
    )