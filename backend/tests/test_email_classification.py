from app.services.email_classification import (
    EmailCategory,
    classify_email
)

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