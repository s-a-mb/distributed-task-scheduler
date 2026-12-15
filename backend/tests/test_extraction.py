from datetime import date, datetime

from app.services.email_extraction import (
    extract_email_info,
    extract_datetime,
    extract_deadline,
    extract_format,
    extract_location,
    extract_action,
    extract_company,
    extract_position
)


def test_extract_contact_name_and_email():
    result = extract_email_info(
        sender="Jane Smith <jane@example.com>",
        subject="Application received",
        body=None,
    )

    assert result.contact_name is not None
    assert result.contact_name.value == "Jane Smith"

    assert result.contact_email is not None
    assert result.contact_email.value == "jane@example.com"


def test_extract_interview_date():
    result = extract_datetime(
        "Your interview is scheduled for December 18, 2026."
    )

    assert result is not None
    value, source_text = result

    assert value == date(2026, 12, 18)
    assert type(value) is date
    assert source_text == "December 18, 2026"


def test_extract_datetime():
    result = extract_datetime(
        "Your interview is scheduled for December 18, 2026 at 2:30 PM."
    )

    assert result is not None
    value, source_text = result

    assert value == datetime(2026, 12, 18, 14, 30)
    assert type(value) is datetime
    assert source_text == "December 18, 2026 at 2:30 PM"


def test_extract_interview_date_not_found():
    result = extract_datetime(
        "We would like to schedule an interview sometime next week."
    )

    assert result is None

def test_extract_application_deadline():
    result = extract_deadline(
        "Please submit your application by December 18, 2026."
    )

    assert result is not None
    value, source_text = result

    assert value == date(2026, 12, 18)
    assert source_text == "submit your application by December 18, 2026"


def test_extract_deadline_not_found():
    result = extract_deadline(
        "We look forward to speaking with you next week."
    )

    assert result is None

def test_extract_email_information_combines_fields():
    result = extract_email_info(
        sender="Jane Smith <jane@example.com>",
        subject="Interview for Software Developer",
        body="Your interview is scheduled for December 18, 2026. "
             "Please complete the assessment by December 15, 2026.",
    )

    assert result.contact_name is not None
    assert result.contact_name.value == "Jane Smith"

    assert result.contact_email is not None
    assert result.contact_email.value == "jane@example.com"

    assert result.interview_datetime is not None
    assert result.interview_datetime.value == date(2026, 12, 18)

    assert result.deadline is not None
    assert result.deadline.value == date(2026, 12, 15)

def test_extract_interview_format():
    result = extract_format(
        "Your interview will be conducted over Zoom."
    )

    assert result == ("video", "Zoom")


def test_extract_phone_interview_format():
    result = extract_format(
        "We'd like to arrange a phone interview."
    )

    assert result == ("phone", "phone interview")


def test_extract_interview_format_not_found():
    result = extract_format(
        "We would like to discuss your application."
    )

    assert result is None

def test_extract_interview_location():
    result = extract_location(
        "Interview location: Calgary Office"
    )

    assert result == (
        "Calgary Office",
        "Interview location: Calgary Office",
    )


def test_extract_interview_location_not_found():
    result = extract_location(
        "Your interview will be conducted over Zoom."
    )

    assert result is None

def test_action_required():
    assert extract_action(
        "Please complete the coding assessment."
    ) is True

    assert extract_action(
        "You must provide two references."
    ) is True

    assert extract_action(
        "Action required: Upload your resume."
    ) is True


def test_action_not_required():
    assert extract_action(
        "Thank you for applying. We received your application."
    ) is False

    assert extract_action(
        "We regret to inform you that we won't be moving forward."
    ) is False

def test_company_name():
    result = extract_company("Thank you for applying to Acme.")

    assert result is not None

    company_name, source_text = result

    assert company_name == "Acme"
    assert source_text == "applying to Acme"

def test_extract_position():
    assert extract_position(
        "Thank you for your application for the Python Software Engineer position."
    ),[0] == "Python Software Engineer"

    assert extract_position(
        "We received your application for the position of Software Developer."
    ),[0] == "Software Developer"

    assert extract_position(
        "Your application to Vertex Systems has been received."
    ) is None

def test_extract_company_from_interest_sentence():
    result = extract_company(
        "We appreciate your interest in Vertex Systems "
        "and your application for the Python Software Engineer position."
    )

    assert result is not None
    assert result[0] == "Vertex Systems"
    assert result[1] == "interest in Vertex Systems"

def test_extract_company_preserves_and_in_company_name():
    result = extract_company(
        "Your application with Smith and Jones has been received."
    )

    assert result is not None
    assert result[0] == "Smith and Jones"

def test_extract_datetime_skips_interview_mention_without_date():
    result = extract_datetime(
        "We'd like to invite you to an interview. "
        "Your interview is scheduled for December 23, 2026 at 1:30 PM."
    )

    assert result is not None
    assert result[0] == datetime(2026, 12, 23, 13, 30)

def test_extract_format_conducted_in_person():
    result = extract_format(
        "The interview will be conducted in person."
    )

    assert result is not None
    assert result[0] == "in_person"
    assert result[1] == "conducted in person"

def test_extract_location_from_scheduled_interview():
    result = extract_location(
        "Your interview is scheduled for December 23, 2026 "
        "at 1:30 PM at our Calgary office."
    )

    assert result is not None
    assert result[0] == "Calgary office"

def test_extract_location_after_time():
    result = extract_location(
        "Your interview is scheduled for December 23, 2026 "
        "at 1:30 PM at our Calgary office."
    )

    assert result is not None
    assert result[0] == "Calgary office"


def test_extract_location_from_address():
    result = extract_location(
        "Your interview will be held at 123 Main Street, Calgary, AB T2P 1J9."
    )

    assert result is not None
    assert result[0] == "123 Main Street, Calgary, AB T2P 1J9"


def test_extract_location_from_venue():
    result = extract_location(
        "The interview will take place at our downtown office."
    )

    assert result is not None
    assert result[0] == "downtown office"

def test_extract_deadline_from_submit_assessment():
    result = extract_deadline(
        "Please submit the completed coding assessment by December 20, 2026."
    )

    assert result is not None
    assert result[0] == date(2026, 12, 20)
    assert result[1] == "submit the completed coding assessment by December 20, 2026"