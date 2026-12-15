from uuid import UUID

from app.database import session_local
from app.services.email_processing import process_email_msg

email_id = UUID("fca5796b-90cf-4a82-a0c3-7e08e2a6fa0d")

with session_local() as db:
    result = process_email_msg(db, email_id)

    if result is None:
        print("Email not found.")
    else:
        print(f"Processing state: {result.process_state}")