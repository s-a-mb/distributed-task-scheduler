from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.models.job_application import JobApplication
from app.schemas.job_application import JobApplicationCreate, JobApplicationRead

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