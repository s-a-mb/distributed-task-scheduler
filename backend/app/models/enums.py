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