
from app.database import session_local
from app.services.application_matching import match_application, link_email_to_application
from app.models.email_message import EmailMessage


email_id = "fca5796b-90cf-4a82-a0c3-7e08e2a6fa0d"

with session_local() as db:
    email = db.get(EmailMessage, email_id)

    if email is None:
        print("Email not found.")
    elif email.processing_result is None:
        print("Email has not been processed.")
    else:
        extraction_result = email.processing_result.extraction_result

        application = match_application(db, extraction_result)

        if application is None:
            print("No matching application found.")
        else:
            print(f"Matched application: {application.company_name}")
            print(f"Job title: {application.job_title}")
            print(f"Application ID: {application.id}")

            link_email_to_application(db, email, application)
            print("Email linked successfully")
            print("Linked applications:", [
                app.company_name for app in email.applications
            ])
