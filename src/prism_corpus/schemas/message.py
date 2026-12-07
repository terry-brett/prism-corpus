"""Typed schemas for synthesised corpus messages, twin pairs, and email headers."""

from __future__ import annotations

from enum import StrEnum
from typing import Self

from pydantic import BaseModel, Field, model_validator

from prism_corpus.schemas.blueprint import Channel, IndicatorTag


class Polarity(StrEnum):
    """Ground-truth class for a synthesised message within a matched 1:1 twin pair."""

    MALICIOUS = "malicious"
    SAFE_TWIN = "safe_twin"


class SafetyMode(StrEnum):
    """Provenance flag recording which domain safety policy governed generation."""

    RFC2606 = "rfc2606"  # Default: strict IANA-reserved non-routable domains only
    CUSTOM_DOMAINS = "custom_domains"  # Explicit study override (--custom-urls)


class AuthStatus(StrEnum):
    """Simulated email authentication verification outcome (SPF, DKIM, DMARC)."""

    PASS = "pass"
    FAIL = "fail"
    SOFT_FAIL = "soft_fail"
    NONE = "none"


class EmailAuthHeader(BaseModel):
    """Simulated SPF, DKIM, and DMARC outcomes attached to email messages."""

    spf: AuthStatus
    dkim: AuthStatus
    dmarc: AuthStatus


class SynthesisedMessage(BaseModel):
    """A single deterministic, defanged message output from Layer 2 synthesis."""

    message_id: str  # Unique identifier for this individual message record
    pair_id: str  # Shared identifier linking the malicious message and its safe_twin
    blueprint_id: str  # ID of the Layer 1 Blueprint used to generate this message
    channel: Channel  # Delivery vector (sms, email, or social_dm)
    locale: str  # Locale profile code used for slot values (e.g. 'en_GB', 'nb_NO')
    polarity: Polarity  # Whether this record is 'malicious' or 'safe_twin'
    sender: str  # Synthesised sender phone/ID, email address, or social handle
    subject: str | None = None  # Email subject line (must be None for SMS and social DM)
    body: str  # Fully rendered message body with all {slot} placeholders filled
    indicators: list[IndicatorTag] = Field(default_factory=list)  # Ground-truth reasoning tags
    slot_values: dict[str, str] = Field(default_factory=dict)  # Raw slot map for auditability
    auth_headers: EmailAuthHeader | None = None  # Email auth headers (None for non-email)
    safety_mode: SafetyMode = SafetyMode.RFC2606  # Domain safety provenance tag
    seed: int  # Deterministic RNG seed used to synthesise this pair

    @model_validator(mode="after")
    def validate_message(self) -> Self:
        if self.channel == Channel.EMAIL:
            if self.subject is None or self.auth_headers is None:
                raise ValueError("Email messages require both subject and auth_headers.")
        elif self.subject is not None or self.auth_headers is not None:
            raise ValueError("Non-email messages must omit subject and auth_headers.")

        if self.polarity == Polarity.MALICIOUS and not self.indicators:
            raise ValueError("Malicious messages must contain at least one IndicatorTag.")

        if self.polarity == Polarity.SAFE_TWIN and self.indicators:
            raise ValueError("safe_twin messages must have empty indicators.")

        return self
