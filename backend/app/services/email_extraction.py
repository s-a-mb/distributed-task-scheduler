import re
from datetime import date, datetime
from dateutil.parser import parse

from email.utils import parseaddr

from app.schemas.email_extraction import ExtractedValue, EmailExtraction

def find_first_match(
    text: str,
    patterns: list[str],
    flags: int = re.IGNORECASE
) -> re.Match[str] | None:
    for pattern in patterns:
        match = re.search(pattern, text, flags)

        if match:
            return match

    return None

def extract_company(text: str) -> str | None:
    patterns = [
        r"thank you for applying to ([A-Z][A-Za-z0-9&.,' -]+)",
        r"your application (?:at|with|to) ([A-Z][A-Za-z0-9&.,' -]+)"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1).strip().rstrip(".,!")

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

    if has_time:
        return parsed, source

    return parsed.date(), source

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

        remainder = text[match.end():].strip(" :,-")

        result = extract_datetime(remainder)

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

    match = find_first_match(text, patterns)

    if not match:
        return None

    location = match.group(1).strip().splitlines()[0].rstrip(".,!")

    if not location:
        return None

    return location, match.group(0).strip()

def extract_action(text: str) -> bool:
    patterns = [
        r"\bplease\s+(?:complete|submit|provide|upload|review|sign|schedule|confirm|respond|reply|contact)\b",
        r"\byou must\s+(?:complete|submit|provide|upload|review|sign|schedule|confirm|respond|reply|contact)\b",
        r"\byou will need to\s+(?:complete|submit|provide|upload|review|sign|schedule|confirm|respond|reply|contact)\b",
        r"\baction required\b",
        r"\bconfirmation required\b",
    ]

    return find_first_match(text, patterns) is not None

def extract_email_info(
        sender: str | None,
        subject: str | None,
        body: str | None
) -> EmailExtraction:
    # refactor so extract functions can be called with a loop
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

    company_name = extract_company(combined)

    if company_name:
        extracted["company_name"] = ExtractedValue(
            value=company_name,
            source_text=combined
        )

    position = extract_position(subject or "")

    if position:
        job_title, source_text = position
        extracted["job_title"] = ExtractedValue(
            value=job_title,
            source_text=source_text
        )

    interview_time = extract_datetime(combined)

    if interview_time:
        interview_datetime, source_text = interview_time

        extracted["interview_datetime"] = ExtractedValue(
            value=interview_datetime,
            source_text=source_text
        )

    deadline_pkg = extract_deadline(combined)

    if deadline_pkg:
        deadline, source_text = deadline_pkg

        extracted["deadline"] = ExtractedValue(
            value=deadline,
            source_text=source_text
        )

    format_pkg = extract_format(combined)

    if format_pkg:
        format, source_text = format_pkg

        extracted["interview_format"] = ExtractedValue(
            value=format,
            source_text=source_text
        )

    location_pkg = extract_location(combined)

    if location_pkg:
        location, source_text = location_pkg

        extracted["interview_location"] = ExtractedValue(
            value=location,
            source_text=source_text
        )

    extracted["action_required"] = extract_action(combined)
    

    return EmailExtraction(**extracted)