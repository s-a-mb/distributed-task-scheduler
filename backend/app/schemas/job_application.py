from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

ApplicationStatus = Literal[
    "noted",
    "applied",
    "assessment",
    "interviewing",
    "offer",
    "rejected",
    "withdraw",
    "archived"
]

# validates info before being passed into the API
class JobApplicationCreate(BaseModel):
    # Not Nullable
    company_name: str = Field(min_length=1, max_length=255)
    job_title: str = Field(min_length=1, max_length=255)

    # Nullable
    job_url: str | None = Field(default=None, max_length=2048)
    location: str | None = Field(default=None, max_length=255)
    employment_type: str | None = Field(default=None, max_length=50)
    salary_min: Decimal | None = Field(default=None, ge=0)
    salary_max: Decimal | None = Field(default=None, ge=0)
    applied_time: datetime | None = None
    follow_up_time: datetime | None = None
    notes: str | None = None

    status: ApplicationStatus = "noted"

# defines info returned from the api
class JobApplicationRead(JobApplicationCreate):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    create_time: datetime
    update_time: datetime

class JobApplicationUpdate(BaseModel):
    company_name: str | None = None
    job_title: str | None = None

    job_url: str | None = None
    location: str | None = None
    employment_type: str | None = None

    salary_min: Decimal | None = None
    salary_max: Decimal | None = None

    status: ApplicationStatus | None = None

    applied_time: datetime | None = None
    follow_up_time: datetime | None = None

    notes: str | None = None

    @field_validator("company_name", "job_title")
    @classmethod
    def required_fields_cannot_be_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value
