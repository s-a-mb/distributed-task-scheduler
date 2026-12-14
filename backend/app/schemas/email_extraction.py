from datetime import datetime, date
from pydantic import BaseModel, ConfigDict

class ExtractedValue(BaseModel):
    value: str | datetime | date | None = None
    source_text: str | None = None

class EmailExtraction(BaseModel):
    company_name: ExtractedValue | None = None
    job_title: ExtractedValue | None = None
    contact_name: ExtractedValue | None = None
    contact_email: ExtractedValue | None = None

    interview_datetime: ExtractedValue | None = None
    interview_format: ExtractedValue | None = None
    interview_location: ExtractedValue | None = None

    deadline: ExtractedValue | None = None
    next_action: ExtractedValue | None = None