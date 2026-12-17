from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

class ProposedUpdateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email_message_id: UUID
    job_application_id: UUID
    event_type: str
    title: str
    review_status: str
    description: str | None
    occurred_time: datetime | None
    proposed_status: str
    create_time: datetime
    reviewed_time: datetime | None