"""The three commands say plainly when the interpreter is too old, instead of a traceback (found 2026-12-10: macOS's own
/usr/bin/python3 is 3.9.6 and `pagelib` needs 3.11). Each test runs the real old interpreter and skips where there is none."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

OLD = "/usr/bin/python3"
import importlib.util

ROOT = Path(__file__).parents[1]
# The scripts folder is wherever `read_url` imports from: dev/v11/skill/scripts here, the plugin's scripts folder in the
# public repo (whose tests point pytest at it). first_reply.py lives in tools/ here and in scripts/ in the plugin;
# thread.py is not shipped in the plugin, so a script that is in neither place is left out.
_SPEC = importlib.util.find_spec("read_url")
SCRIPTS_DIR = Path(_SPEC.origin).resolve().parent if _SPEC and _SPEC.origin else ROOT / "skill/scripts"


def _find(name: str) -> Path | None:
    for d in (SCRIPTS_DIR, ROOT / "skill/scripts", ROOT / "tools"):
        if (d / name).is_file():
            return d / name
    return None


SCRIPTS = [p for p in (_find(n) for n in ("read_url.py", "read_service.py", "read_browser.py", "browser_setup.py", "first_reply.py", "thread.py")) if p]


def _old_version() -> tuple[int, int] | None:
    try:
        out = subprocess.run([OLD, "-c", "import sys; print(sys.version_info[0], sys.version_info[1])"],
                             capture_output=True, text=True, timeout=20).stdout.split()
        return int(out[0]), int(out[1])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None


OLD_VERSION = _old_version()
needs_old = pytest.mark.skipif(OLD_VERSION is None or OLD_VERSION >= (3, 11), reason=f"{OLD} is missing or not older than 3.11")


def run(script: Path, path: str, extra_env: dict | None = None) -> subprocess.CompletedProcess:
    env = {"PATH": path, "HOME": os.environ.get("HOME", "/tmp"), **(extra_env or {})}
    return subprocess.run([OLD, str(script), "https://example.invalid/page", "--flag"], capture_output=True, text=True, env=env, timeout=30)


@needs_old
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_an_old_interpreter_gets_the_status_line_and_no_traceback(script):
    r = run(script, "/usr/bin:/bin")  # no newer interpreter on this PATH
    assert r.returncode == 2
    assert r.stdout.startswith("NOT CHECKED: not fetched: this command needs Python 3.11 or newer")
    assert "%d.%d" % OLD_VERSION in r.stdout and "Traceback" not in r.stderr and "Traceback" not in r.stdout


@needs_old
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_a_newer_interpreter_on_the_path_is_used_with_the_same_arguments(script, tmp_path):
    fake = tmp_path / "python3.12"
    fake.write_text('#!/bin/sh\necho "NEWER $@"\n', encoding="utf-8")
    fake.chmod(0o755)
    r = run(script, f"{tmp_path}:/usr/bin:/bin")
    assert r.returncode == 0 and r.stdout.strip() == f"NEWER {script} https://example.invalid/page --flag"


@needs_old
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_the_guard_cannot_loop(script, tmp_path):
    fake = tmp_path / "python3.12"
    fake.write_text(f'#!/bin/sh\nexec {OLD} "$@"\n', encoding="utf-8")  # a "newer" name that is the old interpreter again
    fake.chmod(0o755)
    r = run(script, f"{tmp_path}:/usr/bin:/bin")
    assert r.returncode == 2 and r.stdout.startswith("NOT CHECKED:") and "Traceback" not in r.stderr


@needs_old
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_the_highest_newer_interpreter_is_used_beyond_any_fixed_list(script, tmp_path):
    """Found 2026-12-12: the guard searched python3.14 down to 3.11 only. Any python3.N with N of 11 or more counts,
    the highest first, across the PATH; a python3.10 or a python3.15-config does not."""
    low, high = tmp_path / "low", tmp_path / "high"
    for folder, names in ((low, ["python3.12", "python3.10"]), (high, ["python3.15", "python3.15-config", "python3.9"])):
        folder.mkdir()
        for name in names:
            (folder / name).write_text(f'#!/bin/sh\necho "{name} $@"\n', encoding="utf-8")
            (folder / name).chmod(0o755)
    r = run(script, f"{low}:{high}:/usr/bin:/bin")
    assert r.returncode == 0 and r.stdout.strip() == f"python3.15 {script} https://example.invalid/page --flag"


@needs_old
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_an_interpreter_that_does_not_run_is_skipped(script, tmp_path):
    """Review 2026-12-12: pyenv puts a shim python3.N on PATH for every installed version; one not selected exits 127.
    Each candidate is tried with a one-line check, highest first, and the first that runs is used."""
    for name, code in (("python3.15", 127), ("python3.12", 0)):
        (tmp_path / name).write_text(f'#!/bin/sh\n[ "$1" = -c ] && exit {code}\necho "{name} $@"\n', encoding="utf-8")
        (tmp_path / name).chmod(0o755)
    r = run(script, f"{tmp_path}:/usr/bin:/bin")
    assert r.returncode == 0 and r.stdout.strip() == f"python3.12 {script} https://example.invalid/page --flag"


def test_the_guards_are_the_same_text():
    def guard(p: Path) -> str:
        t = p.read_text(encoding="utf-8")
        return t[t.index("# ---- interpreter guard"):t.index("# ---- end of the interpreter guard")]
    assert len({guard(p) for p in SCRIPTS}) == 1


def test_a_current_interpreter_is_not_affected():
    r = subprocess.run([sys.executable, str(SCRIPTS[0]), "--help"], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0 and r.stdout.startswith("read_url:")  # the help text, not the guard's line
