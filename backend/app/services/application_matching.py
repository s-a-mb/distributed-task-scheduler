import re

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.job_application import JobApplication
from app.models.email_message import EmailMessage

from app.utils.db import _commit


def normalize_val(val: str) -> str:
    return re.sub(r"\s+", " ", val).strip().casefold()

def match_application(
        db: Session,
        extraction_result: dict | None
) -> JobApplication | None:

    if not extraction_result:
        return None

    # get company name and job title from extraction result
    company_data = extraction_result.get("company_name")
    job_data = extraction_result.get("job_title")

    company_name = company_data.get("value") if company_data else None
    job_title = job_data.get("value") if job_data else None

    if not company_name:
        return None

    statement = select(JobApplication).where(
        func.lower(func.trim(JobApplication.company_name))
        == company_name.strip().lower()
    )

    candidates = db.scalars(statement).all()

    if not candidates:
        return None

    # find any existing job application where company name matches

    if len(candidates) == 1:

        if job_title and (
            normalize_val(candidates[0].job_title)
            != normalize_val(job_title)
        ):
            return None


        # if there is only 1, return it

        return candidates[0]

    if not job_title:
        return None

    title_candidates = [
        candidate
        for candidate in candidates
        if normalize_val(candidate.job_title)
        == normalize_val(job_title)
    ]

    if len(title_candidates) == 1:
        return title_candidates[0]

    # Maybe add check for when there are matches with the same
    # company and position. Most recent activity?

    return None

def link_email_to_application(
        db: Session,
        email: EmailMessage,
        application: JobApplication
) -> None:
    if application not in email.applications:
        email.applications.append(application)
        _commit(db)
    
