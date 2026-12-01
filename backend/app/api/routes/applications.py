from fastapi import APIRouter, Depends, status, HTTPException
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.dependencies import get_db
from app.models.job_application import JobApplication
from app.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationRead,
    JobApplicationUpdate
)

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
    db_application = JobApplication(**application.model_dump())

    db.add(db_application)
    db.commit()
    db.refresh(db_application)

    return db_application

@router.get(
    "",
    response_model=list[JobApplicationRead]
)
def get_applications( db: Session = Depends(get_db)):
    applications = db.scalars(
        select(JobApplication)
    ).all()

    return applications

@router.get(
    "/{application_id}",
    response_model=JobApplicationRead
)
def get_application(
    application_id: UUID,
    db: Session = Depends(get_db)
):
    db_application = db.get(JobApplication, application_id)

    if db_application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job application not found"
        )

    return db_application

@router.patch(
    "/{application_id}",
    response_model=JobApplicationRead
)
def patch_application(
    application_id: UUID,
    application: JobApplicationUpdate,
    db: Session = Depends(get_db)
):
    db_application = db.get(JobApplication, application_id)

    if db_application is None:
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job application not found"
            )

    update_data = application.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_application, field, value)

    db.commit()
    db.refresh(db_application)

    return db_application

@router.delete(
    "/{application_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_application(
    application_id: UUID,
    db: Session = Depends(get_db)
):
    db_application = db.get(JobApplication, application_id)

    if db_application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job application not found"
        )

    db.delete(db_application)
    db.commit()