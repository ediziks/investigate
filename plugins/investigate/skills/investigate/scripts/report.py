"""report: a short, privacy-safe report for the maintainer of the investigate plugin, built from local facts only.

Usage:
  python3 report.py [--dir DIR]... [--since DAYS] [--with-sites]

  --dir DIR      a folder of the page reader with its index.tsv (repeatable; default: pages in the current folder)
  --since DAYS   count only page reads of the last DAYS days
  --with-sites   add the site names (host only) of reads that did not go through, in a block the user can trim

It prints the whole report and saves it to investigate-report.md in the current folder. It sends nothing: no network
request, no browser. The link it prints opens a pre-filled issue on GitHub, which the user submits (or not) themselves.
Never in the report: addresses, site names (unless --with-sites), file paths, the user name, question or answer text.
Standard library only; runs on Python 3.9 and newer.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPORT_REPO = "ediziks/investigate"  # set at publish time to "owner/name"; without a slash there is no link
MAX_LINK = 6000  # MEASURED 2026-12-10 against the public repo, not logged in: 6,000 characters accepted, 7,000 and 8,000 gave HTTP 500, 9,000 gave 414; a longer report goes in the saved file instead
TEMPLATE = "report.yml"
TITLE = "Report from /investigate"
OUT_FILE = "investigate-report.md"
TOOLS = ("curl", "pdftotext", "gh", "yt-dlp", "mcporter")
FIRST_LINE = ("Nothing has been sent. A GitHub issue is public: read this report before you submit it, "
              "and delete anything you do not want to share.")

_SAFE_NAME = re.compile(r"^[a-z0-9_-]{1,24}$")
_SAFE_VERSION = re.compile(r"[0-9]+\.[0-9]+[0-9A-Za-z.+-]{0,30}")
_HOST = re.compile(r"^[a-z][a-z0-9+.-]*://([^/?#\s]*)", re.I)
_SAFE_HOST = re.compile(r"^[a-z0-9.-]{1,253}$")


# ---- Local facts

def plugin_version() -> str:
    """`version` from the plugin's `.claude-plugin/plugin.json`, found by walking up from this script; "unknown" if absent."""
    for folder in Path(__file__).resolve().parents:
        manifest = folder / ".claude-plugin" / "plugin.json"
        if manifest.is_file():
            try:
                value = str(json.loads(manifest.read_text(encoding="utf-8")).get("version", ""))
            except (OSError, ValueError, AttributeError):
                return "unknown"
            found = _SAFE_VERSION.fullmatch(value)
            return found.group(0) if found else "unknown"
    return "unknown"


def claude_version() -> str:
    """The version number `claude --version` prints (2 s at most); "unknown" when the command is missing or fails."""
    if not shutil.which("claude"):
        return "not found"
    try:
        out = subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=2).stdout
    except Exception:
        return "unknown"
    found = _SAFE_VERSION.search(out or "")
    return found.group(0) if found else "unknown"


def os_name() -> str:
    system = platform.system() or "unknown"
    if system == "Darwin":
        mac = platform.mac_ver()[0]
        return f"macOS {mac}" if mac else "macOS"
    if system == "Linux":
        try:
            info = platform.freedesktop_os_release()  # Python 3.10+
            return f"Linux ({info.get('ID', 'unknown')} {info.get('VERSION_ID', '')})".replace(" )", ")")
        except (AttributeError, OSError):
            return "Linux"
    return f"{system} {platform.release()}".strip()


def newest_python3(path: str | None = None) -> str | None:
    """The highest python3.N on PATH with N of 9 or more that runs (the first on PATH of the same N), as the reader's
    interpreter guard finds it (read_url.py): no fixed list of releases, and a pyenv shim of a version not selected
    (it exits 127) is skipped."""
    found = []
    for i, folder in enumerate((os.environ.get("PATH", "") if path is None else path).split(os.pathsep)):
        try:
            names = os.listdir(folder or ".")
        except OSError:
            continue
        for name in names:
            m = re.match(r"python3\.([0-9]+)$", name)
            full = os.path.join(folder or ".", name)
            if m and int(m.group(1)) >= 9 and os.path.isfile(full) and os.access(full, os.X_OK):
                found.append((-int(m.group(1)), i, os.path.abspath(full)))
    for _, _, full in sorted(found):
        try:
            if subprocess.call([full, "-c", "import sys; sys.exit(sys.version_info < (3, 9))"], stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20) == 0:
                return full
        except Exception:
            continue
    return None


def has_reader_python() -> bool:
    if sys.version_info >= (3, 9):
        return True
    return newest_python3() is not None


def tools_line() -> str:
    found = [("python3.9+", has_reader_python())] + [(name, bool(shutil.which(name))) for name in TOOLS]
    return ", ".join(f"{name} {'yes' if ok else 'no'}" for name, ok in found)


# ---- The reader's index (pagesave.py): url, main file, route, published, fetched (YYYY-MM-DDTHH:MMZ), status, sha, full file

def route_class(route: str) -> str:
    """The route of a row without any address in it: direct fetch, reading service (<name>), archive copy, saved file."""
    if route in ("direct fetch", "saved file"):
        return route
    if route.startswith("ARCHIVE COPY"):
        return "archive copy"
    for head in ("reading service", "other route"):
        if route.startswith(head):
            name = route[len(head):].strip().strip("()")
            return f"{head} ({name})" if _SAFE_NAME.match(name) else head
    return "unknown route"


def outcome_class(status: str) -> str:
    """The outcome of a row without any address in it (a move keeps no target)."""
    status = status.strip()
    warning = status.endswith(" with a warning")
    if warning:
        status = status[: -len(" with a warning")].strip()
    if status == "ok":
        base = "ok"
    elif status == "ok (copy)":
        base = "ok (archive copy)"
    elif status.startswith("ok, moved"):
        base = "ok, moved"
    elif status.startswith("NOT CHECKED"):
        return "not read: " + failure_class(status)
    else:
        base = "unknown outcome"
    return base + (" with a warning" if warning else "")


def failure_class(status: str) -> str:
    """Why a read failed, as one fixed word group taken from the reader's own status line (never its addresses)."""
    low = status.lower()
    for words, name in ((("wall:",), "wall (bot check, login or consent)"), (("timed out", "timeout"), "timeout"),
                        (("http 4", "http 5", "refus"), "refused by the site"), (("no capture",), "no archive copy"),
                        (("not installed",), "a tool is missing"), (("empty body", "empty shell"), "empty page")):
        if any(w in low for w in words):
            return name
    return "other"


def host_of(url: str) -> str:
    """The host of an address (no user, port, path or query), or "" when it has none or looks odd."""
    found = _HOST.match(url.strip())
    if not found:
        return ""
    host = found.group(1).rsplit("@", 1)[-1].split(":", 1)[0].lower().strip(".")
    return host if _SAFE_HOST.match(host) else ""


def count_rows(dirs: list, since_days, today: str = "") -> dict:
    """Counts of the index rows in `dirs` by (route, outcome); with `since_days`, only rows fetched in that many days."""
    counts: dict = {}
    sites: set = set()
    result = {"counts": counts, "sites": sites, "folders": 0, "unreadable": 0, "undated": 0, "older": 0}
    start = None
    if since_days is not None:
        day = datetime.date.fromisoformat(today) if today else datetime.datetime.now(datetime.timezone.utc).date()
        start = day - datetime.timedelta(days=since_days)
    for folder in dirs:
        try:
            text = (Path(folder) / "index.tsv").read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        result["folders"] += 1
        for line in text.splitlines():
            if not line.strip():
                continue
            fields = line.split("\t")
            if len(fields) < 6:
                result["unreadable"] += 1
                continue
            if start is not None:
                try:
                    when = datetime.datetime.strptime(fields[4].strip(), "%Y-%m-%dT%H:%MZ").date()
                except ValueError:
                    result["undated"] += 1
                    continue
                if when < start:
                    result["older"] += 1
                    continue
            route, outcome = route_class(fields[2].strip()), outcome_class(fields[5])
            counts[(route, outcome)] = counts.get((route, outcome), 0) + 1
            if route == "archive copy" or outcome.endswith("with a warning") or outcome.startswith("not read"):
                host = host_of(fields[0])
                if host:
                    sites.add(host)
    return result


# ---- The report and the link

def build_report(args: argparse.Namespace, rows: dict) -> str:
    lines = ["## Environment", "",
             f"- investigate plugin: {plugin_version()}",
             f"- Claude Code: {claude_version()}",
             f"- OS: {os_name()} ({platform.machine() or 'unknown'})",
             f"- Python: {platform.python_version()}",
             f"- Tools present: {tools_line()}",
             "", "## Page reads (the reader's local index)", ""]
    period = f"the last {args.since} days" if args.since is not None else "all dates"
    if rows["folders"] == 0:
        lines.append(f"- no index found in the {len(args.dir)} folder(s) given")
    else:
        lines.append(f"- index folders read: {rows['folders']} of {len(args.dir)}; period: {period}")
        if rows["counts"]:
            lines += ["", "| route | outcome | reads |", "|---|---|---|"]
            for (route, outcome), n in sorted(rows["counts"].items()):
                lines.append(f"| {route} | {outcome} | {n} |")
            lines.append("")
        else:
            lines.append("- no page reads in this period")
        for key, words in (("unreadable", "rows the report could not read"), ("undated", "rows without a date, left out"),
                           ("older", "older rows, left out")):
            if rows[key]:
                lines.append(f"- {words}: {rows[key]}")
    lines.append("- a read that failed shows as 'not read' with its reason; reads by an older reader version left no row for failures")
    if args.with_sites:
        lines += ["", "## Sites (added with --with-sites; delete any line you do not want to share)",
                  "Hosts only, of reads that failed, that fell back to an archive copy, or that had a warning.", ""]
        lines += [f"- {host}" for host in sorted(rows["sites"])] or ["- none"]
    return "\n".join(lines) + "\n"


def _quote(text: str) -> str:
    """Percent-encoding of a query value (UTF-8; letters, digits and `-._~` kept)."""
    keep = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~"
    return "".join(chr(b) if b in keep else f"%{b:02X}" for b in text.encode("utf-8"))


def issue_link(body: str) -> tuple:
    """The link to a pre-filled issue form, and whether the body fitted (under MAX_LINK); the body is left out otherwise."""
    base = f"https://github.com/{REPORT_REPO}/issues/new?template={TEMPLATE}&title={_quote(TITLE)}"
    full = f"{base}&environment={_quote(body)}"
    return (full, True) if len(full) <= MAX_LINK else (base, False)


def _since(value: str) -> int:
    try:
        days = int(value)
    except ValueError:
        days = -1
    if days < 1:
        raise argparse.ArgumentTypeError("DAYS must be a whole number of 1 or more")
    return days


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="report.py", description="A privacy-safe report for the plugin's maintainer. "
                                     "Sends nothing.")
    parser.add_argument("--dir", action="append", help="a page-reader folder with index.tsv (repeatable; default: pages)")
    parser.add_argument("--since", type=_since, metavar="DAYS", help="count only reads of the last DAYS days")
    parser.add_argument("--with-sites", action="store_true", help="add the hosts of reads that did not go through")
    args = parser.parse_args(argv)
    args.dir = args.dir or ["pages"]
    body = build_report(args, count_rows(args.dir, args.since))
    out = [FIRST_LINE, "", body]
    try:
        Path(OUT_FILE).write_text(FIRST_LINE + "\n\n" + body, encoding="utf-8")
        saved = f"Saved as {OUT_FILE} in the current folder."
    except OSError as e:
        saved = f"Could not save {OUT_FILE} ({e.strerror or type(e).__name__})."
    if "/" not in REPORT_REPO:
        out.append("The report address is not set in this build, so there is no link. " + saved)
    else:
        link, fitted = issue_link(body)
        note = "" if fitted else (f" The report is too long for the link: paste the text of {OUT_FILE} into the "
                                  "Environment field.")
        out.append("To file it, open this link; you submit the issue yourself, and it is public:" + note)
        out.append(link)
        out.append(saved)
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):  # UTF-8 output, also on Windows
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
    sys.exit(main(sys.argv[1:]))
