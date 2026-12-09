from enum import Enum

class EmailCategory(str, Enum):
    APPLICATION_CONFIRMATION = "application_confirmation"
    ASSESSMENT_INVITATION = "assessment_invitation"
    INTERVIEW_INVITATION = "interview_invitation"
    REJECTION = "rejection"
    OFFER = "offer"
    RECRUITER_COMMUNICATION = "recruiter_communication"
    UNRELATED = "unrelated"
    UNKNOWN = "unknown"

def classify_email(subject: str, body: str) -> EmailCategory:
    content = f"{subject} {body}".lower()

    if any(term in content for term in [
        "we regret to inform",
        "unfortunately, we will not",
        "not moving forward",
        "your application was unsuccessful",
    ]):
        return EmailCategory.REJECTION

    if any(term in content for term in [
        "pleased to offer",
        "formal offer",
        "offer of employment",
        "employment offer",
    ]):
        return EmailCategory.OFFER

    if any(term in content for term in [
        "interview invitation",
        "schedule an interview",
        "invite you to interview",
        "interview availability"
    ]):
        return EmailCategory.INTERVIEW_INVITATION

    if any(term in content for term in [
        "complete the assessment",
        "coding assessment",
        "technical assessment",
        "online assessment",
    ]):
        return EmailCategory.ASSESSMENT_INVITATION

    if any(term in content for term in [
        "application has been received",
        "thank you for applying",
        "successfully submitted your application",
        "application confirmation",
    ]):
        return EmailCategory.APPLICATION_CONFIRMATION

    
    if any(term in content for term in [
        "recruiter",
        "opportunity at",
        "interested in discussing a role",
        "potential opportunity",
    ]):
        return EmailCategory.RECRUITER_COMMUNICATION

    return EmailCategory.UNKNOWN
