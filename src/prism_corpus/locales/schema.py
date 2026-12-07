"""Pydantic schemas for locale metadata profiles and custom study URL pools."""

from __future__ import annotations

from typing import Self

from pydantic import BaseModel, Field, model_validator

from prism_corpus.safety import validate_domain
from prism_corpus.schemas.blueprint import Channel

_VALID_URL_BUCKETS = frozenset({"default", *(ch.value for ch in Channel)})


class BrandProfile(BaseModel):
    name: str  # e.g. Royal Mail
    slug: str  # e.g. royalmail
    topics: list[str]  # e.g. parcel_delivery
    sms_sender_id: str
    safe_domain: str
    spoof_domains: list[str]


class LocaleProfile(BaseModel):
    locale_code: str  # e.g. en_GB
    country_calling_prefix: str
    phone_subscriber_digits: int = 3  # how many random digits to append to the prefix
    currency_symbol: str
    small_amounts: list[str]
    large_amounts: list[str]
    tracking_prefixes: list[str]
    deadlines: list[str]
    person_names: list[str]
    malicious_url_paths: list[str]  # e.g. ["/pay-fee", "/verify-account", "/claim"]
    safe_url_paths: list[str]  # e.g. ["/track", "/status", "/portal"]
    brands: list[BrandProfile]

    @model_validator(mode="after")
    def validate_locale(self) -> Self:
        # ensure none of the random-choice pools are empty (prevents IndexError during synthesis)
        required_pools = (
            ("small_amounts", self.small_amounts),
            ("large_amounts", self.large_amounts),
            ("tracking_prefixes", self.tracking_prefixes),
            ("deadlines", self.deadlines),
            ("person_names", self.person_names),
            ("malicious_url_paths", self.malicious_url_paths),
            ("safe_url_paths", self.safe_url_paths),
            ("brands", self.brands),
        )
        for field_name, pool in required_pools:
            if not pool:
                raise ValueError(f"LocaleProfile.{field_name} must not be empty.")

        # enforce strict RFC 2606 domain safety across every brand in the locale
        for brand in self.brands:
            if not brand.spoof_domains:
                raise ValueError(f"Brand '{brand.name}' must list at least one spoof_domain.")
            validate_domain(brand.safe_domain)
            for spoof in brand.spoof_domains:
                validate_domain(spoof)

        return self


class CustomUrlPool(BaseModel):
    malicious: dict[str, list[str]] = Field(default_factory=dict)
    safe_twin: dict[str, list[str]] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_buckets(self) -> Self:
        # catch channel key typos (e.g. 'social_media' instead of 'social_dm') in --custom-urls
        for polarity_name, mapping in (
            ("malicious", self.malicious),
            ("safe_twin", self.safe_twin),
        ):
            unknown_keys = set(mapping.keys()) - _VALID_URL_BUCKETS
            if unknown_keys:
                raise ValueError(
                    f"CustomUrlPool.{polarity_name} has unknown channel keys "
                    f"{sorted(unknown_keys)}; allowed keys are {sorted(_VALID_URL_BUCKETS)}."
                )
        return self

