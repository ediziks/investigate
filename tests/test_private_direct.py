"""The plain reader's own fetch (`pagelib.direct` through `pagelib._open`) never reaches a private or local address: not at
the start, not at any redirect hop, and not when a name that was public at the check resolves elsewhere at the connect
(the connection goes to the address that was checked). The refusal ends the read: no reading service or archive is asked
to fetch such an address from outside. Local test servers are reached through the `local_server_ok` fixture (127.0.0.1
only)."""
from __future__ import annotations

import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import re

import pytest

import pagelib

REFUSED = pagelib.PRIVATE_ADDRESS
PAGE = b"<html><head><title>A page</title></head><body><h1>A page</h1><p>" + b"Plain words of a real page. " * 30 + b"</p></body></html>"
PUBLIC_IP = "93.184.215.14"


def never(name):
    def route(url, **kw):
        raise AssertionError(f"{name} was called for a private address")
    return route


ROUTES_AFTER = {"parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"), "archive": never("archive")}


@pytest.fixture
def no_connect(monkeypatch):
    """Fails the test when the fetch opens any connection."""
    def refuse(*a, **kw):
        raise AssertionError("a connection was opened")
    monkeypatch.setattr(socket, "create_connection", refuse)


@pytest.fixture
def no_proxy(monkeypatch):
    for name in ("http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("no_proxy", "*")


@pytest.mark.parametrize("url", [
    "http://127.0.0.1/admin", "http://127.0.0.1:8080/", "https://10.0.0.5/", "http://172.16.0.1/", "http://192.168.1.1/",
    "http://169.254.169.254/latest/meta-data/", "http://100.64.0.1/", "http://0.0.0.0/", "http://[::1]/", "http://[fd00::1]/",
    "http://[fe80::1]/", "http://[::ffff:127.0.0.1]/", "http://[::ffff:169.254.169.254]/", "http://[64:ff9b::7f00:1]/",
    "http://[2002:7f00:1::]/", "http://[::127.0.0.1]/", "http://[::ffff:0:7f00:1]/", "http://[::ffff:0:a9fe:a9fe]/",
    "http://localhost/", "http://LOCALHOST./x", "http://app.localhost:3000/",
])
def test_a_private_or_local_start_address_is_refused_before_any_connection(url, no_connect, no_proxy):
    got = pagelib.direct(url)
    assert (got.status, got.error, got.raw) == (0, REFUSED, b"")


@pytest.mark.parametrize("host", ["2130706433", "0x7f000001", "017700000001", "127.1", "0177.0.0.1"])
def test_numeric_ipv4_forms_reach_only_the_address_the_system_reads_them_as(host, monkeypatch, no_proxy):
    """Systems read these forms differently (macOS reads `0177.0.0.1` as 177.0.0.1, Linux as 127.0.0.1): the check uses
    the system's own reading, and the connection goes to that very address, so a form read as loopback is refused and a
    form read as a public address is connected to as that public address, never as loopback."""
    read = pagelib.resolve_host(host)
    if not read:
        pytest.skip(f"the resolver here does not read {host}")
    tried = []

    def record(address, *a, **kw):
        tried.append(address[0])
        raise OSError("no network in this test")
    monkeypatch.setattr(socket, "create_connection", record)
    got = pagelib.direct(f"http://{host}/")
    if any(pagelib.internal_address(a) for a in read):
        assert got.error == REFUSED and tried == []
    else:
        assert tried and set(tried) <= set(read) and not any(pagelib.internal_address(a) for a in tried)


def test_a_public_looking_name_that_resolves_to_loopback_is_refused(monkeypatch, no_connect, no_proxy):
    monkeypatch.setattr(pagelib, "resolve_host", lambda host: ["127.0.0.1"] if host == "intranet.example.com" else [PUBLIC_IP])
    assert pagelib.direct("https://intranet.example.com/wiki").error == REFUSED


def test_a_name_with_one_private_address_among_public_ones_is_refused(monkeypatch, no_connect, no_proxy):
    monkeypatch.setattr(pagelib, "resolve_host", lambda host: [PUBLIC_IP, "10.1.2.3"])
    assert pagelib.direct("https://mixed.example.com/").error == REFUSED


def test_a_name_that_rebinds_to_loopback_after_the_check_is_refused_at_the_connect(monkeypatch, no_connect, no_proxy):
    answers = iter([[PUBLIC_IP], ["127.0.0.1"]])  # public at the check, loopback at the connect (DNS rebinding)
    monkeypatch.setattr(pagelib, "resolve_host", lambda host: next(answers, ["127.0.0.1"]))
    assert pagelib.direct("http://rebind.example.com/").error == REFUSED


def test_the_read_ends_at_the_refusal_without_services_or_archives(monkeypatch, no_connect, no_proxy):
    got = pagelib.read("http://169.254.169.254/latest/meta-data/", {"direct": pagelib.direct, **ROUTES_AFTER})
    assert got.route == "none" and not got.verdict.ok and got.verdict.status == REFUSED
    assert got.tried == [("direct", REFUSED)]


def test_the_command_says_not_checked_with_the_refusal(tmp_path, no_connect, no_proxy):
    import io

    import read_url
    out = io.StringIO()
    code = read_url.main(["http://127.0.0.1:9/x", "--dir", str(tmp_path)], routes={"direct": pagelib.direct, **ROUTES_AFTER},
                         convert=pagelib._convert, env={}, out=out)
    assert code == 2 and "NOT CHECKED: direct: refused: private or local address" in out.getvalue()


def test_a_redirect_hop_to_loopback_is_refused_by_the_handler():
    import io
    import urllib.request
    targets = ["http://127.0.0.1/admin", "http://[::1]/", "http://169.254.169.254/latest"]
    if pagelib.resolve_host("2130706433"):  # an integer host resolves on macOS and Linux; Windows does not resolve it
        targets.append("http://2130706433/")
    for target in targets:
        with pytest.raises(pagelib._BadRedirect) as caught:
            pagelib._SafeRedirect().http_error_302(urllib.request.Request("http://example.org/a"), io.BytesIO(), 302, "Found",
                                                   {"location": target})
        assert caught.value.reason == REFUSED


class _Handler(BaseHTTPRequestHandler):
    seen: list[tuple[str, str]] = []
    target = ""

    def log_message(self, *a):
        pass

    def do_GET(self):
        _Handler.seen.append((self.path, self.headers.get("Host", "")))
        if self.path == "/hop":
            self.send_response(302)
            self.send_header("Location", _Handler.target)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(PAGE)))
        self.end_headers()
        self.wfile.write(PAGE)


@pytest.fixture
def server(no_proxy, local_server_ok):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    _Handler.seen = []
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()
    thread.join()


def test_the_test_server_itself_is_read(server):
    got = pagelib.direct(f"http://127.0.0.1:{server}/page")
    assert got.status == 200 and got.raw == PAGE


@pytest.mark.parametrize("target", ["http://127.0.0.2:{port}/page", "http://[::1]:{port}/page", "http://10.0.0.1/",
                                    "http://169.254.169.254/latest/meta-data/", "http://internal.example.com:{port}/page"])
def test_a_local_server_that_redirects_to_a_private_address_is_refused_at_the_hop(server, monkeypatch, target):
    real = pagelib.resolve_host
    monkeypatch.setattr(pagelib, "resolve_host", lambda host: ["10.9.8.7"] if host == "internal.example.com" else real(host))
    _Handler.target = target.format(port=server)
    got = pagelib.direct(f"http://127.0.0.1:{server}/hop")
    assert (got.status, got.error) == (0, REFUSED)
    assert [path for path, _ in _Handler.seen] == ["/hop"]  # the private target was never asked


def test_the_connection_goes_to_the_checked_address_with_the_name_as_host(server, monkeypatch):
    monkeypatch.setattr(pagelib, "resolve_host", lambda host: ["127.0.0.1"] if host == "pinned.example.com" else [])
    got = pagelib.direct(f"http://pinned.example.com:{server}/page")
    assert got.status == 200 and got.raw == PAGE
    assert _Handler.seen == [("/page", f"pinned.example.com:{server}")]


def test_an_siit_address_is_judged_by_its_ipv4():
    assert pagelib.internal_address("::ffff:0:7f00:1") and pagelib.internal_address("::ffff:0:a00:1")
    assert not pagelib.internal_address("::ffff:0:808:808")


def test_a_name_that_does_not_resolve_here_is_not_connected_to(monkeypatch, no_connect, no_proxy):
    """Fail closed: a name the local resolver does not know (a split-DNS intranet name) is never handed to anything else
    (no proxy is used), so nothing is fetched."""
    monkeypatch.setattr(pagelib, "resolve_host", lambda host: [])
    got = pagelib.direct("https://wiki.corp.example.com/")
    assert got.status == 0 and got.error.startswith("network error") and got.raw == b""


def test_no_environment_or_system_proxy_is_used(server, monkeypatch):
    """The reader builds its openers with an empty proxy table: a proxy in the environment (or in the system settings,
    which urllib also reads on macOS and Windows) is not used. The proxy here is a closed port: through it the fetch would
    fail."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        closed = s.getsockname()[1]
    for name in ("http_proxy", "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
        monkeypatch.setenv(name, f"http://127.0.0.1:{closed}")
    monkeypatch.delenv("no_proxy", raising=False)
    monkeypatch.setattr(pagelib, "resolve_host", lambda host: ["127.0.0.1"] if host == "pinned.example.com" else [])
    got = pagelib.direct(f"http://pinned.example.com:{server}/page")
    assert got.status == 200 and got.raw == PAGE
    import urllib.request
    for opener in (pagelib._opener(pagelib._SafeRedirect), pagelib._opener(pagelib._NoRedirect)):
        # an empty `ProxyHandler({})` takes the default one's place and adds no handler of its own
        assert not any(isinstance(h, urllib.request.ProxyHandler) and h.proxies for h in opener.handlers)


# ---- the fixed-host services use the environment's and system's proxy; direct reads never do


class _ProxyRecorder:
    """A stand-in proxy on 127.0.0.1: records the first line of each request and answers 502."""

    def __init__(self):
        self.lines = []
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen()
        self.port = self.sock.getsockname()[1]
        threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            with conn:
                conn.settimeout(5)
                data = b""
                while b"\r\n\r\n" not in data:
                    chunk = conn.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                self.lines.append(data.split(b"\r\n", 1)[0].decode("latin-1"))
                conn.sendall(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")


@pytest.fixture
def proxy(monkeypatch):
    recorder = _ProxyRecorder()
    for name in ("http_proxy", "HTTP_PROXY", "https_proxy", "HTTPS_PROXY"):
        monkeypatch.setenv(name, f"http://127.0.0.1:{recorder.port}")
    for name in ("no_proxy", "NO_PROXY", "all_proxy", "ALL_PROXY"):
        monkeypatch.delenv(name, raising=False)
    yield recorder
    recorder.sock.close()


def test_the_reading_service_goes_through_the_environment_proxy(proxy):
    pagelib.jina("https://example.org/a", timeout=10)
    assert len(proxy.lines) == 1 and re.fullmatch(r"CONNECT r\.jina\.ai:443 HTTP/1\.[01]", proxy.lines[0])  # 3.11 sends 1.0


def test_the_archive_goes_through_the_environment_proxy(proxy):
    pagelib.archive("https://example.org/a", timeout=10)
    assert proxy.lines and all(re.fullmatch(r"CONNECT web\.archive\.org:443 HTTP/1\.[01]", line) for line in proxy.lines)


def test_a_direct_read_never_goes_through_the_proxy(proxy, monkeypatch):
    monkeypatch.setattr(pagelib, "resolve_host", lambda host: [PUBLIC_IP])
    def offline(*a, **kw):
        raise OSError("no network in this test")
    monkeypatch.setattr(socket, "create_connection", offline)
    got = pagelib.direct("https://example.org/a", timeout=5)
    assert got.status == 0 and got.error.startswith("network error") and proxy.lines == []
