"""Shared helpers for the v1.1 tests: where the saved page fixtures live.

Saved copies of third-party pages are local only (git-ignored in `fixtures/pages/`), so tests that need one skip when it
is missing; hand-made fixtures are committed in `fixtures/made/` and must exist, so `made` raises instead of skipping."""

from pathlib import Path

import pytest

PAGES = Path(__file__).parent / "fixtures" / "pages"
MADE = Path(__file__).parent / "fixtures" / "made"


def page(name: str) -> Path:
    """Path of the saved page `tests/fixtures/pages/<name>`; skips the test when that local-only file is missing."""
    p = PAGES / name
    if not p.exists():
        pytest.skip(f"page fixture missing: {name}")
    return p


def made(name: str) -> Path:
    """Path of the committed hand-made fixture `tests/fixtures/made/<name>`; raises FileNotFoundError when missing."""
    p = MADE / name
    if not p.exists():
        raise FileNotFoundError(f"fixture missing: {p}")
    return p
