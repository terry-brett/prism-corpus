from enum import StrEnum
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

class SlotSpec(BaseModel):
    slot_type: SlotType
    required: bool = True
    description: str = ""

class VariantSpec(BaseModel):
    sender_slot: str
    subject_template: str | None = None # used only for email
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