# Contributing to prism-corpus

Thank you for contributing to PRISM (*Procedural Research Inventory for Synthetic Messaging*).

## Scope & Research Safety Rules

PRISM exists exclusively to produce controlled, reproducible stimuli for defensive ML benchmarking and human-subject usable-security studies. All contributions must follow these rules:

1. **Mandatory RFC 2606 Defanging:** Any URL, hostname, or email domain in blueprints, locale packs, tests, or documentation must use reserved non-routable namespaces (`.test`, `.example`, `.invalid`, or `example.{com,net,org}`).
2. **No Transport or Scraping Code:** Do not submit SMTP, SMS, messaging-API senders, or live webpage/brand scrapers.
3. **Deterministic Reproducibility:** Core Layer 1 and Layer 2 components must produce identical outputs for a given random seed without network access.

## Local Workflow

1. Create a virtual environment on Python 3.11+ and install development dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"
   ```
2. Run formatting, linting, type checks, and tests before opening a pull request:
   ```bash
   ruff check src tests
   mypy src
   pytest
   ```

## Reporting Issues

Open an issue on the [GitHub issue tracker](https://github.com/terry-brett/prism-corpus/issues) with steps to reproduce, Python version, and expected behaviour.
