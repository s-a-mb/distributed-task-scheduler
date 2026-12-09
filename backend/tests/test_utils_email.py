from app.utils.email import normalize_text


def test_normalize_text():
    assert normalize_text("  Hello   World  ") == "Hello World"

    assert normalize_text(
        "Thank you &amp; welcome"
    ) == "Thank you & welcome"

    assert normalize_text(None) == ""

    assert normalize_text("") == ""