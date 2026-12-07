from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.email_message import (
    EmailMessageCreate,
    EmailMessageRead
)
from app.services import email_message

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