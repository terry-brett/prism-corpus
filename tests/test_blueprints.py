from pathlib import Path

import pytest

from pydantic import ValidationError

from prism_corpus.blueprints import load_blueprint, load_builtin_blueprints
from prism_corpus.schemas import Blueprint, Channel


def test_load_builtin_blueprints_covers_all_channels() -> None:
    blueprints = load_builtin_blueprints()
    assert len(blueprints) >= 9
    assert {bp.channel for bp in blueprints} == {Channel.SMS, Channel.EMAIL, Channel.SOCIAL_DM}
    second_run = load_builtin_blueprints()
    assert [bp.blueprint_id for bp in blueprints] == [bp.blueprint_id for bp in second_run]


def test_load_blueprint_rejects_non_mapping_yaml(tmp_path: Path) -> None:
    bad_file = tmp_path / "empty.yaml"
    bad_file.write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        load_blueprint(bad_file)


def test_empty_malicious_indicators_rejected() -> None:
    data = load_builtin_blueprints()[0].model_dump()
    data["malicious"]["indicators"] = []
    with pytest.raises(ValidationError):
        Blueprint.model_validate(data)

def test_none_empty_safe_twin_rejected() -> None:
    data = load_builtin_blueprints()[0].model_dump()
    data["safe_twin"]["indicators"] = ["urgency"]
    with pytest.raises(ValidationError):
        Blueprint.model_validate(data)

def test_undeclared_slot_placeholder_in_body() -> None:
    data = load_builtin_blueprints()[0].model_dump()
    data["malicious"]["body_template"] = "Urgent: click {undeclared_slot} now"
    with pytest.raises(ValidationError):
        Blueprint.model_validate(data)

def test_undeclared_sender_slot() -> None:
    data = load_builtin_blueprints()[0].model_dump()
    data["malicious"]["sender_slot"] = "nonexistent_sender"
    with pytest.raises(ValidationError):
        Blueprint.model_validate(data)

def test_email_missing_subject_template() -> None:
    email_bp = next(bp for bp in load_builtin_blueprints() if bp.channel == Channel.EMAIL)
    data = email_bp.model_dump()
    data["malicious"]["subject_template"] = None
    with pytest.raises(ValidationError):
        Blueprint.model_validate(data)
