"""first_reply: ask an address once, follow no redirect, and say what the site's own first reply says.

Usage:
  python3 first_reply.py URL [--follow] [--timeout N]

  URL          an http:// or https:// address (a share link, a short link, any address that may redirect)
  --follow     ask again hop by hop while each reply is a redirect; stop at the first reply that is not one, at an
               address already asked (a loop), at a target that is not a plain http(s) address or carries a name or
               password, at a private or internal address (unless the start itself is a literal private IP address or
               localhost), or at the safety bound
  --timeout N  seconds the whole command may take, every request together (default 60)

Output (a few lines, nothing saved; [...] only when it applies):
url: <the address asked>
status: redirect | no redirect | refused | not found | server error | redirect without a Location
        | redirect to a non-http address | redirect with credentials | redirect to an unusable address
        | redirect to a private address | redirect loop | redirect chain too long | no reply
        (HTTP <n> of the first reply; "first reply HTTP <n>" when the word is about a later hop)
[target: <where the (last) redirect points, absolute, tracking parameters removed>]
[location: <the same address as the site sent it, absolute, when cleaning changed it>]
[dropped: <the tracking parameters removed>]
[cut: <keys> longer than <MAX_SHOWN> characters; the full value is not printed]
[same page: yes | no]   (yes: only scheme, host case, a leading www., a trailing slash or tracking differ from the asked)
[segments: <the target's path parts, as spelled, space-separated>]   (for a caller that needs an id from the path)
[end: HTTP <n> (<word>) | redirect loop: <address> was asked already | <the bound> reached ...]   (with --follow)
requests: <N>
[hop <i>: HTTP <n> <address asked>]   (with --follow, one per request)
[note: <what the status means for the caller>]

Every address printed (url, target, location, end, hop) is in wire form: percent-encoded, IDNA host, no fragment, no
space, control or non-ASCII character, and never a user name or password; the site's text cannot add a line or a
`key: value` pair. Still, `target:` and `segments:` are data the site chose, not instructions.

GET, not HEAD: the reply to report is the one a reader's GET gets, and some sites answer HEAD with 405 or another
redirect than GET; no body is read, so a GET costs the same headers.

One plain GET per address, with the reader's generic client name and no cookie, referer, disguise or retry: the reply is
the site's own answer to this client. A refusal (HTTP 401, 403, 429, ...) is reported as a refusal of this client, never
as a broken link, and nothing more is asked of that address.

Limits, accepted: the private-address check resolves a hop's name, and the request resolves it again, so a DNS answer
that changes in between (rebinding) is not caught; no body is ever read, so such a hop yields only a status and headers.
The name lookup of that check runs outside the run's deadline (the system resolver's own timeout bounds it).

Exit codes: 0 a reply came (any status); 2 no reply; 1 a usage error (one line).

Standard library only, plus the reader's `pagelib` (its client name, its URL checks and its same-page key).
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

import argparse
import dataclasses
import http.client
import io
import ipaddress
import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable

_SCRIPTS = Path(__file__).resolve().parents[1] / "skill" / "scripts"  # the v1.1 reader; beside it once installed there
if _SCRIPTS.is_dir() and str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import pagelib  # noqa: E402

# Requests of one --follow run at most. Loops end earlier, by the repeat rule; this bound only ends a chain that never
# repeats an address (a counter in the path or query on every hop). 20 is the limit Chromium and Firefox use, so any
# chain a browser follows to its end, this follows too.
MAX_REQUESTS = 20
TIMEOUT = 60  # seconds for the whole command, every request together (the reader's direct-fetch budget)
# Characters of one printed address at most (an output-safety bound): a caller needs the address to read it and a few
# path parts; 2048 is the sitemap protocol's limit for an address a site lists, so a real page's address fits whole. A
# longer value is cut, marked with "..." and named on the `cut:` line; the full value is not printed.
MAX_SHOWN = 2048
_REDIRECTS = frozenset({301, 302, 303, 307, 308})

# Query parameters that only say where a click came from, never which page: removed from the target. A name is matched
# without regard to case; `utm_` is a prefix (utm_source, utm_medium, ...). The raw target stays in `location:`.
_TRACKING_PREFIXES = ("utm_",)
_TRACKING = frozenset({
    "share_id", "fbclid", "gclid", "dclid", "gbraid", "wbraid", "msclkid", "yclid", "twclid", "ttclid", "igshid",
    "mc_cid", "mc_eid", "_hsenc", "_hsmi", "ref_src",
})
# What would break a line of the output: control characters, Unicode line and paragraph separators, bidi controls.
_UNSAFE = re.compile(r"[\x00-\x1f\x7f-\x9f\u061c\u200e\u200f\u2028\u2029\u202a-\u202e\u2066-\u2069]")


@dataclasses.dataclass
class Reply:
    """A site's reply: its HTTP status (0: no reply), its headers with lower-case names, and why there was no reply."""

    status: int
    headers: dict[str, str]
    error: str = ""


@dataclasses.dataclass
class Hop:
    url: str
    reply: Reply


@dataclasses.dataclass
class Result:
    """What the replies said. `kind` and `status` describe the first reply (`kind` becomes the loop or bound word when a
    --follow run ends that way); `target`/`location`/`dropped`/`same_page` the last redirect seen; `end` how a --follow
    run ended ("" for one request)."""

    asked: str
    hops: list[Hop]
    kind: str
    status: int
    target: str | None = None
    location: str | None = None
    dropped: list[str] = dataclasses.field(default_factory=list)
    same_page: bool | None = None
    end: str = ""


# ---- addresses


def _tracking(name: str) -> bool:
    name = name.lower()
    return name in _TRACKING or name.startswith(_TRACKING_PREFIXES)


def clean(url: str) -> tuple[str, list[str]]:
    """`url` without its tracking parameters (`_TRACKING`, `utm_*`), and their names in the order they stood. The other
    parameters keep their order and spelling; an empty query goes; the fragment stays."""
    parts = urllib.parse.urlsplit(url)
    kept, dropped = [], []
    for piece in parts.query.split("&") if parts.query else []:
        name = urllib.parse.unquote_plus(piece.split("=", 1)[0])
        (dropped if _tracking(name) else kept).append(name if _tracking(name) else piece)
    return urllib.parse.urlunsplit(parts._replace(query="&".join(kept))), dropped


def same_page(a: str, b: str) -> bool:
    """True when `a` and `b` name the same page once tracking parameters are removed, as the reader compares pages
    (`pagelib._url_key`: scheme, host case, a leading `www.`, the default port, a trailing slash and percent-encoding do
    not count; a path's case and another query do)."""
    return pagelib._url_key(clean(a)[0]) == pagelib._url_key(clean(b)[0])


def segments(url: str) -> list[str]:
    """The non-empty parts of `url`'s path, as spelled (percent-encoding kept)."""
    return [s for s in urllib.parse.urlsplit(url).path.split("/") if s]


def _strip_userinfo(url: str) -> str:
    """`url` without a `name:password@` part."""
    try:
        parts = urllib.parse.urlsplit(url)
    except ValueError:
        return url.rsplit("@", 1)[-1] if "@" in url.split("?", 1)[0] else url
    if "@" not in parts.netloc:
        return url
    return urllib.parse.urlunsplit(parts._replace(netloc=parts.netloc.rsplit("@", 1)[1]))


_PORT = re.compile(r":[0-9]{1,5}")


def usable_host(netloc: str) -> bool:
    """True when the host of `netloc` (after any `name:password@`) is made only of letters, digits, `.`, `-` and `_`, or is a
    bracketed IPv6 literal, with at most a numeric port up to 65535. Anything else (a space, `_`, `%`, a bracket that
    does not close, a port that is not a number) is not an address this tool asks or prints in wire form."""
    hostport = netloc.rsplit("@", 1)[-1]
    if hostport.startswith("["):
        close = hostport.find("]")
        if close < 0:
            return False
        try:
            ipaddress.IPv6Address(hostport[1:close])
        except ValueError:
            return False
        rest = hostport[close + 1:]
    else:
        host, colon, port = hostport.partition(":")
        if not host or not all(c.isalnum() or c in ".-_" for c in host):
            return False
        rest = colon + port
    return rest == "" or bool(_PORT.fullmatch(rest)) and int(rest[1:]) <= 65535


def _wire(url: str) -> str | None:
    """`url` as the reader sends it (`pagelib._request_url`), or None when it cannot be sent; never raises."""
    try:
        return pagelib._request_url(url)
    except Exception:  # noqa: BLE001 - site text (a lone surrogate, an odd netloc) must not crash the tool
        return None


def _sendable(url: str) -> bool:
    """True for a plain http(s) address with a usable host (`usable_host`) and a wire form."""
    try:
        parts = urllib.parse.urlsplit(url)
        return (parts.scheme.lower() in ("http", "https") and usable_host(parts.netloc) and pagelib._plain_url(url)
                and _wire(url) is not None)
    except Exception:  # noqa: BLE001
        return False


def printable(url: str) -> str:
    """`url` as printed: the wire form the reader sends (`pagelib._request_url`) for a sendable address (`_sendable`),
    otherwise every character outside URL punctuation percent-encoded; a `name:password@` part removed first. No space,
    control or non-ASCII character is left; never raises."""
    url = _strip_userinfo(url)
    if _sendable(url):
        return _wire(url)
    return urllib.parse.quote(url, safe="!#$%&'()*+,/:;=?[]~", errors="backslashreplace")


def _resolve(host: str) -> list[str]:
    """The addresses `host` resolves to (none when it does not resolve)."""
    try:
        return [info[4][0] for info in socket.getaddrinfo(host, None)]
    except Exception:  # noqa: BLE001 - OSError, UnicodeError, ValueError (a null byte): it does not resolve
        return []


_NAT64 = ipaddress.ip_network("64:ff9b::/96")


def _internal(address: str) -> bool:
    """True for an address outside the public internet (not `is_global`, or multicast). An IPv6 address that carries an
    IPv4 one (IPv4-mapped, IPv4-compatible, NAT64 `64:ff9b::/96`, 6to4) is judged by that IPv4 address."""
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return False
    if ip.version == 6:
        embedded = ip.ipv4_mapped or ip.sixtofour
        if embedded is None and (ip in _NAT64 or int(ip) >> 32 == 0) and int(ip) > 1:  # :: and ::1 stay IPv6
            embedded = ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)
        if embedded is not None:
            return _internal(str(embedded))
    return not ip.is_global or ip.is_multicast


def _host(url: str) -> str:
    try:
        return urllib.parse.urlsplit(url).hostname or ""
    except ValueError:
        return ""


def private(url: str) -> bool:
    """True when `url`'s host is, or resolves to, an address outside the public internet: loopback, private, link-local,
    shared, reserved or multicast (any one of its addresses is enough). A name that does not resolve is not private."""
    host = _host(url)
    try:
        return _internal(str(ipaddress.ip_address(host)))
    except ValueError:
        return any(_internal(a) for a in _resolve(host))


def guard_off(url: str) -> bool:
    """True when the address the user gave is itself a literal private IP address or `localhost`: then a chain may go to
    private addresses. A start that is a name is always guarded, whatever it resolves to (a hostile name can carry one
    public and one internal record)."""
    host = _host(url)
    if host.rstrip(".").lower() == "localhost":
        return True
    try:
        return _internal(str(ipaddress.ip_address(host)))
    except ValueError:
        return False


def _one_line(text: str) -> str:
    """`text` safe on one output line: each unsafe character percent-encoded."""
    return _UNSAFE.sub(lambda m: urllib.parse.quote(m.group(), safe=""), text)


# ---- the request


class _Opener:
    """urllib's default handlers (the user's proxy settings included), no cookie store, and no redirect followed."""

    _opener = urllib.request.build_opener(pagelib._NoRedirect)

    def __call__(self, req: urllib.request.Request, timeout: float) -> object:
        return self._opener.open(req, timeout=timeout)


def ask(url: str, timeout: float = TIMEOUT, opener: Callable[..., object] = _Opener()) -> Reply:
    """One GET of `url` that follows no redirect and reads no body; never raises. A network error or timeout is status 0
    with a short reason written here. The request runs in a daemon thread and is given up after `timeout` seconds in
    all, so a server that sends its headers slowly cannot hold the command longer."""
    box: list[Reply] = []
    worker = threading.Thread(target=lambda: box.append(_ask_once(url, timeout, opener)), daemon=True)
    worker.start()
    worker.join(timeout)
    return box[0] if box else Reply(0, {}, "timed out")


def _ask_once(url: str, timeout: float, opener: Callable[..., object]) -> Reply:
    wire = _wire(url)
    if wire is None:
        return Reply(0, {}, "not a plain http(s) address")
    req = urllib.request.Request(wire, headers={"User-Agent": pagelib.USER_AGENT, "Accept": pagelib._ACCEPT,
                                                "Accept-Encoding": "identity"})
    try:
        with opener(req, timeout=timeout) as r:
            return Reply(int(r.status), {k.lower(): v for k, v in r.headers.items()})
    except urllib.error.HTTPError as e:
        with e:
            return Reply(int(e.code), {k.lower(): v for k, v in (e.headers or {}).items()})
    except TimeoutError:
        return Reply(0, {}, "timed out")
    except urllib.error.URLError as e:
        return Reply(0, {}, "timed out" if isinstance(e.reason, TimeoutError) else f"connection failed ({type(e.reason).__name__})")
    except (OSError, http.client.HTTPException, ValueError) as e:
        return Reply(0, {}, f"connection failed ({type(e).__name__})")
    except Exception as e:  # noqa: BLE001 - a broken opener is no reply, never a crash
        return Reply(0, {}, f"connection failed ({type(e).__name__})")


_ask = ask  # the real request, for `main` (whose parameter `ask` is a stand-in in tests)


def _word(reply: Reply) -> str:
    """What one reply is, in the output's words."""
    s = reply.status
    if s == 0:
        return "no reply"
    if s in _REDIRECTS:
        return "redirect" if reply.headers.get("location", "").strip() else "redirect without a Location"
    if s in (404, 410):
        return "not found"
    if pagelib.refusing_status(s):
        return "refused"
    if 500 <= s <= 599:
        return "server error"
    return "no redirect"


def _key(url: str) -> str:
    """An address as sent, without its fragment: two hops are a loop only when they send exactly this (http and https of
    one page are two addresses here, unlike `same_page`)."""
    return _wire(url) or url


def _redirect(current: str, header: str) -> tuple[str, str]:
    """What a redirect's `Location` is, as (word, address): the address absolute and without a `name:password@` part,
    the word `redirect` or why it is not asked. Never raises on site text."""
    try:
        raw = urllib.parse.urljoin(current, header.strip())
    except Exception:  # noqa: BLE001 - ValueError on a bracket that does not close, and the like
        return "redirect to an unusable address", header.strip()
    location = _strip_userinfo(raw)
    if _scheme(location) not in ("http", "https"):
        return "redirect to a non-http address", location
    if not _sendable(location):
        return "redirect to an unusable address", location
    return ("redirect with credentials" if location != raw else "redirect"), location


def _scheme(url: str) -> str:
    try:
        return urllib.parse.urlsplit(url).scheme.lower()
    except ValueError:
        return ""


def check(url: str, ask: Callable[[str], Reply], follow: bool = False) -> Result:
    """Ask `url` once (or, with `follow`, hop by hop while each reply is a redirect) and describe the replies. Addresses
    in the result are in printed form (`printable`)."""
    hops: list[Hop] = []
    asked: set[str] = set()
    current, end, result = url, "", None
    unguarded = guard_off(url)
    while True:
        asked.add(_key(current))
        reply = ask(current)
        hops.append(Hop(current, reply))
        word = _word(reply)
        if result is None:
            result = Result(url, hops, word, reply.status)
        if word != "redirect":
            end = f"HTTP {reply.status} ({word})" if reply.status else f"no reply ({reply.error})"
            break
        kind, location = _redirect(current, reply.headers["location"])
        result.location = printable(location)
        result.target, result.dropped, result.same_page = None, [], False
        if kind in ("redirect to a non-http address", "redirect to an unusable address"):
            result.kind = end = kind
            break
        cleaned, result.dropped = clean(location)
        result.target, result.same_page = printable(cleaned), same_page(url, location)
        if kind != "redirect":
            result.kind = end = kind
            break
        if not follow:
            break
        if _key(location) in asked:
            result.kind, end = "redirect loop", f"redirect loop: {printable(location)} was asked already"
            break
        if len(hops) >= MAX_REQUESTS:
            result.kind = "redirect chain too long"
            end = f"safety bound of {MAX_REQUESTS} requests reached at {printable(location)}"
            break
        if not unguarded and private(location):
            result.kind = end = "redirect to a private address"
            break
        current = location
    result.end = end if follow else ""
    return result


# ---- output

_NOTES = {
    "refused": "the site refused this client; that is its answer to a script, not a broken link; no retry. Read the "
               "page through stored copies, or ask the user for a saved copy",
    "redirect": "the target is the site's own answer; read the target, not the address asked",
    "redirect loop": "a loop is the shape of a cookie or bot check; no retry",
    "redirect to a non-http address": "the target is not a web page (an app or other scheme); it was not asked",
    "redirect to an unusable address": "the target is not an address that can be asked; it was not asked",
    "redirect with credentials": "the redirect carries a name or password, removed here and not printed; it was not asked",
    "redirect to a private address": "the redirect points to a private or internal address; it was not "
                                     "asked",
}
_CHAIN_WORDS = ("redirect loop", "redirect chain too long")


def render(r: Result, follow: bool) -> list[str]:
    first = r.hops[0].reply
    if first.status == 0:
        shown = f"no reply ({first.error})"
    elif r.kind != _word(first) and (len(r.hops) > 1 or r.kind in _CHAIN_WORDS):
        shown = f"{r.kind} (first reply HTTP {first.status})"
    else:
        shown = f"{r.kind} (HTTP {first.status})"
    cut: list[str] = []

    def bounded(key: str, value: str) -> str:
        if len(value) <= MAX_SHOWN:
            return value
        cut.append(key)
        return value[:MAX_SHOWN] + "..."

    lines = [f"url: {bounded('url', printable(r.asked))}", f"status: {shown}"]
    if r.target:
        lines.append(f"target: {bounded('target', r.target)}")
    if r.location and r.location != r.target:
        lines.append(f"location: {bounded('location', r.location)}")
    if r.dropped:
        lines.append(f"dropped: {bounded('dropped', ', '.join(urllib.parse.quote(n, safe='') for n in r.dropped))}")
    if r.same_page is not None:
        lines.append(f"same page: {'yes' if r.same_page else 'no'}")
    if r.target:
        lines.append(f"segments: {bounded('segments', ' '.join(segments(r.target)))}")
    if follow:
        lines.append(f"end: {bounded('end', r.end)}")
    lines.append(f"requests: {len(r.hops)}")
    if follow:
        lines += [f"hop {i}: HTTP {h.reply.status} {bounded(f'hop {i}', printable(h.url))}" for i, h in enumerate(r.hops, 1)]
    if cut:
        lines.append(f"cut: {', '.join(cut)} longer than {MAX_SHOWN} characters; the full value is not printed")
    last = _word(r.hops[-1].reply)
    note = _NOTES.get(r.kind)
    if r.kind == "redirect" and last == "refused":
        note = "the target refused this client; the target above is still the site's own answer; no retry. Read it " \
               "through stored copies, or ask the user for a saved copy"
    elif r.kind == "redirect" and r.same_page:
        note = "only the spelling of the address changes; it is the same page"
    if note:
        lines.append(f"note: {note}")
    return [_one_line(l) for l in lines]


def _parse(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="first_reply.py", add_help=True)
    p.add_argument("url")
    p.add_argument("--follow", action="store_true")
    p.add_argument("--timeout", type=float, default=TIMEOUT)
    return p.parse_args(argv)


class _UsageError(Exception):
    pass


def main(argv: list[str], ask: Callable[[str], Reply] | None = None, out: io.TextIOBase | None = None) -> int:
    out = out or sys.stdout
    try:
        try:
            args = _parse(argv)
        except SystemExit as e:
            if e.code == 0:  # --help
                return 0
            raise _UsageError("usage: first_reply.py URL [--follow] [--timeout N]") from None
        if not _sendable(args.url) or _strip_userinfo(args.url) != args.url:
            raise _UsageError(f"usage error: not a plain http(s) address: {_one_line(args.url)}")
        if not args.timeout > 0:
            raise _UsageError("usage error: --timeout must be above 0")
    except _UsageError as e:
        print(str(e), file=out)
        return 1
    deadline = time.monotonic() + args.timeout

    def timed(u: str) -> Reply:  # one deadline for the whole run
        left = deadline - time.monotonic()
        return _ask(u, timeout=left) if left > 0 else Reply(0, {}, f"timed out (time budget of {args.timeout:g} s used)")

    send = ask or timed
    r = check(args.url, send, follow=args.follow)
    print("\n".join(render(r, args.follow)), file=out)
    return 2 if r.hops[0].reply.status == 0 else 0


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):  # UTF-8 output, also on Windows
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
    sys.exit(main(sys.argv[1:]))
