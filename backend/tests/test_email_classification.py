import pytest

from app.services.email_classification import classify_email
from app.models.enums import EmailCategory

def test_cls_rj():
    assert (classify_email(
        "Application update",
        "Unfortunately, we will not be moving forward with you application."
    )) == EmailCategory.REJECTION

def test_cls_int():
    assert(classify_email(
        "Interview Invitation",
        "We would like to schedule and interview with you."
    )) == EmailCategory.INTERVIEW_INVITATION

def test_cls_offer():
    assert(classify_email(
        "Formal Offer",
        "We are pleased to..."
    )) == EmailCategory.OFFER

def test_cls_ass():
    assert(classify_email(
        "Inviting you to...",
        "Please take this coding assessment"
    )) == EmailCategory.ASSESSMENT_INVITATION

def test_cls_app():
    assert(classify_email(
        "Confirmation",
        "Successfully submitted your application"
    )) == EmailCategory.APPLICATION_CONFIRMATION

def test_cls_rec():
    assert(classify_email(
        "Recruiter",
        "Good afternoon, to whom it may concern"
    )) == EmailCategory.RECRUITER_COMMUNICATION

def test_cls_un():
    assert(classify_email(
        "Newsletter",
        "This week's updates"
    )) == EmailCategory.UNKNOWN



@pytest.mark.parametrize(
    ("subject", "body", "expected"),
    [
        (
            "Application Update",
            "Thank you for applying. Your application has been received.",
            EmailCategory.APPLICATION_CONFIRMATION
        ),
        (
            "Interview Invitation",
            "We would like to invite you to interview.",
            EmailCategory.INTERVIEW_INVITATION
        ),
        (
            "Technical Assessment",
            "Please complete the coding assessment.",
            EmailCategory.ASSESSMENT_INVITATION
        ),
        (
            "Application Update",
            "Unfortunately, we will not be moving forward.",
            EmailCategory.REJECTION
        ),
        (
            "Employment Offer",
            "We are pleased to offer you employment.",
            EmailCategory.OFFER
        ),
        (
            "Potential Opportunity",
            "A recruiter is interested in discussing a role.",
            EmailCategory.RECRUITER_COMMUNICATION
        ),
        (
            "Company Newsletter",
            "Here are this month's company updates.",
            EmailCategory.UNKNOWN
        ),
    ]
)
def test_classify_email(subject, body, expected):
    assert classify_email(subject, body) == expected

def test_interview_invitation_takes_priority_over_confirmation():
    subject = "Application Update"
    body = (
        "Thank you for applying. "
        "We would like to invite you to interview."
    )

    assert classify_email(
        subject, body
    ) == EmailCategory.INTERVIEW_INVITATION