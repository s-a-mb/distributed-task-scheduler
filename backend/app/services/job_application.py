from uuid import UUID
from fastapi import status, HTTPException

from sqlalchemy.orm import Session
from sqlalchemy import select


from app.models.job_application import JobApplication
from app.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationRead,
    JobApplicationUpdate
)

def create_application(
    db: Session,
    application: JobApplicationCreate
) -> JobApplication:

    db_application = JobApplication(**application.model_dump())
    
    db.add(db_application)
    db.commit()
    db.refresh(db_application)

    return db_application

def get_applications(db: Session) -> list[JobApplication]:

    db_applications = db.scalars(
        select(JobApplication)
    ).all()

    return db_applications
    # return object needs to be a list or smth

def get_application(
        db: Session,
        application_id: UUID
) -> JobApplication:

    db_application = db.get(JobApplication, application_id)

    if db_application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job application not found"
        )

    return db_application

def update_application(
        db: Session,
        application_id: UUID,
        application: JobApplicationUpdate
) -> JobApplication:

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

def delete_application(
    db: Session,
    application_id: UUID
) -> bool:
    db_application = db.get(JobApplication, application_id)
    
    if db_application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job application not found"
        )

    db.delete(db_application)
    db.commit()

    return True
    