from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.email_message import (
    EmailMessageCreate,
    EmailMessageRead,
    EmailMessageUpdate
)
from app.services import email_message

from app.utils.http import raise_not_found

router = APIRouter(
    prefix="/email-messages",
    tags=["Email Messages"]
)


@router.post(
    "",
    response_model=EmailMessageRead,
    status_code=status.HTTP_201_CREATED
)
def create_email_msg(
    email: EmailMessageCreate,
    db: Session = Depends(get_db)
):
    return email_message.create_email_msg(db, email)


@router.get(
    "",
    response_model=list[EmailMessageRead]
)
def get_email_msgs(
    db: Session = Depends(get_db),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100)
):
    return email_message.get_email_msgs(db, skip, limit)


@router.get(
    "/{email_msg_id}",
    response_model=EmailMessageRead
)
def get_email_msg(
    email_msg_id: UUID,
    db: Session = Depends(get_db)
):
    email = email_message.get_email_msg(db, email_msg_id)

    if email is None:
        raise_not_found("Email message not found")

    return email


@router.patch(
    "/{email_msg_id}",
    response_model=EmailMessageRead
)
def update_email_msg(
    email_msg_id: UUID,
    email: EmailMessageUpdate,
    db: Session = Depends(get_db)
):
    update = email_message.update_email_msg(
        db,
        email_msg_id,
        email
    )

    if update is None:
        raise_not_found("Email message not found")

    return update


@router.delete(
    "/{email_msg_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_application(
    email_msg_id: UUID,
    db: Session = Depends(get_db)
):
    deleted = email_message.delete_email_msg(db, email_msg_id)

    if not deleted:
            raise_not_found("Email message not found")