"""The conversion child process: converts one fetched body and writes the `Converted` as JSON to its standard output.

The command (`read_url.py`) starts this file as `python3 -I convert_worker.py JOB_DIR` with a minimal environment, its
working folder a fresh temp folder and its standard output a file there, and kills it (with any program it started) at a
time, memory or output limit. A hostile page can then stall or exhaust only this process, never the command. The
converters' own work guard (`pageconv`) stays the first, graceful bound; this process is the backstop.

Protocol: `JOB_DIR/job.json` holds the reply's `url`, `status`, `headers`, `route`, `error`, the page class `klass`, the
fetch day `today`, the parent's time limit `seconds`, memory limit `max_bytes` and process id `parent`; `JOB_DIR/body`
holds the body bytes; `JOB_DIR/pids` (`PIDS`), written by the parent right after the start, holds the worker's and the
parent's process id, so a later command can sweep a folder both left behind (`read_url.sweep_stale`). The output is one
JSON object with `main`, `full`, `title`, `notes`, `facts` and `dates` (the page's dates, `dates_of`: read here, so the
child's limits cover them and the command never scans a raw page), and the exit code is 0; any other exit code, or
output that is not that object, is a crash. An error inside the dates step loses only the dates (none are given), never
the conversion; running out of memory there is a memory exit as anywhere. `--converter FILE:FUNCTION` runs another
converter with the same signature (tests only: a slow, hungry or crashing stand-in).

The worker also protects itself, for when the parent cannot (it was killed, or it hangs): it caps its own memory where
the system allows it (`resource.setrlimit`; macOS refuses, and then only the parent's watch holds; Windows has no such
limit, so there the cap is not applied), and a watch thread stops the worker with everything it started once its own
deadline (`seconds` plus `GRACE`) passes or its parent is gone;
in the second case it also removes its job folder (the page's body) when that folder is one the command made
(`read_url-*`). An alarm a second later ends the process even when the watch thread cannot run.

Standard library only, plus `pagelib` and `pagedates`.
"""

from __future__ import annotations

import dataclasses
import importlib.util
import json
import math
import os
import shutil
import signal
import sys
import tempfile
import threading
import time
from pathlib import Path

if __name__ == "__main__":  # `-I` leaves the script's own folder off the import path; nothing else is added
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import pagedates  # noqa: E402
import pagelib  # noqa: E402

JOB, BODY, PIDS = "job.json", "body", "pids"
MEMORY_EXIT = 4  # the exit code of a worker whose conversion ran out of the memory it was allowed
GRACE = 3.0  # seconds past the parent's limit after which the worker stops itself: the parent normally stops it first
_WATCH_EVERY = 0.2  # seconds between two looks of the watch thread at the clock and the parent
_FOLDER_PREFIX = "read_url-"  # the job folders the command makes; only such a folder is removed by the worker itself


def job(f: pagelib.Fetched, klass: str, seconds: float | None = None, max_bytes: int | None = None,
        today: str = "") -> dict[str, object]:
    """The job file's content for the reply `f` of class `klass` (its body goes to the `BODY` file), with the fetch day
    `today` (for the page's dates), the parent's time limit `seconds` and memory limit `max_bytes` (None: none given) and
    the parent's process id (the process that writes the job starts the worker)."""
    return {"url": f.url, "status": f.status, "headers": dict(f.headers), "route": f.route, "error": f.error, "klass": klass,
            "today": today, "seconds": seconds, "max_bytes": max_bytes, "parent": os.getpid()}


def dates_of(f: pagelib.Fetched, converted: pagelib.Converted, today: str, notes: list[str] | None = None) -> list[pagedates.PageDate]:
    """The page's dates (`pagedates.page_dates`) as of `today`, or, for a copy (a copy route's reply with its capture
    date), as of that capture date: a date after the capture is the archive's or a later page's, not this copy's. A
    missing or stuck `pdfinfo` is noted in `notes` when it is a list."""
    captured = f.headers.get(pagelib.COPY_DATE, "") if isinstance(f.headers, dict) else ""
    if f.route in pagelib._COPY_ROUTES and isinstance(captured, str) and pagedates._ISO_DAY.fullmatch(captured):
        today = captured
    return pagedates.page_dates(f, converted, today, notes=notes)


def _cap_memory(max_bytes: object) -> None:
    """Cap this process's address space and data size at `max_bytes` where the system allows it; a refusal (macOS refuses
    both) or a missing limit is ignored, the parent's watch still holds. Windows has no `resource` module: there the cap
    is not applied at all (imported here, not at the top, so the worker still loads there)."""
    if not isinstance(max_bytes, int) or isinstance(max_bytes, bool) or max_bytes <= 0:
        return
    try:
        import resource
    except ImportError:
        return
    for name in ("RLIMIT_AS", "RLIMIT_DATA"):
        try:
            limit = getattr(resource, name)
            hard = resource.getrlimit(limit)[1]
            resource.setrlimit(limit, (max_bytes if hard == resource.RLIM_INFINITY else min(max_bytes, hard), hard))
        except (AttributeError, ValueError, OSError):
            pass


def _stop_all(folder: Path, orphaned: bool) -> None:
    """End this worker and every program it started (its process group, which it leads). When the parent is gone
    (`orphaned`), the job folder is removed first if the command made it; a living parent removes it itself (and may
    still be reading the output there)."""
    if orphaned and folder.name.startswith(_FOLDER_PREFIX):
        shutil.rmtree(folder, ignore_errors=True)
    try:
        if hasattr(os, "getpgrp") and os.getpgrp() == os.getpid():
            os.killpg(os.getpid(), signal.SIGKILL)
    except OSError:
        pass
    os._exit(1)  # on Windows the parent kills the worker's process tree (`read_url._kill_tree`)


def _watch(folder: Path, seconds: object, parent: object) -> None:
    """Start the watch thread (a daemon) and the backstop alarm: past `seconds` plus `GRACE`, or once the parent is gone
    (this process's parent is no longer `parent`, the process id the job names; it may be gone before the worker starts),
    `_stop_all`. Without a usable `seconds` only the parent is watched."""
    parent = parent if isinstance(parent, int) and not isinstance(parent, bool) and parent > 1 else os.getppid()
    limit = float(seconds) + GRACE if isinstance(seconds, (int, float)) and not isinstance(seconds, bool) and seconds > 0 else None
    deadline = None if limit is None else time.monotonic() + limit
    if limit is not None and hasattr(signal, "SIGALRM"):
        signal.signal(signal.SIGALRM, signal.SIG_DFL)  # the default action ends the process, also inside C code
        signal.alarm(math.ceil(limit) + 1)
    # Windows has no alarm: the watch thread below and the parent's time limit end the worker there.

    def watch() -> None:
        while True:
            time.sleep(_WATCH_EVERY)
            if os.getppid() != parent:
                _stop_all(folder, orphaned=True)
            if deadline is not None and time.monotonic() > deadline:
                _stop_all(folder, orphaned=False)

    threading.Thread(target=watch, name="convert-worker-watch", daemon=True).start()


def to_json(c: pagelib.Converted, dates: list[pagedates.PageDate]) -> str:
    """`c` and the page's `dates` as the output object. ASCII only (`\\u` escapes), so no character of a page can break the
    encoding."""
    return json.dumps({"main": c.main, "full": c.full, "title": c.title, "notes": list(c.notes), "facts": c.facts,
                       "dates": [[d.day, d.kind, d.source] for d in dates]}, ensure_ascii=True, default=list)


def from_json(raw: bytes) -> tuple[pagelib.Converted, list[pagedates.PageDate]] | None:
    """The `Converted` and the page's dates in the child's output, or None when the output is not exactly the expected
    object: fields of the right types (strings; a list of strings; a dict; a list of three strings per date). Heading pairs
    come back as tuples, as the HTML converter gives them."""
    try:
        obj = json.loads(raw)
    except (ValueError, RecursionError):
        return None
    if not isinstance(obj, dict) or set(obj) != {"main", "full", "title", "notes", "facts", "dates"}:
        return None
    main, full, title, notes, facts, dates = (obj[k] for k in ("main", "full", "title", "notes", "facts", "dates"))
    if not (isinstance(main, str) and isinstance(full, str) and isinstance(title, str) and isinstance(facts, dict)
            and isinstance(notes, list) and all(isinstance(n, str) for n in notes) and isinstance(dates, list)
            and all(isinstance(d, list) and len(d) == 3 and all(isinstance(x, str) for x in d) for d in dates)):
        return None
    if isinstance(facts.get("headings"), list):
        facts["headings"] = [tuple(h) if isinstance(h, list) else h for h in facts["headings"]]
    return pagelib.Converted(main, full, title, notes, facts), [pagedates.PageDate(*d) for d in dates]


def _converter(spec: str) -> pagelib.Converter:
    """The function `FUNCTION` of the Python file `FILE` (spec `FILE:FUNCTION`)."""
    path, _, name = spec.rpartition(":")
    loaded = importlib.util.spec_from_file_location("child_converter", path)
    module = importlib.util.module_from_spec(loaded)
    loaded.loader.exec_module(module)
    return getattr(module, name)


def main(argv: list[str], guard: bool = False) -> int:
    """Convert the job in `argv[0]`; exit 0 with the JSON on standard output, 2 on a bad call, 3 when the converter gave
    no `Converted`, `MEMORY_EXIT` when it ran out of memory. An exception ends the process with Python's own exit code 1
    (the parent calls that a crash). With `guard` (when run as a program) the worker caps its memory, watches its
    deadline and its parent, and keeps its temp files in the job folder."""
    if len(argv) not in (1, 3) or (len(argv) == 3 and argv[1] != "--converter"):
        return 2
    folder = Path(argv[0])
    spec = json.loads((folder / JOB).read_text(encoding="utf-8"))
    if guard:
        _watch(folder, spec.get("seconds"), spec.get("parent"))
        _cap_memory(spec.get("max_bytes"))
        tempfile.tempdir = str(folder)  # a converter's temp files (a PDF for pdftotext) go where the parent removes them
    f = pagelib.Fetched(spec["url"], spec["status"], spec["headers"], (folder / BODY).read_bytes(), spec["route"], spec["error"])
    convert = _converter(argv[2]) if len(argv) == 3 else pagelib._convert
    try:
        got = convert(f, spec["klass"])
        if not isinstance(got, pagelib.Converted):
            return 3
        got = pagelib.bounded(got, len(f.raw))  # the text a small body may expand to is bounded here, before the parent reads it
        try:
            found: list[str] = []
            dates = dates_of(f, got, spec.get("today") or "", found)
            got = dataclasses.replace(got, notes=[*got.notes, *(n for n in found if n not in got.notes)])
        except MemoryError:
            raise
        except Exception:  # a fault in the dates step loses the dates, not the page (`published: not stated on the page`)
            dates = []
        text = to_json(got, dates)
    except MemoryError:  # the memory cap of `_cap_memory` was reached: the parent reports a memory limit
        return MEMORY_EXIT
    sys.stdout.write(text)
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], guard=True))
