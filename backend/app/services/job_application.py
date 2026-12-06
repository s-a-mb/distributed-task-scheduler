from uuid import UUID
from datetime import datetime

from sqlalchemy.orm import Session
from sqlalchemy import select, or_

from collections.abc import Sequence


from app.models.job_application import JobApplication
from app.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationUpdate
)

def _commit(db: Session) -> None:
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

def create_application(
    db: Session,
    application: JobApplicationCreate
) -> JobApplication:

    db_application = JobApplication(**application.model_dump())
    
    db.add(db_application)
    _commit(db)
    db.refresh(db_application)

    return db_application

def get_applications(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    sort_by: str = "update_time",
    descending: bool = True,
    status_filter: str | None = None,
    search: str | None = None,
    after: datetime | None = None,
    before: datetime | None = None
) -> Sequence[JobApplication]:
    sort_column = getattr(JobApplication, sort_by)

    statement = select(JobApplication)

    if status_filter is not None:
        statement = statement.where(JobApplication.status == status_filter)

    if search is not None:
        term = f"%{search}%"

        statement = statement.where(
            or_(
                JobApplication.company_name.ilike(term),
                JobApplication.job_title.ilike(term),
            )
        )

    if after is not None:
        statement = statement.where(
            JobApplication.applied_time >= after
        )

    if before is not None:
            statement = statement.where(
                JobApplication.applied_time >= before
            )

    statement = (
        statement
        .order_by(
            sort_column.desc() if descending else sort_column.asc(),
            JobApplication.id.asc()
        )
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()

def get_application(
        db: Session,
        application_id: UUID
) -> JobApplication | None:

    db_application = db.get(JobApplication, application_id)
    
    return db_application

def update_application(
        db: Session,
        application_id: UUID,
        application: JobApplicationUpdate
) -> JobApplication | None:

    db_application = db.get(JobApplication, application_id)

    if db_application is None:
        return None

    update_data = application.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_application, field, value)

    _commit(db)
    db.refresh(db_application)

    return db_application

def delete_application(
    db: Session,
    application_id: UUID
) -> bool:
    db_application = db.get(JobApplication, application_id)
    
    if db_application is None:
        return False

    db.delete(db_application)
    _commit(db)

    return True
    