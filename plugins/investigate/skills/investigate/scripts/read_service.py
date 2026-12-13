"""read_service: read one page through the Jina reading service, only after the user said yes to it (SKILL.md step 3).

Usage:
  python3 read_service.py URL [--find WORDS] [--context N] [--max-chars N] [--dir DIR] [--max-seconds N]

The page is read through Jina alone (no direct fetch, no stored copy, no other service), with every check of the page
reader, and printed in read_url.py's form (see python3 read_url.py --help for the lines). The text counts as read only
when the status line is plain `status: ok`; `ok WITH A WARNING` (for example a redirect to a login page) counts as not
read. This command is kept out of the skill's pre-approved tools on purpose, so Claude Code asks the user before it runs:
read_url.py never reads a page through a service after the site refused it.

Exit codes as read_url.py: 0 a read page; 2 NOT CHECKED or an internal error; 1 a usage error (one line).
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

import read_url


def main(argv: list[str], out: io.TextIOBase | None = None, **kw: object) -> int:
    """Run the service read: read_url's `main` with `--service jina`, taken only from here (`service_entry`). Its own
    help; no `--service` (Jina is the one service) and no `--file` of the caller."""
    write = out.write if out is not None else (lambda text: sys.stdout.write(text))
    if any(a in ("-h", "--help") for a in argv):
        write(__doc__.strip() + "\n")
        return 0
    for arg in argv:
        if arg.startswith(("--serv", "--fil")):
            write(f"usage error: read_service.py reads through Jina only; {arg.split('=', 1)[0]} is not taken (see read_service.py --help)\n")
            return 1
    return read_url.main(argv + ["--service", "jina"], out=out, service_entry=True, **kw)


if __name__ == "__main__":
    read_url.utf8_stdio()
    sys.exit(main(sys.argv[1:], handle_signals=True, sweep_dir=read_url._temp_root()))
