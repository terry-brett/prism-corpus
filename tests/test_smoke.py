"""Smoke tests for the prism-corpus package skeleton."""

from __future__ import annotations

import pytest

from prism_corpus import __version__
from prism_corpus.cli import main


def test_version_is_defined() -> None:
    assert __version__ == "0.1.0.dev0"


def test_cli_no_args_prints_help(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main([])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "prism" in captured.out
    assert "generate" in captured.out


def test_cli_unimplemented_subcommand_raises() -> None:
    with pytest.raises(NotImplementedError):
        main(["generate"])
