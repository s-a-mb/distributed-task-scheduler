import re
import html

from bs4 import BeautifulSoup

def normalize_text(value: str | None) -> str:
    if not value:
        return ""

    value = html.unescape(value)
    value = re.sub(r"\s+", " ", value)

    return value.strip()

def extract_text(val: str | None) -> str:
    if not val:
        return ""

    soup = BeautifulSoup(val, "html.parser")

    for element in soup(["script", "style", "head"]):
        element.decompose()

    text = soup.get_text(separator=" ", strip=True)

    return normalize_text(text)

def prep_content(
        subject: str | None,
        body: str | None,
        is_html: bool = False #to be changed later when it can be parsed from received data
) -> tuple[str, str]:
    norm_subject = normalize_text(subject)

    if is_html:
        prep_body = extract_text(body)
    else:
        prep_body = normalize_text(body)

    return norm_subject, prep_body