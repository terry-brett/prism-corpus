import pytest

from prism_corpus.safety import (
    SafetyViolationError,
    is_rfc2606_domain,
    validate_domain,
    validate_email,
    validate_url,
)


def test_rfc2606_domains_accepted() -> None:
    assert is_rfc2606_domain("hmrc.test") is True
    assert is_rfc2606_domain("gov.uk.example") is True
    assert is_rfc2606_domain("login.invalid") is True
    assert is_rfc2606_domain("example.com") is True
    assert is_rfc2606_domain("mail.example.org") is True

    # validate sanitising of the domain
    assert validate_domain(" ROYALMAIL.CO.TEST. ") == "royalmail.co.test"


def test_non_rfc2606_and_malformed_domains_rejected() -> None:
    malformed_domains = ["phish-portal.internal", "localhost",
                         "127.0.0.1", "test", ".test", "a..test", ""]
    for malformed_domain in malformed_domains:
        with pytest.raises(SafetyViolationError):
            validate_domain(malformed_domain)


def test_allowed_custom_domains_override() -> None:
    assert validate_domain(
        "very-dodgy-domain.co.uk",
        allowed_custom_domains={"Very-Dodgy-Domain.CO.UK."}
    ) == "very-dodgy-domain.co.uk"


def test_validate_url_accepts_safe_and_rejects_dangerous() -> None:
    assert validate_url("https://royalmail-fee.test/pay?id=1") == "https://royalmail-fee.test/pay?id=1"
    assert validate_url("royalmail-fee.test/pay") == "royalmail-fee.test/pay"

    malicious_urls = ["javascript:alert(1)", "file:///etc/passwd", "ftp://example.com/a",
                      "https://user:pass@example.com/x", "//example.com/x", "https://phish-portal.internal/login"]
    for malicious_url in malicious_urls:
        with pytest.raises(SafetyViolationError):
            validate_url(malicious_url)


def test_validate_email() -> None:
    assert validate_email("hello@gov.uk.example") == "hello@gov.uk.example"
    invalid_emails = ["@example.com", "missing-at.example.com",
                      "two@@example.com", "alert@phish-portal.internal"]
    for invalid_email in invalid_emails:
        with pytest.raises(SafetyViolationError):
            validate_email(invalid_email)
