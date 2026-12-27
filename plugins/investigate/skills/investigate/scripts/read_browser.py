"""read_browser: read one page with a plain headless browser, once: the fallback after a bot check (SKILL.md step 3).

Usage:
  python3 read_browser.py URL [--find WORDS] [--context N] [--max-chars N] [--dir DIR] [--max-seconds N]
  python3 read_browser.py --status    say whether the browser is set up (exit 0) or not (exit 1)

The browser is used only when the user set it up with the separate command browser_setup.py (run on the user's yes in
/investigate:investigate setup): one folder (INVESTIGATE_BROWSER_HOME, by default investigate/browser in the user's
cache folder) with a Python environment holding Playwright and Chromium's headless shell, and nothing outside it;
deleting the folder undoes it. Without it a read prints `NOT CHECKED: browser not set up; /investigate:investigate setup
installs it`. A folder that is not the user's own, or that group or others can write, is refused the same way.

A read loads the page once in a plain headless Chromium: a fresh context (no cookies kept between reads, no downloads,
no service workers), the browser's own user agent and fingerprint, no stealth plugin, no click, no solver, no second
try. It waits for the page to settle within the time budget (a watchdog ends the browser at the deadline), takes the
rendered HTML (over 15 MB it fails as the reader's body cap does), and puts it through every check of read_url.py (bot
check, captcha, login, consent, paywall, empty or error page). Any wall is NOT CHECKED with the wall named.

A private or local address (loopback, RFC 1918, link-local and the cloud metadata address, unique-local IPv6, and the
IPv4-mapped, NAT64 and 6to4 forms of those) is never loaded: not as the URL, not as a redirect hop, not as a
sub-resource, worker or web socket of the page. Every request of the browser goes through a filtering guard on
127.0.0.1 that resolves each host once, refuses those addresses and connects to the checked address itself. Any refusal
is `NOT CHECKED: browser: refused: private or local address`.

A read page is printed and saved as read_url.py prints and saves it (see python3 read_url.py --help for the lines), with
the route line `route: browser (plain headless, one try)`. The text counts as read only when the status line is plain
`status: ok`.

Exit codes as read_url.py: 0 a read page; 2 NOT CHECKED or an internal error; 1 a usage error (one line) or, with
--status, not set up.
"""

from __future__ import annotations

# ---- interpreter guard (kept identical in read_url.py, read_service.py, first_reply.py and thread.py; a test compares them)
# The modules below need Python 3.9 (pyproject: requires-python >= 3.9), the version of macOS's own /usr/bin/python3. This
# block must itself run on an old interpreter: plain syntax only. It hands the same arguments to a newer interpreter
# found by name on PATH, once (the environment marker stops a loop), or prints the command's status form and exits 2.
import sys

if sys.version_info < (3, 9):
    import os
    import re

    import subprocess

    # The highest python3.N on PATH with N of 9 or more that runs (a new release needs no edit here; a pyenv shim of a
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
                if _m and int(_m.group(1)) >= 9 and os.path.isfile(_path) and os.access(_path, os.X_OK):
                    _found.append((-int(_m.group(1)), _i, os.path.abspath(_path)))
        for _minor, _i, _path in sorted(_found):
            try:
                _runs = subprocess.call([_path, "-c", "import sys; sys.exit(sys.version_info < (3, 9))"],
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
    print("NOT CHECKED: not fetched: this command needs Python 3.9 or newer; this interpreter is %d.%d (%s)"
          % (sys.version_info[0], sys.version_info[1], sys.executable))
    sys.exit(2)
# ---- end of the interpreter guard

import base64
import contextlib
import dataclasses
import hmac
import io
import ipaddress
import os
import re
import secrets
import select
import signal
import socket
import subprocess
import threading
import time
import types
import urllib.parse
from pathlib import Path
from typing import Callable

import pagelib
import read_url

WINDOWS = sys.platform == "win32"
HOME_ENV = "INVESTIGATE_BROWSER_HOME"  # the setup folder, when the user wants it elsewhere
_REEXEC_ENV = "INVESTIGATE_BROWSER_REEXEC"  # set when the command handed itself to the folder's Python: no second hand-over
READY = "ready"  # the stamp browser_setup.py writes last (Playwright's and Chromium's versions): the folder is complete
VENV_PYTHON = Path("Scripts", "python.exe") if WINDOWS else Path("bin", "python")
NOT_SET_UP = "browser not set up; /investigate:investigate setup installs it"
SETUP_COMMAND = "browser_setup.py"
ROUTE = read_url.BROWSER
_READ_NOTE = "read through a plain headless browser, one try"
# A page that keeps the network busy (polling, ads) never goes quiet: it is read as it stands after this long. The least
# time a route needs (`pagelib._MIN_ROUTE_SECONDS`), no number of its own.
_SETTLE_SECONDS = pagelib._MIN_ROUTE_SECONDS
# The rendered HTML is taken only up to the reader's body cap (`pagelib._MAX_BODY`, counted here in characters, then in
# bytes by `pagelib._bounded`); a longer page fails as a longer body does.
_MAX_HTML_CHARS = pagelib._MAX_BODY
REFUSED = "refused: private or local address"
NO_SOCKET_GUARD = "browser without web socket routing"  # an older Playwright: fail closed
# The private-address test (`pagelib.private_url(url, resolve)`), looked up at call time (tests put a check without DNS here).
private = pagelib.private_url
_UNCHECKED_SCHEMES = frozenset({"data", "blob", "about"})  # no network: never a request to an address
_NETWORK_SCHEMES = frozenset({"http", "https", "ws", "wss"})
_DROPPED_HEADERS = frozenset({"content-type", "content-encoding", "content-length", "transfer-encoding"})
# Chromium sends every request, loopback included, to the guard (`<-loopback>` drops its built-in bypass of localhost),
# and no WebRTC UDP that would go around it.
BROWSER_ARGS = ("--proxy-bypass-list=<-loopback>", "--force-webrtc-ip-handling-policy=disable_non_proxied_udp")


# ---- The setup folder


def home_folder(env: dict[str, str] | None = None) -> Path:
    """The setup folder: `HOME_ENV` when set, else investigate/browser in the user's cache folder (LOCALAPPDATA on
    Windows, XDG_CACHE_HOME or ~/.cache elsewhere)."""
    env = os.environ if env is None else env
    if env.get(HOME_ENV):
        return Path(env[HOME_ENV]).expanduser()
    if WINDOWS:
        base = Path(env["LOCALAPPDATA"]) if env.get("LOCALAPPDATA") else Path.home() / "AppData" / "Local"
    else:
        base = Path(env["XDG_CACHE_HOME"]) if env.get("XDG_CACHE_HOME") else Path.home() / ".cache"
    return base / "investigate" / "browser"


def _venv_python(home: Path) -> Path:
    return home / "venv" / (Path("Scripts", "python.exe") if WINDOWS else Path("bin", "python"))


def _browsers(home: Path) -> Path:
    return home / "browsers"


def is_set_up(home: Path) -> bool:
    """True when browser_setup.py finished in `home`: its stamp and the environment's Python are there."""
    return (home / READY).is_file() and _venv_python(home).is_file()


def unsafe_folder(home: Path) -> str:
    """Why the folder `home` (with its venv and the venv's program folder) must not be used, or empty: a part that is not
    owned by this user, or that group or others can write (another user could put code there that this command runs).
    POSIX only: Windows has no such owner and mode bits, so nothing is checked there. A part not there yet is fine."""
    if not hasattr(os, "getuid"):
        return ""
    uid = os.getuid()
    for part in (home, home / "venv", _venv_python(home).parent):
        try:
            st = os.stat(part)
        except FileNotFoundError:
            continue
        except OSError:
            return f"{part} cannot be read"
        if st.st_uid != uid:
            return f"{part} is not owned by this user"
        if st.st_mode & 0o022:
            return f"{part} is writable by group or others"
    return ""


def status(home: Path, write: Callable[[str], object]) -> int:
    """`--status`: 0 and `set up: ...` when set up and safe, else 1 and `not set up: ...` (or `not safe: ...`)."""
    if why := unsafe_folder(home):
        write(f"not safe: {why}; /investigate:investigate setup installs it again\n")
        return 1
    if is_set_up(home):
        try:
            stamp = (home / READY).read_text(encoding="utf-8").strip()
        except OSError:
            stamp = ""
        write(f"set up: {home}" + (f" ({stamp})" if stamp else "") + "\n")
        return 0
    write(f"not set up: {home}; /investigate:investigate setup installs it\n")
    return 1


# ---- The address guard
#
# A local guard, not a proxy in the skill's "no proxies" sense: it runs on 127.0.0.1 for one load, changes nothing about
# who asks (requests leave from this machine as the browser sent them, the TLS inside a tunnel is the browser's own) and
# only refuses addresses. It is there because a request route in the browser sees only the first request of a redirect
# chain (Chromium follows a 3xx itself) and the browser resolves names itself (a name can answer a public address to a
# check and a private one a moment later). The guard resolves each host once, checks those addresses and connects to the
# checked address itself, so every hop, sub-resource, worker and web socket is checked against what is really reached.
# It takes one request per connection (a second request on a kept-alive connection would skip the check) and only from
# the browser of this load: a random secret per load, sent by Chromium as proxy credentials; anything else gets 407.

_HEAD_MAX = 64 * 1024  # bytes of a request head the guard reads at most (the browser's heads are a few KB)
_DENY = b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"
_BAD = b"HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"
_AUTH = (b"HTTP/1.1 407 Proxy Authentication Required\r\nProxy-Authenticate: Basic realm=\"investigate\"\r\n"
         b"Content-Length: 0\r\nConnection: close\r\n\r\n")
_HOP_HEADERS = (b"proxy-connection:", b"proxy-authorization:", b"connection:", b"keep-alive:")


def _host_port(target: str) -> tuple[str, int] | None:
    """`host:port` or `[v6]:port` of a CONNECT line; None when malformed."""
    if target.startswith("["):
        host, sep, port = target[1:].partition("]:")
    else:
        host, sep, port = target.rpartition(":")
    if not sep or not host or not port.isdigit() or not 0 < int(port) < 65536:
        return None
    return host, int(port)


class GuardProxy:
    """The address guard for one load (see the section note): a forward proxy on 127.0.0.1 that takes CONNECT (https and
    wss, tunnelled to the checked address, so TLS still checks the host name) and absolute-form plain http (sent on to
    the checked address with the path alone and `Connection: close`, or `Upgrade` for a web socket; one request per
    connection, the reply's head made `Connection: close`). Only a request with this guard's credentials (`username`,
    a random `password` per guard; `playwright_proxy` gives them to the browser) is taken, any other gets 407. Each host is
    resolved once (`resolve`, `pagelib.resolve_host` by default) and every later request to it uses those addresses; a
    host with no address, or any address `check(url, resolve)` (by default `private`) calls private, is refused with 403
    and noted in `refused`. `close` stops it and every connection it holds."""

    def __init__(self, check: Callable[..., bool] | None = None, resolve: Callable[[str], list[str]] | None = None,
                 timeout: float = pagelib._DIRECT_TIMEOUT) -> None:
        self._check, self._resolve, self.timeout = check, resolve or pagelib.resolve_host, timeout
        self.refused: list[str] = []
        self.addresses: dict[str, list[str]] = {}
        self.resolves = 0
        self.username, self.password = "investigate", secrets.token_urlsafe(24)
        self._token = b"basic " + base64.b64encode(f"{self.username}:{self.password}".encode())
        self._lock = threading.Lock()
        self._open: set[socket.socket] = set()
        self._closed = False
        self._server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server.bind(("127.0.0.1", 0))
        self._server.listen(128)
        self.port = self._server.getsockname()[1]
        threading.Thread(target=self._accept, daemon=True, name="browser-guard").start()

    @property
    def server(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    @property
    def playwright_proxy(self) -> dict[str, str]:
        """The browser's proxy setting: this guard, with this load's credentials."""
        return {"server": self.server, "username": self.username, "password": self.password}

    def _authorized(self, lines: list[bytes]) -> bool:
        for h in lines[1:]:
            name, _, value = h.partition(b":")
            if name.strip().lower() == b"proxy-authorization":
                given = value.strip()
                return hmac.compare_digest(given[:6].lower() + given[6:], self._token)
        return False

    def address(self, host: str, port: int) -> str | None:
        """The checked address to connect to for `host`, or None (refused, and noted)."""
        host = host.lower()
        with self._lock:
            if host not in self.addresses:
                try:
                    ips = [str(ipaddress.ip_address(host))]
                except ValueError:
                    self.resolves += 1
                    ips = list(dict.fromkeys(self._resolve(host)))
                self.addresses[host] = ips
            ips = self.addresses[host]
        shown = f"[{host}]" if ":" in host else host
        try:
            check = self._check or private
            bad = not ips or bool(check(f"http://{shown}:{port}/", lambda _host: list(ips)))
        except Exception:
            bad = True  # fail closed
        if not ips:  # the name does not resolve (a tracker blocked by the network's DNS): nothing to connect to, and not a
            return None  # private address, so the page itself is not refused for it
        if bad:
            with self._lock:
                self.refused.append(f"{shown}:{port}")
            return None
        return ips[0]

    def _accept(self) -> None:
        while not self._closed:
            try:
                conn, _ = self._server.accept()
            except OSError:
                return
            threading.Thread(target=self._serve, args=(conn,), daemon=True, name="browser-guard-conn").start()

    def _track(self, s: socket.socket) -> socket.socket:
        with self._lock:
            self._open.add(s)
            if self._closed:
                s.close()
        return s

    def _serve(self, conn: socket.socket) -> None:
        upstream = None
        try:
            self._track(conn)
            conn.settimeout(self.timeout)
            head, rest = b"", b""
            while b"\r\n\r\n" not in head:
                data = conn.recv(65536)
                if not data or len(head) + len(data) > _HEAD_MAX:
                    return
                head += data
            head, rest = head.split(b"\r\n\r\n", 1)
            lines = head.split(b"\r\n")
            parts = lines[0].decode("latin-1").split(" ")
            if len(parts) != 3:
                conn.sendall(_BAD)
                return
            method, target, version = parts
            if not self._authorized(lines):
                conn.sendall(_AUTH)
                return
            if method.upper() == "CONNECT":
                hp = _host_port(target)
                if hp is None:
                    conn.sendall(_BAD)
                    return
                ip = self.address(*hp)
                if ip is None:
                    conn.sendall(_DENY)
                    return
                upstream = self._track(socket.create_connection((ip, hp[1]), timeout=self.timeout))
                conn.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
                if rest:
                    upstream.sendall(rest)
            else:
                u = urllib.parse.urlsplit(target)
                try:
                    port = u.port or 80
                except ValueError:
                    port = 0
                if u.scheme.lower() != "http" or not u.hostname or not port:
                    conn.sendall(_BAD)
                    return
                ip = self.address(u.hostname, port)
                if ip is None:
                    conn.sendall(_DENY)
                    return
                path = urllib.parse.urlunsplit(("", "", u.path or "/", u.query, ""))
                headers = [h for h in lines[1:] if h and not h.lower().startswith(_HOP_HEADERS)]
                upgrade = any(h.lower().startswith(b"upgrade:") for h in headers)
                if any(h.lower().startswith(b"transfer-encoding:") for h in headers):
                    conn.sendall(_BAD)  # a body of unknown length: where this request ends is not known
                    return
                length = 0
                for h in headers:
                    if h.lower().startswith(b"content-length:"):
                        length = int(h.split(b":", 1)[1].strip())
                if length < 0:
                    conn.sendall(_BAD)
                    return
                headers.append(b"Connection: Upgrade" if upgrade else b"Connection: close")
                upstream = self._track(socket.create_connection((ip, port), timeout=self.timeout))
                body, rest = rest[:length], b""  # bytes past this request's body (a next request) are dropped
                upstream.sendall(f"{method} {path} {version}".encode("latin-1") + b"\r\n" + b"\r\n".join(headers)
                                 + b"\r\n\r\n" + body)
                while len(body) < length:
                    data = conn.recv(min(65536, length - len(body)))
                    if not data:
                        return
                    body += data
                    upstream.sendall(data)
                if not self._reply_head(conn, upstream, upgrade):
                    self._pipe_down(conn, upstream)  # one request per connection: nothing more from the browser
                    return
            self._pipe(conn, upstream)
        except Exception:
            pass  # a broken connection ends only itself
        finally:
            for s in (conn, upstream):
                if s is not None:
                    with self._lock:
                        self._open.discard(s)
                    try:
                        s.close()
                    except OSError:
                        pass

    def _reply_head(self, conn: socket.socket, upstream: socket.socket, upgrade: bool) -> bool:
        """Pass the reply's head to the browser with `Connection: close` (no keep-alive); True only for a web socket's
        101 (its connection then carries the socket both ways)."""
        head = b""
        while b"\r\n\r\n" not in head:
            data = upstream.recv(65536)
            if not data or len(head) + len(data) > _HEAD_MAX:
                raise OSError("no reply head")
            head += data
        head, rest = head.split(b"\r\n\r\n", 1)
        lines = head.split(b"\r\n")
        if upgrade and lines[0].split(b" ")[1:2] == [b"101"]:
            conn.sendall(head + b"\r\n\r\n" + rest)
            return True
        kept = [h for h in lines[1:] if not h.lower().startswith(_HOP_HEADERS)]
        conn.sendall(b"\r\n".join([lines[0], *kept, b"Connection: close"]) + b"\r\n\r\n" + rest)
        return False

    def _pipe_down(self, conn: socket.socket, upstream: socket.socket) -> None:
        """The rest of the reply, server to browser only, until the server ends it."""
        while not self._closed:
            ready, _, _ = select.select([upstream], [], [], self.timeout)
            if not ready:
                return
            data = upstream.recv(65536)
            if not data:
                return
            conn.sendall(data)

    def _pipe(self, a: socket.socket, b: socket.socket) -> None:
        while not self._closed:
            ready, _, _ = select.select([a, b], [], [], self.timeout)
            if not ready:
                return
            for s in ready:
                data = s.recv(65536)
                if not data:
                    return
                (b if s is a else a).sendall(data)

    def close(self) -> None:
        with self._lock:
            self._closed = True
            held = list(self._open)
        for s in [self._server, *held]:
            try:
                s.close()
            except OSError:
                pass


# ---- One load


def _timed_out(e: BaseException) -> bool:
    """True for Playwright's TimeoutError (known by its name: playwright is not imported here) or Python's own."""
    return isinstance(e, (TimeoutError, socket.timeout)) or type(e).__name__ == "TimeoutError"


_DRIVERS: list[int] = []  # process ids of the Playwright drivers this process started (the browser runs under them)


def _descendants(pid: int) -> list[int]:
    """The processes below `pid`, from `ps` (POSIX); empty when it cannot be read."""
    try:
        out = subprocess.run(["ps", "-A", "-o", "pid=,ppid="], capture_output=True, text=True, timeout=5,
                             env={"PATH": read_url._CHILD_PATH}).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    children: dict[int, list[int]] = {}
    for line in out.splitlines():
        try:
            child, parent = (int(n) for n in line.split())
        except ValueError:
            continue
        children.setdefault(parent, []).append(child)
    found, todo = [], [pid]
    while todo:
        for child in children.get(todo.pop(), []):
            found.append(child)
            todo.append(child)
    return found


def kill_browser() -> None:
    """The watchdog's action: kill the Playwright driver and the browser under it. POSIX: every process below this one
    (SIGKILL). Windows: the driver's process tree (`taskkill /T /F`, read_url's `_kill_tree`)."""
    if WINDOWS:
        for pid in list(_DRIVERS):
            read_url._kill_tree(types.SimpleNamespace(pid=pid, kill=lambda: None))
        return
    sigkill = getattr(signal, "SIGKILL", None)
    if sigkill is None:
        return
    for pid in reversed(_descendants(os.getpid())):
        try:
            os.kill(pid, sigkill)
        except OSError:
            pass


def playwright_browser(seconds: float, proxy: dict[str, str] | None = None) -> contextlib.AbstractContextManager:
    """The real launcher: Playwright's Chromium in headless mode (its headless shell), sending every request through the
    address guard `proxy` (`GuardProxy.playwright_proxy`: its address and this load's credentials; `BROWSER_ARGS`); no
    other option of ours."""
    @contextlib.contextmanager
    def browser():
        import logging
        from playwright.sync_api import sync_playwright
        logging.getLogger("asyncio").setLevel(logging.CRITICAL)  # no "Future exception" noise after the watchdog
        p = sync_playwright().start()
        try:
            transport = getattr(getattr(getattr(p, "_impl_obj", None), "_connection", None), "_transport", None)
            pid = getattr(getattr(transport, "_proc", None), "pid", None)
            if isinstance(pid, int):
                _DRIVERS.append(pid)
            options = {"proxy": dict(proxy)} if proxy else {}
            b = p.chromium.launch(headless=True, timeout=max(1, int(seconds * 1000)), args=list(BROWSER_ARGS), **options)
            try:
                yield b
            finally:
                b.close()
        finally:
            p.stop()
    return browser()


Launcher = Callable[..., contextlib.AbstractContextManager]  # (seconds, proxy setting) -> a context manager giving a browser


def load(url: str, launcher: Launcher, timeout: float, clock: Callable[[], float] = time.monotonic,
         kill: Callable[[], None] | None = None, guard: GuardProxy | None = None) -> pagelib.Fetched:
    """Load `url` once within `timeout` seconds, every request through the address guard (`GuardProxy`, or `guard`):
    a fresh context (no downloads, no service workers), one page, `goto` until the load event, a wait for the network to
    go quiet (at most `_SETTLE_SECONDS`; a page that never does is read as it stands), the rendered HTML up to
    `_MAX_HTML_CHARS`. Inside the browser a request route and a web socket route abort what the check refuses too (a
    Playwright without web socket routing fails closed), and after the load the whole redirect chain of the main
    document, every request the context saw and the final address are checked again. Any refusal makes the load
    `REFUSED`. A watchdog kills the browser (`kill`, `kill_browser` by default) when the time is up; every call gets the
    time left. The reply is a `pagelib.Fetched` of route `browser`: the main document's status and headers (its content
    type and encoding replaced: the body is the rendered HTML, UTF-8; any route header a server sent dropped), and the
    address the page ended on in `pagelib.FINAL_URL`. A timeout is the status `timeout`; any other failure
    `browser error`, never the browser's message. Never raises."""
    deadline = clock() + timeout
    blocked: list[str] = []
    seen: list[str] = []
    verdicts: dict[tuple[str, str], bool] = {}

    def refused(u: str) -> bool:
        try:
            scheme = urllib.parse.urlsplit(u).scheme.lower()
        except ValueError:
            return True
        if scheme in _UNCHECKED_SCHEMES:
            return False
        if scheme not in _NETWORK_SCHEMES:
            return True
        key = (scheme, pagelib.url_host(u))
        if key not in verdicts:
            verdicts[key] = bool(private(u))
        return verdicts[key]

    def route_guard(route: object) -> None:
        try:
            bad = refused(route.request.url)
        except Exception:
            bad = True  # fail closed
        try:
            if bad:
                blocked.append("request")
                route.abort("blockedbyclient")
            else:
                route.continue_()
        except Exception:
            pass  # the page or the browser is gone

    def socket_guard(ws: object) -> None:
        try:
            bad = refused(ws.url)
        except Exception:
            bad = True
        try:
            if bad:
                blocked.append("web socket")
                ws.close()
            else:
                ws.connect_to_server()
        except Exception:
            pass

    def on_request(request: object) -> None:
        try:
            seen.append(str(request.url))
        except Exception:
            blocked.append("unreadable request")

    def ms() -> int:
        return max(1, int((deadline - clock()) * 1000))

    fired = threading.Event()

    def watchdog() -> None:
        fired.set()
        try:
            (kill or kill_browser)()
        except Exception:
            pass

    proxy, timer = guard, None
    response, html, final, too_long, no_socket_guard = None, "", "", False, False
    try:
        if proxy is None:
            proxy = GuardProxy(timeout=timeout)
        timer = threading.Timer(timeout, watchdog)
        timer.daemon = True
        timer.start()
        with launcher(timeout, proxy.playwright_proxy) as browser:
            context = browser.new_context(service_workers="block", accept_downloads=False)
            try:
                if not hasattr(context, "route_web_socket"):
                    no_socket_guard = True
                else:
                    context.on("request", on_request)
                    context.route("**/*", route_guard)
                    context.route_web_socket(re.compile(".*"), socket_guard)
                    context.set_default_timeout(ms())
                    context.set_default_navigation_timeout(ms())
                    page = context.new_page()
                    response = page.goto(url, wait_until="load", timeout=ms())
                    try:
                        page.wait_for_load_state("networkidle", timeout=min(ms(), int(_SETTLE_SECONDS * 1000)))
                    except Exception as e:
                        if not _timed_out(e):
                            raise
                    size = page.evaluate("() => document.documentElement ? document.documentElement.outerHTML.length : 0")
                    if isinstance(size, int) and size > _MAX_HTML_CHARS:
                        too_long = True
                        html = page.evaluate(f"() => document.documentElement.outerHTML.slice(0, {_MAX_HTML_CHARS + 1})")
                    else:
                        html = page.content()
                    final = page.url
                    chain, request = [], getattr(response, "request", None) if response is not None else None
                    while request is not None and len(chain) <= len(seen) + 1:
                        chain.append(str(request.url))
                        request = getattr(request, "redirected_from", None)
                    if any(refused(u) for u in [*chain, *seen, final] if u):
                        blocked.append("after the load")
            finally:
                try:
                    context.close()
                except Exception:
                    pass
    except Exception as e:
        failure = "timeout" if fired.is_set() or _timed_out(e) else "browser error"
        if blocked or (proxy is not None and proxy.refused):
            failure = REFUSED
        return pagelib.Fetched(url, 0, {}, b"", ROUTE, failure)
    finally:
        if timer is not None:
            timer.cancel()
        if guard is None and proxy is not None:
            proxy.close()
    if blocked or proxy.refused:
        return pagelib.Fetched(url, 0, {}, b"", ROUTE, REFUSED)
    if no_socket_guard:
        return pagelib.Fetched(url, 0, {}, b"", ROUTE, NO_SOCKET_GUARD)
    if fired.is_set():
        return pagelib.Fetched(url, 0, {}, b"", ROUTE, "timeout")
    if response is None:
        return pagelib.Fetched(url, 0, {}, b"", ROUTE, "no reply")
    try:
        sent = {str(k).lower(): str(v) for k, v in (response.headers or {}).items()}
        status = int(response.status)
    except Exception:
        return pagelib.Fetched(url, 0, {}, b"", ROUTE, "browser error")
    headers = {k: v for k, v in sent.items() if k not in _DROPPED_HEADERS and k not in pagelib._ROUTE_HEADERS}
    headers["content-type"] = "text/html; charset=utf-8"
    if isinstance(final, str) and final:
        headers[pagelib.FINAL_URL] = final
    raw = html.encode("utf-8", "replace") if isinstance(html, str) else b""
    if too_long and len(raw) <= pagelib._MAX_BODY:
        raw += b" " * (pagelib._MAX_BODY + 1 - len(raw))  # cut by characters: still marked as over the cap below
    return pagelib._bounded(url, status, headers, raw, ROUTE)


def read_browser(url: str, convert: pagelib.Converter, time_left: Callable[[], float], launcher: Launcher,
                 clock: Callable[[], float] = time.monotonic) -> pagelib.Read:
    """Read `url` by one browser load (`load`), with every check a route's reply gets in the reader (`pagelib._attempt`:
    the class, the conversion, `judge_result` with the wall, emptiness and error-page checks, a final address on an error
    page). A failed check is the read's status, with no other route and no second load. An accepted reading that ended on
    another address gets the warning of `pagelib._redirected`. The time budget works as in `pagelib.read_service`: with
    less than a route's minimum left nothing is loaded; else the load gets the direct fetch's limit or what is left. A URL
    whose host is or resolves to a private or local address (`private`) is never loaded, and a load that reached for one
    is refused: both `REFUSED`."""
    try:
        if private(url):
            return pagelib.Read(url, url, "none", "", pagelib.Verdict(False, REFUSED), None, tried=[(ROUTE, REFUSED)])
    except Exception:
        return pagelib.Read(url, url, "none", "", pagelib.Verdict(False, REFUSED), None, tried=[(ROUTE, REFUSED)])
    try:
        left = float(time_left())
    except Exception:  # a broken clock: fail closed, load nothing
        left = 0.0
    if not left >= pagelib._MIN_ROUTE_SECONDS:
        return pagelib.Read(url, url, "none", "", pagelib.Verdict(False, pagelib.SKIPPED), None, tried=[(ROUTE, pagelib.SKIPPED)])
    timeout = min(pagelib._DIRECT_TIMEOUT, left)

    def route(u: str, timeout: float = timeout) -> pagelib.Fetched:
        return load(u, launcher, timeout, clock)

    got, klass, converted, verdict = pagelib._attempt(ROUTE, url, {ROUTE: route}, (), convert, timeout)
    if got is not None and got.error == REFUSED:
        verdict = pagelib.Verdict(False, REFUSED)
    if got is not None and got.status in pagelib._REFUSAL_WALL_STATUSES:
        # The site's own 403 or 429 to the browser: judged as the reader judges it on the direct fetch, so a block page
        # behind it is the wall it is (`pagelib._refusal_wall`, fail closed), a blank one a plain refusal.
        try:
            verdict = pagelib.judge_result(dataclasses.replace(got, route="direct"), converted)
        except Exception:
            verdict = pagelib.Verdict(False, pagelib._UNCHECKED)
    if got is None or not verdict.ok:
        return pagelib.Read(url, url, "none", klass, verdict, None, tried=[(ROUTE, verdict.status)], fetched=got)
    verdict = pagelib._redirected(url, pagelib._headers(got).get(pagelib.FINAL_URL, ""), verdict)
    return pagelib.Read(url, got.url, ROUTE, klass, verdict, converted, notes=pagelib._warned(verdict, [_READ_NOTE]), fetched=got)


# ---- The command


def _in_folder_python(home: Path) -> bool:
    """True when this process runs on the setup folder's Python."""
    try:
        return Path(sys.prefix).resolve() == (home / "venv").resolve()
    except OSError:
        return False


def main(argv: list[str], out: io.TextIOBase | None = None, launcher: Launcher | None = None, home: Path | None = None,
         **kw: object) -> int:
    """Run the command. `launcher` (a fake browser in tests) and `home` (the setup folder) are for tests; `kw` goes to
    `read_url.main` (`now`, `env`, `convert`, `clock`, `handle_signals`, `sweep_dir`). Without a `launcher` the folder's
    Playwright is used, and only when the folder is set up and safe (`unsafe_folder`). Setup is its own command,
    browser_setup.py, kept out of the skill's pre-approved tools."""
    write = out.write if out is not None else (lambda text: sys.stdout.write(text))
    home = home if home is not None else home_folder()
    if any(a in ("-h", "--help") for a in argv):
        write(__doc__.strip() + "\n")
        return 0
    if argv == ["--status"]:
        return status(home, write)
    for arg in argv:
        if arg.startswith("--setup"):
            write(f"usage error: setup is its own command, python3 {SETUP_COMMAND}, run on the user's yes in "
                  "/investigate:investigate setup (see read_browser.py --help)\n")
            return 1
        if arg.startswith(("--serv", "--fil", "--no-a", "--status")):
            write(f"usage error: read_browser.py reads one URL; {arg.split('=', 1)[0]} is not taken here (see read_browser.py --help)\n")
            return 1
    try:
        args = read_url._parse(argv)
    except read_url._Usage:
        args = None  # read_url.main prints the usage error, naming this command
    if args is not None and not args.help and launcher is None:
        why = unsafe_folder(home)
        try:
            ready = not why and is_set_up(home)
            if ready:
                os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(_browsers(home))
                import playwright.sync_api  # noqa: F401  (only to know it is there)
        except ImportError:
            ready = False
        if not ready:
            text = f"browser folder not safe ({why}); /investigate:investigate setup installs it again" if why else NOT_SET_UP
            write("\n".join([read_url._field("url", read_url._safe(args.url)), read_url._field("NOT CHECKED", read_url._safe(text))]) + "\n")
            return 2
        launcher = playwright_browser
    reader = lambda url, convert, time_left: read_browser(url, convert, time_left, launcher)  # noqa: E731
    return read_url.main(argv, out=out, reader=reader, entry="read_browser.py", **kw)


def _command(argv: list[str]) -> int:
    """The command line: a read on a set-up, safe folder runs on the folder's Python (where Playwright is), handed over
    once."""
    home = home_folder()
    reading = not any(a.startswith(("-h", "--help", "--setup", "--status")) for a in argv)
    if reading and not unsafe_folder(home) and is_set_up(home) and not _in_folder_python(home) and not os.environ.get(_REEXEC_ENV):
        py = str(_venv_python(home))
        env = {**os.environ, _REEXEC_ENV: "1", "PLAYWRIGHT_BROWSERS_PATH": str(_browsers(home))}
        args = [py, os.path.abspath(__file__)] + argv
        try:
            if not WINDOWS and hasattr(os, "execve"):
                os.execve(py, args, env)
            return subprocess.call(args, env=env)
        except OSError:
            pass  # the folder's Python does not run: the read says the browser is not set up
    return main(argv, home=home, handle_signals=True, sweep_dir=read_url._temp_root())


if __name__ == "__main__":
    read_url.utf8_stdio()
    sys.exit(_command(sys.argv[1:]))
