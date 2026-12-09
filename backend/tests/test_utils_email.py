from app.utils.email import normalize_text, extract_text


def test_normalize_text():
    assert normalize_text("  Hello   World  ") == "Hello World"

    assert normalize_text(
        "Thank you &amp; welcome"
    ) == "Thank you & welcome"

    assert normalize_text(None) == ""

    assert normalize_text("") == ""

def text_extract_text():
    html = """
    <html>
        <head><title>Test</title></head>
        <body>
            <h1>Interview Invitation</h1>
            <p>We would like to schedule an interview</p>
            <script>alert("test")</script>
        </body>
    </html>
    """
    result = extract_text(html)

    assert result == (
        "Interview Invitation We would like to schedule an interview"
    )

    assert extract_text(None) == ""
    
    assert extract_text("") == ""