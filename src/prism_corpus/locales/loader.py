"""Loaders for built-in locale profiles and researcher-supplied custom URL pools."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from prism_corpus.locales.schema import CustomUrlPool, LocaleProfile
from prism_corpus.safety import validate_url

_LOCALES_DIR = Path(__file__).resolve().parent


def list_builtin_locales() -> list[str]:
    """Return sorted locale codes (e.g. 'en_GB', 'nb_NO') for all built-in YAML profiles."""
    return [locale_path.stem for locale_path in sorted(_LOCALES_DIR.glob("*.yaml"))]


def load_locale(locale_code: str) -> LocaleProfile:
    """Load and validate a built-in locale profile by its locale code."""
    path = _LOCALES_DIR / f"{locale_code}.yaml"
    if not path.is_file():
        raise ValueError(f"Unknown locale '{locale_code}'.")
    text = path.read_text(encoding="utf-8")
    raw = yaml.safe_load(text)
    if not isinstance(raw, dict):
        raise ValueError(f"Expected a YAML mapping in {path}, got {type(raw).__name__}.")
    return LocaleProfile.model_validate(raw)


def _parse_csv_url_pool(text: str, path: Path) -> dict[str, dict[str, list[str]]]:
    """Parse a CSV file with columns (polarity, url[, channel]) into CustomUrlPool dict form."""
    reader = csv.DictReader(text.splitlines())
    if reader.fieldnames is None or not {"polarity", "url"}.issubset(set(reader.fieldnames)):
        raise ValueError(
            f"CSV custom URL file {path} must define at least 'polarity' and 'url' columns."
        )

    grouped: dict[str, dict[str, list[str]]] = {"malicious": {}, "safe_twin": {}}
    for line_no, row in enumerate(reader, start=2):
        polarity = (row.get("polarity") or "").strip()
        if polarity not in grouped:
            raise ValueError(
                f"Invalid polarity '{polarity}' at {path}:{line_no}; "
                "expected 'malicious' or 'safe_twin'."
            )
        url = (row.get("url") or "").strip()
        if not url:
            raise ValueError(f"Empty 'url' value at {path}:{line_no}.")
        channel = (row.get("channel") or "").strip() or "default"
        grouped[polarity].setdefault(channel, []).append(url)

    return grouped


def _validate_pool_urls(pool: CustomUrlPool, *, allow_custom_domains: bool) -> None:
    """Validate every URL in the pool against RFC 2606 or study-override scheme rules."""
    for bucket_map in (pool.malicious, pool.safe_twin):
        for url_list in bucket_map.values():
            for raw_url in url_list:
                cleaned = raw_url.strip()
                if allow_custom_domains:
                    # Extract hostname so scheme, userinfo, whitespace, and IP checks still run
                    parsed = (
                        urlsplit(cleaned)
                        if "://" in cleaned or cleaned.startswith("//")
                        else urlsplit(f"https://{cleaned}")
                    )
                    allowed = frozenset({parsed.hostname}) if parsed.hostname else frozenset()
                    validate_url(cleaned, allowed_custom_domains=allowed)
                else:
                    validate_url(cleaned)


def load_custom_url_pool(
    path: Path,
    *,
    allow_custom_domains: bool = False,
) -> CustomUrlPool:
    """Load and safety-check a custom URL pool from YAML (.yaml/.yml), JSON (.json), or CSV."""
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()

    if suffix in (".yaml", ".yml"):
        raw = yaml.safe_load(text)
    elif suffix == ".json":
        raw = json.loads(text)
    elif suffix == ".csv":
        raw = _parse_csv_url_pool(text, path)
    else:
        raise ValueError(
            f"Unsupported custom URL file extension '{path.suffix}'; "
            "expected .yaml, .yml, .json, or .csv."
        )

    if not isinstance(raw, dict):
        raise ValueError(f"Expected a mapping in {path}, got {type(raw).__name__}.")

    pool = CustomUrlPool.model_validate(raw)
    _validate_pool_urls(pool, allow_custom_domains=allow_custom_domains)
    return pool


__all__ = [
    "list_builtin_locales",
    "load_custom_url_pool",
    "load_locale",
]
