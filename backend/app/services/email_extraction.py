import re
from datetime import date, datetime
from dateutil.parser import parse

from email.utils import parseaddr

from app.schemas.email_extraction import ExtractedValue, EmailExtraction

def extract_company(text: str) -> tuple [str, str] | None:
    patterns = [
        r"thank you for applying to ([A-Z][A-Za-z0-9&.,' -]+)",
        r"your application (?:at|with|to) ([A-Z][A-Za-z0-9&.,' -]+)"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            company = match.group(1).strip().rstrip(".,!")
            if company:
                return company, match.group(0).strip()
            
    return None

def extract_position(text: str) -> tuple[str, str] | None:
    patterns = [
        r"application for (?:the )?(.+?)(?:\s+position)?$",
        r"application for the position of (.+?)$",
        r"regarding your application for (.+?)$",
        r"position:\s*(.+?)$"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)

        if match:
            title = match.group(1).strip().rstrip(".,!")
            if title:
                return title, match.group(0).strip() # returns title as position title, and match for source_text

    return None

def extract_datetime(text: str) -> tuple[date | datetime, str] | None:
    pattern = (
        r"\b(?:interview|meeting|call)\b"
    )

    match = re.search(pattern, text, re.IGNORECASE)

    if not match:
        return None

    result = parse_date_value(text[match.start():match.start() + 100])

    if result:
        value, source = result
        return value, source

def parse_date_value(text: str) -> tuple[date | datetime, str] | None:
    pattern = (
        r"\b(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+"
        r"\d{1,2},\s+\d{4}"
        r"(?:\s+(?:at\s+)?\d{1,2}(?::\d{2})?\s*(?:AM|PM))?"
    )

    match = re.search(pattern, text, re.IGNORECASE)

    if not match:
        return None

    source = match.group(0)

    try:
        parsed = parse(source)
    except (ValueError, OverflowError):
        return None

    has_time = bool(
        re.search(r"\d{1,2}(?::\d{2})?\s*(?:AM|PM)", source, re.IGNORECASE)
    )

    return (parsed if has_time else parsed.date()), source 


def extract_deadline(text: str) -> tuple[date | datetime, str] | None:
    patterns = [
        r"(?:application|submission|assessment)\s+deadline(?:\s+is)?",
        r"submit(?:\s+your\s+application)?\s+by",
        r"complete(?:\s+the\s+assessment)?\s+by",
        r"due\s+by"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if not match:
            continue

        remainder = re.split(r"[.!?\n]", text[match.start():], maxsplit=1)[0]

        result = parse_date_value(remainder)

        if result:
            value, source = result
            return value, f"{match.group(0)} {source}"

    return None

def extract_format(text: str) -> tuple[str, str] | None:
    patterns = {
        "video": r"\b(?:video interview|virtual interview|via video|video call|Zoom|Microsoft Teams|Google Meet)\b",
        "phone": r"\b(?:phone interview|telephone interview|phone call|via telephone)\b",
        "in_person": r"\b(?:in-person interview|onsite interview|on-site interview|face-to-face interview)\b"
    }

    for format, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return format, match.group(0)

    return None
    
def extract_location(text: str) -> tuple[str, str] | None:
    patterns = [
        r"(?:interview location|location):\s*(.+)",
        r"(?:interview will take place|interview will be held)\s+(?:at|in)\s+(.+)",
        r"(?:please join us at)\s+(.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            location = match.group(1).strip().splitlines()[0].rstrip(".,!")

            if location:
                return location, match.group(0).strip()

    return None

def extract_action(text: str) -> bool:
    patterns = [
        r"\bplease\s+(?:complete|submit|provide|upload|review|sign|schedule|confirm|respond|reply|contact)\b",
        r"\byou must\s+(?:complete|submit|provide|upload|review|sign|schedule|confirm|respond|reply|contact)\b",
        r"\byou will need to\s+(?:complete|submit|provide|upload|review|sign|schedule|confirm|respond|reply|contact)\b",
        r"\baction required\b",
        r"\bconfirmation required\b",
    ]

    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in patterns
    )

def extract_email_info(
        sender: str | None,
        subject: str | None,
        body: str | None
) -> EmailExtraction:
    extracted = {}

    if sender:
        name, address = parseaddr(sender)

        if name:
            extracted["contact_name"] = ExtractedValue(
                value=name,
                source_text=sender
            )

        if address and "@" in address:
            extracted["contact_email"] = ExtractedValue(
                value=address,
                source_text=sender
            )

    combined = f"{subject or ''}\n{body or ''}"

    extractors = {
        "company_name": lambda: extract_company(combined),
        "job_title": lambda: extract_position(combined),
        "interview_datetime": lambda: extract_datetime(combined),
        "deadline": lambda: extract_deadline(combined),
        "interview_format": lambda: extract_format(combined),
        "interview_location": lambda: extract_location(combined)
    }

    for field, extractor in extractors.items():
        result = extractor()

        if result is not None:
            value, source_text = result

            extracted[field] = ExtractedValue(
                value=value,
                source_text=source_text
            )

    extracted["action_required"] = extract_action(combined)

    return EmailExtraction(**extracted)