"""Tests for global locale profiles and custom study URL pool loaders."""

from __future__ import annotations

from pathlib import Path

import pytest

from prism_corpus.locales import list_builtin_locales, load_custom_url_pool, load_locale
from prism_corpus.safety import SafetyViolationError


def test_all_builtin_locales_load() -> None:
    codes = list_builtin_locales()
    assert len(codes) >= 12
    assert "en_GB" in codes
    assert "nb_NO" in codes
    for code in codes:
        profile = load_locale(code)
        assert profile.locale_code == code
        assert len(profile.brands) > 0


def test_unknown_locale_raises() -> None:
    with pytest.raises(ValueError):
        load_locale("xx_INVALID")


def test_custom_url_pool_csv_and_two_tier_safety(tmp_path: Path) -> None:
    csv_file = tmp_path / "study_urls.csv"
    csv_file.write_text(
        "polarity,channel,url\n"
        "malicious,sms,https://study-sim.internal/pay\n"
        "safe_twin,,https://royalmail.co.uk.example/track\n",
        encoding="utf-8",
    )

    # Default strict RFC 2606 mode must reject non-RFC-2606 custom domains
    with pytest.raises(SafetyViolationError):
        load_custom_url_pool(csv_file)

    # Explicit study override permits custom domains from the researcher's pool
    pool = load_custom_url_pool(csv_file, allow_custom_domains=True)
    assert pool.malicious["sms"] == ["https://study-sim.internal/pay"]
    assert pool.safe_twin["default"] == ["https://royalmail.co.uk.example/track"]


def test_custom_url_pool_yaml_and_json_formats(tmp_path: Path) -> None:
    json_file = tmp_path / "urls.json"
    json_file.write_text(
        '{"malicious": {"default": ["https://hmrc-fee.test/claim"]}, '
        '"safe_twin": {"email": ["https://hmrc.gov.uk.example/portal"]}}',
        encoding="utf-8",
    )
    pool = load_custom_url_pool(json_file)
    assert pool.malicious["default"] == ["https://hmrc-fee.test/claim"]
    assert pool.safe_twin["email"] == ["https://hmrc.gov.uk.example/portal"]


def test_custom_url_pool_still_blocks_dangerous_schemes(tmp_path: Path) -> None:
    bad_yaml = tmp_path / "dangerous.yaml"
    bad_yaml.write_text(
        "malicious:\n  default:\n    - 'javascript:alert(1)'\n",
        encoding="utf-8",
    )
    with pytest.raises(SafetyViolationError):
        load_custom_url_pool(bad_yaml, allow_custom_domains=True)
