"""Layer 1: Typed schemas for structural blueprints and indicator labels."""

from __future__ import annotations

import string
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, Field, model_validator


class Channel(StrEnum):
    SMS = "sms"
    EMAIL = "email"
    SOCIAL_DM = "social_dm"


class SlotType(StrEnum):
    BRAND_NAME = "brand_name"
    TRACKING_ID = "tracking_id"
    CURRENCY_AMOUNT = "currency_amount"
    DATE_DEADLINE = "date_deadline"
    PERSON_NAME = "person_name"
    DEFANGED_URL = "defanged_url"
    SENDER_ADDRESS = "sender_address"
    OTP_CODE = "otp_code"


class IndicatorTag(StrEnum):
    IMPERSONATION = "impersonation"
    URGENCY = "urgency"
    LINK_PRESSURE = "link_pressure"
    FINANCIAL_OR_PERSONAL_INFO = "financial_or_personal_info"
    TOO_GOOD_TO_BE_TRUE = "too_good_to_be_true"
    CREDENTIAL_VERIFICATION = "credential_verification"
    SUSPICIOUS_LINK = "suspicious_link"
    GENERIC_GREETING = "generic_greeting"
    POOR_FORMATTING = "poor_formatting"
    AUTH_HEADER_FAILURE = "auth_header_failure"


def _extract_placeholders(template: str) -> set[str]:
    """Return all `{slot_name}` placeholders referenced in a format string."""
    return {
        field_name
        for _, field_name, _, _ in string.Formatter().parse(template)
        if field_name is not None
    }


class SlotSpec(BaseModel):
    slot_type: SlotType
    required: bool = True
    description: str = ""


class VariantSpec(BaseModel):
    sender_slot: str
    subject_template: str | None = None  # Used only for email
    body_template: str
    indicators: list[IndicatorTag] = Field(default_factory=list)


class Blueprint(BaseModel):
    blueprint_id: str
    version: str = "1.0"
    channel: Channel
    topic: str
    slots: dict[str, SlotSpec]
    malicious: VariantSpec
    safe_twin: VariantSpec

    @model_validator(mode="after")
    def validate_blueprint(self) -> Self:
        declared_slots = set(self.slots.keys())

        for variant_name, variant in (
            ("malicious", self.malicious),
            ("safe_twin", self.safe_twin),
        ):
            if variant.sender_slot not in declared_slots:
                raise ValueError(
                    f"{variant_name}.sender_slot '{variant.sender_slot}' is not declared in slots."
                )

            missing_body = _extract_placeholders(variant.body_template) - declared_slots
            if missing_body:
                raise ValueError(
                    f"{variant_name}.body_template references undeclared slots: "
                    f"{sorted(missing_body)}"
                )

            if self.channel == Channel.EMAIL:
                if variant.subject_template is None:
                    raise ValueError(
                        f"{variant_name}.subject_template is required when channel is 'email'."
                    )
                missing_subject = (
                    _extract_placeholders(variant.subject_template) - declared_slots
                )
                if missing_subject:
                    raise ValueError(
                        f"{variant_name}.subject_template references undeclared slots: "
                        f"{sorted(missing_subject)}"
                    )
            elif variant.subject_template is not None:
                raise ValueError(
                    f"{variant_name}.subject_template must be omitted when channel is "
                    f"'{self.channel.value}'."
                )

        if not self.malicious.indicators:
            raise ValueError("malicious.indicators must contain at least one IndicatorTag.")

        if self.safe_twin.indicators:
            raise ValueError("safe_twin.indicators must be empty.")

        return self
