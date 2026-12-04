"""RFC 2606 non-routable domain, URL, and email safety validators"""

from __future__ import annotations

from collections.abc import Set as AbstractSet
from urllib.parse import urlsplit

_RFC2606_TLDS = (".test", ".example", ".invalid")
_RFC2606_SLDS = ("example.com", "example.org", "example.net")
_RFC2606_SUBDOMAIN_SUFFIXES = (".example.com", ".example.org", ".example.net")


class SafetyViolationError(ValueError):
    """Raised when a domain, URL or email violates the active PRISM safety policy"""


def _normalise_hostname(domain: str) -> str | None:
    host = domain.strip().removesuffix(".").lower()
    if not host:
        return None
    if any(ch.isspace() or ch in "/\\@:" for ch in host):
        return None
    parts = host.split(".")
    if len(parts) < 2:
        return None
    if any(not part for part in parts):
        return None
    if all(part.isdigit() for part in parts):
        return None
    return host


def is_rfc2606_domain(domain: str) -> bool:
    host = _normalise_hostname(domain)
    if host is None:
        return False
    return (
            host.endswith(_RFC2606_TLDS)
            or host in _RFC2606_SLDS
            or host.endswith(_RFC2606_SUBDOMAIN_SUFFIXES)
    )


def validate_domain(
        domain: str,
        *,
        allowed_custom_domains: AbstractSet[str] = frozenset()
) -> str:
    host = _normalise_hostname(domain)
    if host is None:
        raise SafetyViolationError("Host not allowed")
    if is_rfc2606_domain(host):
        return host

    # Clean every custom study domain supplied by the researcher (for --custom-urls)
    normalised_custom: set[str] = set()
    for raw_domain in allowed_custom_domains:
        cleaned = _normalise_hostname(raw_domain)
        if cleaned is not None:
            normalised_custom.add(cleaned)

    # Allow the domain if it matches one of the researcher's approved custom domains
    if host in normalised_custom:
        return host

    raise SafetyViolationError(
        f"Domain '{host}' is neither an RFC 2606 reserved domain nor an allowed custom domain."
    )


def validate_email(
        email: str,
        *,
        allowed_custom_domains: AbstractSet[str] = frozenset()
) -> str:
    cleaned = email.strip()
    if not cleaned or any(ch.isspace() for ch in cleaned) or cleaned.count("@") != 1:
        raise SafetyViolationError("Invalid email address")
    local_part, domain_part = cleaned.split("@")
    if not local_part:
        raise SafetyViolationError("Missing local part (username)")
    validate_domain(domain_part, allowed_custom_domains=allowed_custom_domains)
    return cleaned

def validate_url(
        url: str,
        *,
        allowed_custom_domains: AbstractSet[str] = frozenset()
) -> str:
    cleaned = url.strip()
    if not cleaned or any(ch.isspace() for ch in cleaned):
        raise SafetyViolationError("URL cannot be empty or contain whitespace.")

    parsed = urlsplit(cleaned)
    if "://" in cleaned:
        if parsed.scheme.lower() not in ("http", "https"):
            raise SafetyViolationError(
                f"Disallowed URL scheme '{parsed.scheme}'; only 'http' and 'https' are permitted."
            )
    else:
        if parsed.scheme != "" or cleaned.startswith("//"):
            raise SafetyViolationError(
                f"Disallowed or protocol-relative URL format: '{cleaned}'."
            )
        # Re-parse schemeless SMS/DM links (e.g. 'royalmail-fee.test/pay') to extract hostname
        parsed = urlsplit(f"https://{cleaned}")

    if parsed.username or parsed.password or parsed.hostname is None:
        raise SafetyViolationError(
            "URL must include a valid hostname and must not embed user credentials."
        )

    validate_domain(parsed.hostname, allowed_custom_domains=allowed_custom_domains)
    return cleaned


__all__ = [
    "SafetyViolationError",
    "is_rfc2606_domain",
    "validate_domain",
    "validate_email",
    "validate_url",
]
