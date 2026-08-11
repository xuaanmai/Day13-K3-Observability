from app.pii import scrub_text
from app.logging_config import scrub_event


def test_scrub_email() -> None:
    out = scrub_text("Email me at student@vinuni.edu.vn")
    assert "student@" not in out
    assert "REDACTED_EMAIL" in out


def test_scrub_common_vietnamese_phone_formats() -> None:
    phone_numbers = (
        "0901234567",
        "090 123 4567",
        "090.123.4567",
        "090-123-4567",
        "+84 90 123 4567",
    )

    for phone_number in phone_numbers:
        out = scrub_text(f"Contact: {phone_number}")
        assert phone_number not in out
        assert "REDACTED_PHONE_VN" in out


def test_scrub_passport_and_nested_log_values() -> None:
    event = scrub_event(
        None,
        "info",
        {
            "event": "support request from learner@example.com",
            "payload": {
                "passport": "A12345678",
                "contacts": ["090 123 4567"],
            },
        },
    )

    assert "learner@example.com" not in event["event"]
    assert event["payload"]["passport"] == "[REDACTED_PASSPORT_VN]"
    assert event["payload"]["contacts"] == ["[REDACTED_PHONE_VN]"]
