from enum import StrEnum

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