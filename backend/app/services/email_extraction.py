import re

from email.utils import parseaddr

from app.schemas.email_extraction import ExtractedValue, EmailExtraction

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

    company_name = extract_company(combined)

    if company_name:
        extracted["company_name"] = ExtractedValue(
            value=company_name,
            source_text=combined
        )

    return EmailExtraction(**extracted)