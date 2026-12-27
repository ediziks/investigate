"""The commands run on Python 3.9, macOS's own /usr/bin/python3, and say plainly when the interpreter is older, instead of a
traceback (found 2026-12-10). Until 2026-12-25 they asked for 3.11: with only the system Python the page reader then never
started in half of the test runs. The guard's tests run a copy of the script whose guard calls today's interpreter too old."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

import importlib.util

SYSTEM = "/usr/bin/python3"
FIRST_LINE = "if sys.version_info < (3, 9):"  # the guard's own condition; the check of a candidate is another line

ROOT = Path(__file__).parents[1]
# The scripts folder is wherever `read_url` imports from: dev/v11/skill/scripts here, the plugin's scripts folder in the
# public repo (whose tests point pytest at it). first_reply.py lives beside them (moved from tools/ for the thread reader);
# thread.py is not shipped in the plugin, so a script that is in neither place is left out.
_SPEC = importlib.util.find_spec("read_url")
SCRIPTS_DIR = Path(_SPEC.origin).resolve().parent if _SPEC and _SPEC.origin else ROOT / "skill/scripts"


def _find(name: str) -> Path | None:
    for d in (SCRIPTS_DIR, ROOT / "skill/scripts", ROOT / "tools"):
        if (d / name).is_file():
            return d / name
    return None


SCRIPTS = [p for p in (_find(n) for n in ("read_url.py", "read_service.py", "read_browser.py", "browser_setup.py", "first_reply.py", "thread.py")) if p]


@pytest.fixture
def guarded(tmp_path_factory):
    """script -> a copy whose guard takes the running interpreter for an old one (the copy needs none of its modules: the guard ends it)."""
    folder = tmp_path_factory.mktemp("guarded")

    def make(script: Path) -> Path:
        text = script.read_text(encoding="utf-8")
        assert text.count(FIRST_LINE) == 1
        copy = folder / script.name
        copy.write_text(text.replace(FIRST_LINE, "if True:"), encoding="utf-8")
        return copy
    return make


# The PATH of these tests holds only their own folders, not /usr/bin: a system may have a newer python3.N there (Ubuntu 26.04
# has 3.14), and the guard would rightly pick it. The stand-ins need nothing from PATH: /bin/sh and its built-ins.
STAND_INS = pytest.mark.skipif(sys.platform == "win32", reason="the stand-in interpreters are shell scripts")


def run(script: Path, path: str, extra_env: dict | None = None) -> subprocess.CompletedProcess:
    env = {"PATH": path, "HOME": os.environ.get("HOME", "/tmp"), **(extra_env or {})}
    if "SYSTEMROOT" in os.environ:  # Windows: Python 3.9 does not start without it
        env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
    return subprocess.run([sys.executable, str(script), "https://example.invalid/page", "--flag"], capture_output=True, text=True, env=env, timeout=30)


def _version(python: str) -> tuple[int, int] | None:
    try:
        out = subprocess.run([python, "-c", "import sys; print(sys.version_info[0], sys.version_info[1])"],
                             capture_output=True, text=True, timeout=20).stdout.split()
        return int(out[0]), int(out[1])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None


SYSTEM_VERSION = _version(SYSTEM)


@pytest.mark.skipif(SYSTEM_VERSION is None or not (3, 9) <= SYSTEM_VERSION < (3, 11), reason=f"{SYSTEM} is not Python 3.9 or 3.10")
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_the_system_python_runs_the_command_itself(script):
    r = subprocess.run([SYSTEM, str(script), "--help"], capture_output=True, text=True, timeout=30,
                       env={"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp")})
    assert r.returncode == 0 and "needs Python" not in r.stdout and "Traceback" not in r.stderr


@pytest.mark.skipif(SYSTEM_VERSION is None or not (3, 9) <= SYSTEM_VERSION < (3, 11), reason=f"{SYSTEM} is not Python 3.9 or 3.10")
def test_the_system_python_reads_a_page(tmp_path):
    page = tmp_path / "page.html"
    page.write_text("<html><head><title>T</title></head><body><main><h1>Prices</h1><p>" + "The fare is 42 euros. " * 40
                    + "</p></main></body></html>", encoding="utf-8")
    r = subprocess.run([SYSTEM, str(SCRIPTS[0]), "--file", str(page), "--dir", str(tmp_path / "out")], capture_output=True, text=True,
                       timeout=60, env={"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp")})
    assert r.returncode == 0 and "The fare is 42 euros." in r.stdout and "Traceback" not in r.stderr


@pytest.mark.skipif(SYSTEM_VERSION is None or not (3, 9) <= SYSTEM_VERSION < (3, 11), reason=f"{SYSTEM} is not Python 3.9 or 3.10")
@pytest.mark.parametrize("wrapped", [False, True], ids=["bare", "in a URLError"])
def test_a_timeout_on_the_system_python_is_a_timeout(wrapped):
    """Python 3.9's `socket.timeout` is not a `TimeoutError` yet: it must not become a network error."""
    code = ("import socket, sys, urllib.error; sys.path.insert(0, sys.argv[1]); import pagelib\n"
            "def opener(*a, **k): raise " + ("urllib.error.URLError(socket.timeout('x'))" if wrapped else "socket.timeout('x')") + "\n"
            "f = pagelib._fetch('https://example.invalid/', '*/*', 'direct', 1.0, opener); print(repr(f))")
    r = subprocess.run([SYSTEM, "-c", code, str(SCRIPTS_DIR)], capture_output=True, text=True, timeout=30, env={"PATH": "/usr/bin:/bin"})
    assert "timeout" in r.stdout and "network error" not in r.stdout, r.stdout + r.stderr


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_an_old_interpreter_gets_the_status_line_and_no_traceback(script, guarded, tmp_path):
    r = run(guarded(script), str(tmp_path))  # no newer interpreter on this PATH
    assert r.returncode == 2
    assert r.stdout.startswith("NOT CHECKED: not fetched: this command needs Python 3.9 or newer")
    assert "%d.%d" % sys.version_info[:2] in r.stdout and "Traceback" not in r.stderr and "Traceback" not in r.stdout


@STAND_INS
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_a_newer_interpreter_on_the_path_is_used_with_the_same_arguments(script, guarded, tmp_path):
    script = guarded(script)
    fake = tmp_path / "python3.12"
    fake.write_text('#!/bin/sh\necho "NEWER $@"\n', encoding="utf-8")
    fake.chmod(0o755)
    r = run(script, str(tmp_path))
    assert r.returncode == 0 and r.stdout.strip() == f"NEWER {script} https://example.invalid/page --flag"


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_the_guard_cannot_loop(script, guarded, tmp_path):
    script = guarded(script)
    fake = tmp_path / "python3.12"
    fake.write_text(f'#!/bin/sh\nexec {sys.executable} "$@"\n', encoding="utf-8")  # a "newer" name that is the old interpreter again
    fake.chmod(0o755)
    r = run(script, str(tmp_path))
    assert r.returncode == 2 and r.stdout.startswith("NOT CHECKED:") and "Traceback" not in r.stderr


@STAND_INS
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_the_highest_newer_interpreter_is_used_beyond_any_fixed_list(script, guarded, tmp_path):
    """Found 2026-12-12: the guard searched python3.14 down to 3.11 only. Any python3.N with N of 9 or more counts,
    the highest first, across the PATH; a python3.8 or a python3.15-config does not."""
    script = guarded(script)
    low, high = tmp_path / "low", tmp_path / "high"
    for folder, names in ((low, ["python3.12", "python3.8"]), (high, ["python3.15", "python3.15-config", "python3.9"])):
        folder.mkdir()
        for name in names:
            (folder / name).write_text(f'#!/bin/sh\necho "{name} $@"\n', encoding="utf-8")
            (folder / name).chmod(0o755)
    r = run(script, f"{low}:{high}")
    assert r.returncode == 0 and r.stdout.strip() == f"python3.15 {script} https://example.invalid/page --flag"


@STAND_INS
@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_an_interpreter_that_does_not_run_is_skipped(script, guarded, tmp_path):
    """Review 2026-12-12: pyenv puts a shim python3.N on PATH for every installed version; one not selected exits 127.
    Each candidate is tried with a one-line check, highest first, and the first that runs is used."""
    script = guarded(script)
    for name, code in (("python3.15", 127), ("python3.12", 0)):
        (tmp_path / name).write_text(f'#!/bin/sh\n[ "$1" = -c ] && exit {code}\necho "{name} $@"\n', encoding="utf-8")
        (tmp_path / name).chmod(0o755)
    r = run(script, str(tmp_path))
    assert r.returncode == 0 and r.stdout.strip() == f"python3.12 {script} https://example.invalid/page --flag"


def test_the_guards_are_the_same_text():
    def guard(p: Path) -> str:
        t = p.read_text(encoding="utf-8")
        return t[t.index("# ---- interpreter guard"):t.index("# ---- end of the interpreter guard")]
    assert len({guard(p) for p in SCRIPTS}) == 1


def test_a_current_interpreter_is_not_affected():
    r = subprocess.run([sys.executable, str(SCRIPTS[0]), "--help"], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0 and r.stdout.startswith("read_url:")  # the help text, not the guard's line
