from datetime import date, datetime

from app.services.email_extraction import (
    extract_email_info,
    extract_datetime,
)


def test_extract_contact_name_and_email():
    result = extract_email_info(
        sender="Jane Smith <jane@example.com>",
        subject="Application received",
        body=None,
    )

    assert result.contact_name.value == "Jane Smith"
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