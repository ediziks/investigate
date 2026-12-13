"""browser_setup: install the browser fallback of read_browser.py, once, on the user's yes (/investigate:investigate setup).

Usage:
  python3 browser_setup.py

Makes one folder (INVESTIGATE_BROWSER_HOME, by default investigate/browser in the user's cache folder) and puts there,
and nowhere else: a Python environment made with this interpreter; Playwright and its one dependency, installed with pip
from browser-requirements.txt (exact versions, every file's hash checked, wheels only, no other package, no cache, pip's
own settings and every PIP_* variable ignored); and Chromium's headless shell (PLAYWRIGHT_BROWSERS_PATH inside the
folder, no system packages). It writes a stamp with Playwright's and Chromium's versions last, and prints what it
installed, the size, and how to undo it (delete the folder). It refuses a folder that is not the user's own or that group
or others can write, and a Playwright without web socket routing (read_browser.py needs it to guard every request).

This command is kept out of the skill's pre-approved tools on purpose: Claude Code asks before it runs.

Exit codes: 0 installed; 2 a step failed (its last lines of output are printed); 1 a usage error.
"""

from __future__ import annotations

# ---- interpreter guard (kept identical in read_url.py, read_service.py, first_reply.py and thread.py; a test compares them)
# The modules below need Python 3.11 (pyproject: requires-python >= 3.11); macOS's own /usr/bin/python3 is older. This
# block must itself run on an old interpreter: plain syntax only. It hands the same arguments to a newer interpreter
# found by name on PATH, once (the environment marker stops a loop), or prints the command's status form and exits 2.
import sys

if sys.version_info < (3, 11):
    import os
    import re

    import subprocess

    # The highest python3.N on PATH with N of 11 or more that runs (a new release needs no edit here; a pyenv shim of a
    # version not selected exits 127 and is skipped); of the same N, the first one on PATH.
    _newer, _found = None, []
    if not os.environ.get("INVESTIGATE_READER_REEXEC"):
        for _i, _dir in enumerate(os.environ.get("PATH", "").split(os.pathsep)):
            try:
                _names = os.listdir(_dir or ".")
            except OSError:
                continue
            for _name in _names:
                _m = re.match(r"python3\.([0-9]+)$", _name)
                _path = os.path.join(_dir or ".", _name)
                if _m and int(_m.group(1)) >= 11 and os.path.isfile(_path) and os.access(_path, os.X_OK):
                    _found.append((-int(_m.group(1)), _i, os.path.abspath(_path)))
        for _minor, _i, _path in sorted(_found):
            try:
                _runs = subprocess.call([_path, "-c", "import sys; sys.exit(sys.version_info < (3, 11))"],
                                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                        timeout=20) == 0
            except Exception:
                _runs = False
            if _runs:
                _newer = _path
                break
    if _newer:
        os.environ["INVESTIGATE_READER_REEXEC"] = "1"
        os.execv(_newer, [_newer, os.path.abspath(__file__)] + sys.argv[1:])
    print("NOT CHECKED: not fetched: this command needs Python 3.11 or newer; this interpreter is %d.%d (%s)"
          % (sys.version_info[0], sys.version_info[1], sys.executable))
    sys.exit(2)
# ---- end of the interpreter guard

import io
import os
import subprocess
from pathlib import Path
from typing import Callable

import read_browser

REQUIREMENTS = Path(__file__).resolve().with_name("browser-requirements.txt")
# Launches the installed shell once: its version for the stamp, and a check that this Playwright can route web sockets.
_PROBE = ("from playwright.sync_api import BrowserContext, sync_playwright\n"
          "assert hasattr(BrowserContext, 'route_web_socket'), 'no web socket routing'\n"
          "with sync_playwright() as p:\n"
          "    b = p.chromium.launch(headless=True)\n"
          "    print(b.version)\n"
          "    b.close()\n")


def _size(home: Path) -> int:
    total = 0
    for root, _dirs, files in os.walk(home):
        for name in files:
            try:
                total += os.lstat(os.path.join(root, name)).st_size
            except OSError:
                pass
    return total


def _clean_env(browsers: Path) -> dict[str, str]:
    """This process's environment without pip's and Playwright's own settings (PIP_*, PLAYWRIGHT_*: an index, a proxy,
    a download host), with PLAYWRIGHT_BROWSERS_PATH set to the folder."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("PIP_", "PLAYWRIGHT_"))}
    env["PLAYWRIGHT_BROWSERS_PATH"] = str(browsers)
    return env


def setup(home: Path, write: Callable[[str], object], run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> int:
    """Install the browser into `home` alone (see the module help). 0 when done, 2 when a step failed."""
    py, browsers = read_browser._venv_python(home), read_browser._browsers(home)
    if why := read_browser.unsafe_folder(home):
        write(f"setup failed: {why}; use a folder of your own (INVESTIGATE_BROWSER_HOME) or delete that one\n")
        return 2
    env = _clean_env(browsers)
    steps = [
        ("make the Python environment", [sys.executable, "-m", "venv", str(home / "venv")]),
        ("install Playwright", [str(py), "-m", "pip", "--isolated", "install", "--disable-pip-version-check", "--no-input",
                                "--no-cache-dir", "--require-hashes", "--only-binary=:all:", "--no-deps",
                                "-r", str(REQUIREMENTS)]),
        ("download Chromium's headless shell", [str(py), "-m", "playwright", "install", "--only-shell", "chromium"]),
        ("read Playwright's version", [str(py), "-m", "playwright", "--version"]),
        ("start Chromium once", [str(py), "-I", "-c", _PROBE]),
    ]
    try:
        home.mkdir(parents=True, exist_ok=True, mode=0o700)
        (home / read_browser.READY).unlink(missing_ok=True)
    except OSError as e:
        write(f"setup failed: the folder {home} cannot be written ({e.strerror or type(e).__name__})\n")
        return 2
    outputs = []
    for what, args in steps:
        try:
            done = run(args, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
            ok, output = done.returncode == 0, f"{done.stdout or ''}{done.stderr or ''}"
        except OSError as e:
            ok, output = False, e.strerror or type(e).__name__
        if not ok:
            tail = "\n".join(output.strip().splitlines()[-5:])
            write(f"setup failed: could not {what}\n{tail}\nnothing was installed outside {home}; delete that folder to undo\n")
            return 2
        outputs.append(output.strip().splitlines()[-1] if output.strip() else "")
        if why := read_browser.unsafe_folder(home):  # the venv is made by this step: its folders are checked as they come
            write(f"setup failed: {why}\n")
            return 2
    playwright = "Playwright " + outputs[3].removeprefix("Version ").strip()
    stamp = f"{playwright}, Chromium {outputs[4].strip()} headless shell"
    (home / read_browser.READY).write_text(stamp + "\n", encoding="utf-8")
    write(f"installed: {stamp}, in {home} (Python environment in venv, browser in browsers)\n"
          f"size: {_size(home) / 1e6:.0f} MB, all in {home}\n"
          f"undo: delete the folder {home}\n")
    return 0


def main(argv: list[str], out: io.TextIOBase | None = None, home: Path | None = None,
         run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> int:
    """The command; `home` and `run` (the subprocess runner) are for tests."""
    write = out.write if out is not None else (lambda text: sys.stdout.write(text))
    if any(a in ("-h", "--help") for a in argv):
        write(__doc__.strip() + "\n")
        return 0
    if argv:
        write("usage error: browser_setup.py takes no arguments (see browser_setup.py --help)\n")
        return 1
    return setup(home if home is not None else read_browser.home_folder(), write, run)


if __name__ == "__main__":
    import read_url
    read_url.utf8_stdio()
    sys.exit(main(sys.argv[1:]))
