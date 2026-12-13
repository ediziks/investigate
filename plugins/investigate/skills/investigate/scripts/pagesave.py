"""Saved copies of a read page, and saved browser files read back for `read_url.py --file`.

Sections:
  - Saving       `save` (and `save_text`, for any reading named by its address, route and copy date): the main text and the full copy as `<key>.txt` and `<key>.full.txt` in the pages folder, one row
                 in its `index.tsv`, and the same in a mirror folder when one is set (`INVESTIGATE_PAGES_MIRROR`)
  - Saved files  `read_file`: a page the user saved from a browser (`.html`, `.mhtml`, `.webarchive`, `.pdf`, `.txt`),
                 read through the same conversion, failure rule and output as a fetched page, with no network at all

Standard library only, plus the reader's own modules. Every file name is built from a hex key, never from page content, so
nothing is written outside the pages folder and the mirror folder.
"""

from __future__ import annotations

import email
import email.policy
import hashlib
import os
import plistlib
import re
import secrets
import stat
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable

import pagelib

# ---- Saving

INDEX = "index.tsv"
_FIELD_BREAKS = re.compile(r"[\x00\t\r\n\v\f\x1c-\x1e\x85\u2028\u2029]")  # what would break a row of the index: replaced by a space


@dataclass
class Saved:
    """Where the two copies went: `main_path` and `full_path` (None when the pages folder could not be written, and then
    `error` says why in words of the system, never a path), `sha256` of the full copy as written (UTF-8), and the `key`
    that names both files."""

    key: str
    main_path: Path | None
    full_path: Path | None
    sha256: str
    error: str = ""


def key_of(url: str, route: str, copy_date: str) -> str:
    """The file key of a reading: 12 hex characters of `sha1(url + "\\n" + route + "\\n" + copy_date)`, so a copy and the
    live page (or two routes) never share files, and a second read of the same page by the same route replaces its files."""
    return hashlib.sha1(f"{url}\n{route}\n{copy_date}".encode("utf-8", "surrogatepass")).hexdigest()[:12]


def _field(text: str) -> str:
    return _FIELD_BREAKS.sub(" ", text)


def _write_atomic(path: Path, data: bytes) -> None:
    """Write `data` to `path` through a temp file in the same folder and a rename, so a reader never sees half a file. The
    temp file is created like any new file (the user's default permissions) and removed when the write fails."""
    tmp = path.with_name(f".{path.name}.{secrets.token_hex(6)}.tmp")
    try:
        with open(tmp, "xb") as out:
            out.write(data)
        os.replace(tmp, path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def _append(path: Path, data: bytes) -> None:
    """Append `data` to `path` in one write call (`O_APPEND`), so rows of two readers never interleave."""
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o666)
    try:
        view = memoryview(data)
        while view:
            view = view[os.write(fd, view):]
    finally:
        os.close(fd)


def _save_in(folder: Path, key: str, main: bytes, full: bytes, row: bytes) -> tuple[Path, Path]:
    """Write the full copy, then the main text, then append the row in `folder` (created when missing), so a row never
    names a missing file; raises OSError on a failure, after removing the copies this call wrote."""
    folder.mkdir(parents=True, exist_ok=True)
    main_path, full_path = folder / f"{key}.txt", folder / f"{key}.full.txt"
    written: list[Path] = []
    try:
        for path, data in ((full_path, full), (main_path, main)):
            _write_atomic(path, data)
            written.append(path)
        _append(folder / INDEX, row)
    except BaseException:
        for path in written:
            path.unlink(missing_ok=True)
        raise
    return main_path, full_path


def _same_folder(a: Path, b: Path) -> bool:
    try:
        return a.resolve() == b.resolve()
    except (OSError, RuntimeError):
        return False


def save(read: pagelib.Read, dir_: Path, fetched_at: str, mirror: Path | None, *, route_text: str, published: str,
         status: str, main: str, full: str) -> Saved:
    """Save the reading `read`: `main` and `full` (the texts as the command prints and searches them) as `<key>.txt` and
    `<key>.full.txt` in `dir_`, and one row in `dir_/index.tsv` (no header): url, main file name, `route_text`,
    `published`, `fetched_at`, `status`, the first 12 hex of the full copy's sha256, full file name. Tabs and line breaks
    inside a field become spaces. When `mirror` is given (and is not `dir_`), the same files and row go there too; a
    failure there is ignored. A failure in `dir_` is returned in `error` (the system's words, never a path)."""
    return save_text(read.url, read.route, read.copy_date, dir_, fetched_at, mirror, route_text=route_text,
                     published=published, status=status, main=main, full=full)


def save_text(url: str, route: str, copy_date: str, dir_: Path, fetched_at: str, mirror: Path | None, *,
              route_text: str, published: str, status: str, main: str, full: str) -> Saved:
    """`save` for any reading named by its `url`, `route` and `copy_date` (the file key: `key_of`), such as a thread:
    the same two files, the same index row and the same mirror rule."""
    key = key_of(url, route, copy_date)
    main_bytes, full_bytes = main.encode("utf-8", "replace"), full.encode("utf-8", "replace")
    digest = hashlib.sha256(full_bytes).hexdigest()
    fields = [url, f"{key}.txt", route_text, published, fetched_at, status, digest[:12], f"{key}.full.txt"]
    row = ("\t".join(_field(f) for f in fields) + "\n").encode("utf-8", "replace")
    try:
        main_path, full_path = _save_in(dir_, key, main_bytes, full_bytes, row)
        saved = Saved(key, main_path, full_path, digest)
    except OSError as e:
        saved = Saved(key, None, None, digest, e.strerror or type(e).__name__)
    if mirror is not None and not _same_folder(mirror, dir_):
        try:
            _save_in(mirror, key, main_bytes, full_bytes, row)
        except OSError:
            pass
    return saved


def save_failure(url: str, dir_: Path, fetched_at: str, *, route_text: str, status: str) -> bool:
    """One row in `dir_/index.tsv` for a read that gave no page, so failures can be counted; no file, no mirror. False
    when the row could not be written (the caller goes on as before)."""
    # The row contract, the same 8 columns as `save_text`: url, main file, route text, published, fetched, status,
    # sha256[:12], full file. Here main file, published, sha256 and full file are empty: EMPTY FILE COLUMNS MEAN "NOT
    # READ", and a reader that looks for a saved copy must skip such a row. The status is the NOT CHECKED line as printed.
    fields = [url, "", route_text, "", fetched_at, status, "", ""]
    row = ("\t".join(_field(f) for f in fields) + "\n").encode("utf-8", "replace")
    try:
        dir_.mkdir(parents=True, exist_ok=True)
        _append(dir_ / INDEX, row)
    except (OSError, ValueError):
        return False
    return True


# ---- Saved files
#
# The hand-off study (H4, section B3): Chrome and Edge save a page as one MHTML file (multipart/related; the page is the
# first text/html part, quoted-printable or base64, in its own charset), Safari as a web archive (a binary property list:
# `WebMainResource` holds the page's bytes, its type, text encoding and URL), and every browser as plain HTML. The page's
# class comes from its content as `pagelib.page_class` decides it; the extension only gives the content type a hint.

MAX_FILE_BYTES = 100 * 1024 * 1024  # GUESS: a saved file with its images; the page inside is held to the 15 MB of a reply
_CHUNK = 1024 * 1024  # bytes read at once from a saved file, the time budget looked at between two reads
_HINTS = {".html": "text/html", ".htm": "text/html", ".xhtml": "text/html", ".pdf": "application/pdf",
          ".txt": "text/plain", ".md": "text/plain"}
_MULTIPART = re.compile(rb"^content-type:\s*multipart/related", re.I | re.M)
_NO_SPACE = re.compile(r"\S+")
FILE_ROUTE = "file"  # the route name of a saved file's reading (its own file key; the route line says `saved file`)


def _failed(reason: str) -> pagelib.Fetched:
    return pagelib.Fetched("", 0, {}, b"", "direct", reason)


def _page_url(value: object) -> str:
    """A URL the saved file names for its page, kept only when it is a plain http(s) address without spaces."""
    url = str(value or "").strip()
    return url if _NO_SPACE.fullmatch(url) and pagelib._plain_url(url) else ""


def _mhtml(raw: bytes) -> pagelib.Fetched:
    """The first text/html part of an MHTML file, decoded from its transfer encoding, with its charset as the reply's."""
    try:
        message = email.message_from_bytes(raw, policy=email.policy.compat32)
        for part in message.walk():
            if part.get_content_type() == "text/html":
                body = part.get_payload(decode=True) or b""
                charset = part.get_content_charset() or ""
                url = _page_url(part.get("Content-Location")) or _page_url(message.get("Snapshot-Content-Location"))
                headers = {"content-type": "text/html" + (f"; charset={charset}" if charset else "")}
                return pagelib.Fetched(url, 200, headers, body, "direct")
    except Exception:  # a broken MIME structure of any kind: the file is not readable as MHTML
        return _failed("MHTML file not readable")
    return _failed("no page in the MHTML file")


def _webarchive(raw: bytes) -> pagelib.Fetched:
    """The main resource of a Safari web archive: its bytes, its MIME type and text encoding as the content type."""
    try:
        main = plistlib.loads(raw)["WebMainResource"]
        body = main["WebResourceData"]
        if not isinstance(body, bytes):
            raise TypeError("data")
    except Exception:  # not a property list, or not a web archive's
        return _failed("web archive not readable")
    mime = main.get("WebResourceMIMEType") if isinstance(main.get("WebResourceMIMEType"), str) else ""
    encoding = main.get("WebResourceTextEncodingName") if isinstance(main.get("WebResourceTextEncodingName"), str) else ""
    ctype = (mime or "") + (f"; charset={encoding}" if mime and encoding else "")
    return pagelib.Fetched(_page_url(main.get("WebResourceURL")), 200, {"content-type": ctype} if ctype else {}, body, "direct")


def _read_regular(path: Path, time_left: Callable[[], float] | None) -> bytes | str:
    """The bytes of `path`, or the reason it is not read. Only a regular file is read, as the opened handle says (a FIFO, a
    device such as /dev/zero or a terminal, a folder: refused; opened without blocking, so a FIFO cannot hold the open),
    at most `MAX_FILE_BYTES` plus one byte, in chunks of `_CHUNK` bytes while the time budget `time_left` lasts."""
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOCTTY", 0) | getattr(os, "O_BINARY", 0))
    try:
        regular = stat.S_ISREG(os.fstat(fd).st_mode)
    except OSError:
        os.close(fd)
        raise
    if not regular:
        os.close(fd)
        return "saved file is not a regular file"
    with os.fdopen(fd, "rb", buffering=0) as handle:
        chunks, size = [], 0
        while size <= MAX_FILE_BYTES:
            try:
                left = float(time_left()) if time_left is not None else 1.0
            except Exception:  # a broken clock: nothing more is read
                left = 0.0
            if not left > 0:
                return "saved file not read: time budget used"
            chunk = handle.read(min(_CHUNK, MAX_FILE_BYTES + 1 - size))
            if not chunk:
                break
            chunks.append(chunk)
            size += len(chunk)
    if size > MAX_FILE_BYTES:
        return f"saved file over {MAX_FILE_BYTES // (1024 * 1024)} MB"
    return b"".join(chunks)


def saved_page(path: Path, time_left: Callable[[], float] | None = None) -> pagelib.Fetched:
    """The page in the saved file `path` as a reply of the page's own bytes (route `direct`, status 200, its URL when the
    file names one), or a failed reply with the reason. A web archive and an MHTML file are known by their content (or
    their extension); any other file is taken as it is, with the extension as a content-type hint. Only a regular file is
    read, within its size bound and the time budget (`_read_regular`)."""
    try:
        raw = _read_regular(path, time_left)
    except OSError as e:
        return _failed(f"saved file not readable ({e.strerror or type(e).__name__})")
    if isinstance(raw, str):
        return _failed(raw)
    suffix = path.suffix.lower()
    if raw.startswith(b"bplist00") or suffix == ".webarchive":
        got = _webarchive(raw)
    elif suffix in (".mhtml", ".mht") or _MULTIPART.search(raw[:4096]):
        got = _mhtml(raw)
    else:
        got = pagelib.Fetched("", 200, {"content-type": _HINTS[suffix]} if suffix in _HINTS else {}, raw, "direct")
    return pagelib._bounded(got.url, got.status, got.headers, got.raw, got.route) if not got.error else got


def read_file(path: Path, convert: pagelib.Converter,
              time_left: Callable[[], float] | None = None) -> tuple[pagelib.Read, str]:
    """Read the saved file `path` like a fetched page, with no network: the chain's direct slot gets the file's page and
    nothing else is called (no fallbacks, no copies). Returns the reading (route `FILE_ROUTE` when the page was read) and
    the URL to show (the page's own when the file names one, else `file: <file name>`). The file is read within the time
    budget `time_left` (None: no budget). The page's dates come with the conversion (the command reads them there)."""
    page = saved_page(path, time_left)
    table = pagelib.RouteTable({klass: ("direct", [], []) for klass in ("html", "pdf", "spreadsheet", "refused")})
    got = pagelib.read(page.url, {"direct": lambda url, **_: page}, table, use_copies=False, convert=convert)
    shown = page.url or f"file: {path.name}"
    if got.route == "direct":  # named by the address it shows, so its index row and file key are those of that address
        got = replace(got, url=shown, final_url=shown, route=FILE_ROUTE, tried=[])
    return got, shown
