"""YAML loader and discovery utilities for structural blueprints."""

from __future__ import annotations

from pathlib import Path

import yaml

from prism_corpus.schemas.blueprint import Blueprint

# get parent directory of yaml blueprints
_BLUEPRINTS_DIR = Path(__file__).resolve().parent


def load_blueprint(path: Path) -> Blueprint:
    text = path.read_text(encoding="utf-8")
    raw = yaml.safe_load(text)
    if not isinstance(raw, dict):
        raise ValueError(f"Expected a YAML mapping in {path}, got {type(raw).__name__}.")
    return Blueprint.model_validate(raw)


def load_builtin_blueprints() -> list[Blueprint]:
    # load all .yaml files in the _BLUEPRINTS_DIR directory
    blueprints: list[Blueprint] = []
    seen_ids: set[str] = set()  # track ids so no two files can share the same id
    for path in sorted(_BLUEPRINTS_DIR.rglob("*.yaml")):
        blueprint = load_blueprint(path)
        if blueprint.blueprint_id in seen_ids:
            raise ValueError(f"Duplicate blueprint_id '{blueprint.blueprint_id}' in {path.name}.")
        else:
            seen_ids.add(blueprint.blueprint_id)
            blueprints.append(blueprint)
    return blueprints


__all__ = ["load_blueprint", "load_builtin_blueprints"]
