from fastapi import APIRouter, Depends, status, HTTPException, Query
from uuid import UUID
from sqlalchemy.orm import Session
from typing import Literal
from datetime import datetime

from app.dependencies import get_db
from app.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationRead,
    JobApplicationUpdate
)
from app.services import job_application

router = APIRouter(
    prefix="/applications",
    tags=["Applications"]
)


@router.post(
    "",
    response_model=JobApplicationRead,
    status_code=status.HTTP_201_CREATED
)
def create_application(
    application: JobApplicationCreate,
    db: Session = Depends(get_db)
):
    return job_application.create_application(db, application)


@router.get(
    "",
    response_model=list[JobApplicationRead]
)
def get_applications(
    db: Session = Depends(get_db),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    sort_by: Literal[
        "company_name",
        "job_title",
        "status",
        "applied_time",
        "create_time",
        "update_time",
    ] = "update_time",
    descending: bool = True,
    status_filter: Literal[
        "noted",
        "applied",
        "assessment",
        "interviewing",
        "offer",
        "rejected",
        "withdraw",
        "archived",
    ] | None = None,
    search: str | None = Query(default=None, min_length=1, max_length=255),
    after: datetime | None = None,
    before: datetime | None = None
):

    if (
        after is not None
        and before is not None
        and after > before
    ):
        raise HTTPException(
            status_code=400,
            detail="after filter must be earlier than before filter"
        )
    
    return job_application.get_applications(
        db,
        skip,
        limit,
        sort_by,
        descending,
        status_filter,
        search,
        after,
        before
    )


@router.get(
    "/{application_id}",
    response_model=JobApplicationRead
)
def get_application(
    application_id: UUID,
    db: Session = Depends(get_db)
):
    cache = job_application.get_application(db, application_id)

    if cache is None:
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job application not found"
            )

    return cache


@router.patch(
    "/{application_id}",
    response_model=JobApplicationRead
)
def patch_application(
    application_id: UUID,
    application: JobApplicationUpdate,
    db: Session = Depends(get_db)
):
    updated = job_application.update_application(db, application_id, application)

    if updated is None:
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job application not found"
            )

    return updated


@router.delete(
    "/{application_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_application(
    application_id: UUID,
    db: Session = Depends(get_db)
):
    deleted = job_application.delete_application(db, application_id)

    if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job application not found"
            )