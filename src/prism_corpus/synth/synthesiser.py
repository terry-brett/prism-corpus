"""Deterministic seeded slot synthesiser and 1:1 benign-twin generator."""

from __future__ import annotations

import random
from urllib.parse import urlsplit

from prism_corpus.locales.schema import BrandProfile, CustomUrlPool, LocaleProfile
from prism_corpus.safety import validate_email, validate_url
from prism_corpus.schemas.blueprint import Blueprint, Channel
from prism_corpus.schemas.message import AuthStatus, EmailAuthHeader, Polarity


def _pick_brand(
    blueprint: Blueprint,
    locale: LocaleProfile,
    rng: random.Random,
) -> BrandProfile:
    """Select a topic-appropriate brand from the locale profile using the seeded RNG."""
    matching = [brand for brand in locale.brands if blueprint.topic in brand.topics]
    return rng.choice(matching if matching else locale.brands)


def _build_sender(
    channel: Channel,
    polarity: Polarity,
    brand: BrandProfile,
    locale: LocaleProfile,
    rng: random.Random,
) -> str:
    """Synthesise a channel-appropriate sender address for malicious or safe_twin variants."""
    if channel == Channel.SMS:
        if polarity == Polarity.SAFE_TWIN:
            return brand.sms_sender_id
        digits = "".join(rng.choices("0123456789", k=locale.phone_subscriber_digits))
        return f"{locale.country_calling_prefix}{digits}"

    if channel == Channel.EMAIL:
        if polarity == Polarity.SAFE_TWIN:
            return validate_email(f"no-reply@{brand.safe_domain}")
        spoof_domain = rng.choice(brand.spoof_domains)
        return validate_email(f"alerts@{spoof_domain}")

    # Channel.SOCIAL_DM
    if polarity == Polarity.SAFE_TWIN:
        return f"@{brand.slug}_official"
    suffix = rng.choice(("alerts", "verify", "rewards", "support"))
    return f"@{brand.slug}_{suffix}"


def _build_url(
    channel: Channel,
    polarity: Polarity,
    brand: BrandProfile,
    locale: LocaleProfile,
    rng: random.Random,
    *,
    custom_urls: CustomUrlPool | None = None,
    allow_custom_domains: bool = False,
) -> str:
    """Synthesise an RFC 2606 defanged URL, or draw from a researcher's --custom-urls pool."""
    if custom_urls is not None:
        bucket_map = (
            custom_urls.malicious
            if polarity == Polarity.MALICIOUS
            else custom_urls.safe_twin
        )
        # Prefer channel-specific custom URLs (e.g. 'sms'), falling back to 'default'
        candidates = bucket_map.get(channel.value) or bucket_map.get("default")
        if candidates:
            chosen = rng.choice(candidates).strip()
            if allow_custom_domains:
                parsed = (
                    urlsplit(chosen)
                    if "://" in chosen or chosen.startswith("//")
                    else urlsplit(f"https://{chosen}")
                )
                allowed = frozenset({parsed.hostname}) if parsed.hostname else frozenset()
                return validate_url(chosen, allowed_custom_domains=allowed)
            return validate_url(chosen)

    if polarity == Polarity.SAFE_TWIN:
        path = rng.choice(locale.safe_url_paths)
        return validate_url(f"https://{brand.safe_domain}{path}")

    spoof_domain = rng.choice(brand.spoof_domains)
    path = rng.choice(locale.malicious_url_paths)
    return validate_url(f"https://{spoof_domain}{path}")


def _build_email_headers(
    polarity: Polarity,
    rng: random.Random,
) -> EmailAuthHeader:
    """Synthesise SPF, DKIM, and DMARC verification outcomes for email messages."""
    if polarity == Polarity.SAFE_TWIN:
        return EmailAuthHeader(
            spf=AuthStatus.PASS,
            dkim=AuthStatus.PASS,
            dmarc=AuthStatus.PASS,
        )
    return EmailAuthHeader(
        spf=rng.choice((AuthStatus.FAIL, AuthStatus.SOFT_FAIL)),
        dkim=rng.choice((AuthStatus.FAIL, AuthStatus.NONE)),
        dmarc=AuthStatus.FAIL,
    )
