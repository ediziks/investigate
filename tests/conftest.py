"""Shared helpers for the v1.1 tests: where the saved page fixtures live.

Saved copies of third-party pages are local only (git-ignored in `fixtures/pages/`), so tests that need one skip when it
is missing; hand-made fixtures are committed in `fixtures/made/` and must exist, so `made` raises instead of skipping."""
from __future__ import annotations

import hashlib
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


def pytest_make_parametrize_id(config, val, argname):
    """Short ids for long string parameters: pytest puts the test id in an environment variable, and Windows refuses
    values over 32,767 characters; long ids also flood the log. Other values keep pytest's own id."""
    if isinstance(val, (str, bytes)) and len(val) > 60:
        data = val.encode("utf-8", "surrogatepass") if isinstance(val, str) else val
        return f"{argname}-{len(val)}-{hashlib.sha256(data).hexdigest()[:10]}"
    return None


@pytest.fixture
def local_server_ok(monkeypatch):
    """Let the reader's own fetches (`pagelib._open`) reach a test server on 127.0.0.1, and only that address: every other
    private or local address is still refused (`pagelib.internal_address`, looked up at call time)."""
    import pagelib

    real = pagelib.internal_address
    monkeypatch.setattr(pagelib, "internal_address", lambda address: address != "127.0.0.1" and real(address))
