"""Review fixes of 12 Dec 2026 around a site's refusal (ship-to-main script findings 3, 4, 6, 8, 10). The rule they keep:
the reader never uses a reading service after a refusal on its own; only an explicit service read does, and that read
is its own command (`read_service.py`), kept out of the skill's pre-approved tools so the user is asked first.
Fake openers and routes only; no network."""
from __future__ import annotations

import functools
import io
import time
import urllib.error

import pytest

import pagelib
import read_service
import read_url
from test_read_url import NOW, failing, never, route, run
from test_service_mode import GOOD_TEXT, OK_HINT, URL, WALL_HINT, Recorder, _jina_reply, _routes


class _Body:
    """An HTTP error body: each read waits `wait` seconds, then gives `chunk`, or raises when `chunk` is an exception."""

    def __init__(self, chunk, wait: float = 0.0):
        self.chunk, self.wait = chunk, wait

    def read(self, n=-1):
        time.sleep(self.wait)
        if isinstance(self.chunk, BaseException):
            raise self.chunk
        return self.chunk

    read1 = read

    def close(self):
        pass


def _refusing_opener(status: int, body: _Body):
    def op(req, timeout=0):
        op.calls.append(req.full_url)
        raise urllib.error.HTTPError(req.full_url, status, "Refused", {"Content-Type": "text/html"}, body)
    op.calls = []
    return op


# ---- finding 3: a 403/429 whose body cannot be read is a wall (fail closed), never a bare refusal


@pytest.mark.parametrize("status", [403, 429])
def test_a_refusal_whose_body_read_fails_keeps_its_status_and_is_a_wall(status):
    got = pagelib.direct(URL, opener=_refusing_opener(status, _Body(ConnectionResetError("cut"))), timeout=2)
    assert got.status == status and got.error == "" and got.raw == b""
    v = pagelib.judge_result(got, pagelib._convert(got, pagelib.page_class(got)))
    assert v.status == "wall: bot check" and "could not be read" in v.reason


class _Once:
    """An HTTP error body that gives `data` once, then the end."""

    def __init__(self, data: bytes):
        self.buf = io.BytesIO(data)

    def read(self, n=-1):
        return self.buf.read(n)

    read1 = read

    def close(self):
        pass


def test_a_server_cannot_mark_its_own_reply_as_cut():
    got = pagelib._reply(URL, 403, {pagelib.BODY_CUT: "1"}, b"", "direct")
    assert pagelib.BODY_CUT not in got.headers
    assert pagelib.judge_result(got, pagelib._convert(got, "html")).status == "not fetched: HTTP 403"  # blank: plain


def _sending(status: int, raw: bytes, headers: dict):
    def op(req, timeout=0):
        raise urllib.error.HTTPError(req.full_url, status, "Refused", headers, _Once(raw))
    return op


def test_a_real_403_sending_the_cut_header_is_judged_by_its_body():
    login = b"<html><body><p>Sign in to continue reading.</p></body></html>"
    got = pagelib.direct(URL, opener=_sending(403, login, {"Content-Type": "text/html", "X-Body-Cut": "1"}), timeout=2)
    assert got.status == 403 and got.raw == login and pagelib.BODY_CUT not in got.headers
    v = pagelib.judge_result(got, pagelib._convert(got, "html"))
    assert v.status == "wall: login" and "could not be read" not in v.reason
    blank = pagelib.direct(URL, opener=_sending(403, b" \n", {"Content-Type": "text/html", "x-body-cut": "1"}), timeout=2)
    assert pagelib.judge_result(blank, pagelib._convert(blank, "html")).status == "not fetched: HTTP 403"


# ---- finding 4: a 403/429 whose body drips past the deadline keeps its status


@pytest.mark.parametrize("body", [_Body(b"x", wait=0.15), _Body(b"x", wait=3.0)], ids=["drips", "stalls"])
def test_a_refusal_whose_body_runs_past_the_deadline_keeps_its_status(body):
    start = time.monotonic()
    got = pagelib.direct(URL, opener=_refusing_opener(403, body), timeout=0.6)
    assert got.status == 403 and got.raw == b"" and time.monotonic() - start < 2
    assert pagelib.judge_result(got, pagelib._convert(got, "html")).status == "wall: bot check"


def test_a_slow_refusal_is_followed_by_copies_only(tmp_path):
    op = _refusing_opener(429, _Body(b"x", wait=3.0))
    routes = {"direct": lambda url, timeout=None: pagelib.direct(url, opener=op, timeout=0.6),
              "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive", "no capture")}
    code, text = run([URL], routes, tmp_path, convert=pagelib._convert)
    assert code == 2 and text.splitlines()[1:] == ["NOT CHECKED: direct: wall: bot check; archive: not fetched: no capture", WALL_HINT]
    assert routes["parallel"].calls == routes["jina"].calls == routes["exa"].calls == []


def test_a_slow_404_keeps_its_status_too():
    got = pagelib.direct(URL, opener=_refusing_opener(404, _Body(b"x", wait=3.0)), timeout=0.6)
    assert got.status == 404 and pagelib.judge_result(got, pagelib._convert(got, "html")).status == "not fetched: HTTP 404"


# ---- review round 2: a 2xx reply with a challenge header whose body runs past the deadline keeps status and headers


class _Slow:
    """A 2xx response whose body waits `wait` seconds per byte."""

    def __init__(self, headers: dict, wait: float, status: int = 200):
        self.headers, self.wait, self.status = headers, wait, status

    def read(self, n=-1):
        time.sleep(self.wait)
        return b"x"

    read1 = read

    def geturl(self):
        return URL

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


@pytest.mark.parametrize("wait", [0.15, 3.0], ids=["drips", "stalls"])
@pytest.mark.parametrize("challenge", [{"cf-mitigated": "challenge"}, {"x-amzn-waf-action": "captcha"}])
def test_a_slow_challenge_reply_keeps_its_headers_and_is_a_wall(wait, challenge):
    got = pagelib.direct(URL, opener=lambda req, timeout=0: _Slow({"Content-Type": "text/html", **challenge}, wait), timeout=0.6)
    assert got.status == 200 and got.raw == b"" and got.headers.get(pagelib.BODY_CUT) == "1"
    assert pagelib.judge_result(got, pagelib._convert(got, "html")).status == "wall: bot check"
    assert pagelib.refusal(got)


def test_a_slow_challenge_reply_is_followed_by_copies_only(tmp_path):
    op = lambda req, timeout=0: _Slow({"Content-Type": "text/html", "cf-mitigated": "challenge"}, 3.0)  # noqa: E731
    routes = {"direct": lambda url, timeout=None: pagelib.direct(url, opener=op, timeout=0.6),
              "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive", "no capture")}
    code, text = run([URL], routes, tmp_path, convert=pagelib._convert)
    assert code == 2 and text.splitlines()[1:] == ["NOT CHECKED: direct: wall: bot check; archive: not fetched: no capture", WALL_HINT]


def test_a_slow_plain_2xx_reply_is_still_a_timeout():
    got = pagelib.direct(URL, opener=lambda req, timeout=0: _Slow({"Content-Type": "text/html"}, 3.0), timeout=0.6)
    assert got.status == 0 and got.error == "timeout"


# ---- finding 6: with --no-archive the hint does not claim stored copies were tried


def test_no_archive_refusal_hint_says_no_copy_was_tried(tmp_path):
    routes = {"direct": route(b"", 403), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": never("archive")}
    code, text = run([URL, "--no-archive"], routes, tmp_path, convert=pagelib._convert)
    lines = text.splitlines()
    assert code == 2 and lines[1] == "NOT CHECKED: direct: not fetched: HTTP 403"
    assert lines[2] == f"hint: the site answered HTTP 403; no stored copy was tried (--no-archive); {OK_HINT}"
    assert "only stored copies were tried" not in text


# ---- finding 8: a failed service read never repeats the trigger of the service offer; no saved copy for a gone page


def _service(raw: bytes, tmp_path, status: int = 200):
    op = Recorder(raw, status)
    return read_service.main([URL, "--dir", str(tmp_path / "pages")], routes=_routes(op), now=lambda: NOW,
                             out=(out := io.StringIO()), env={}, convert=pagelib._convert), out.getvalue().splitlines()


@pytest.mark.parametrize("code", [403, 429, 400, 500])
def test_a_target_refusal_through_the_service_does_not_start_with_the_offer_trigger(tmp_path, code):
    exit_code, lines = _service(_jina_reply(GOOD_TEXT, f"Target URL returned error {code}: Error"), tmp_path)
    assert exit_code == 2 and lines[1] == f"NOT CHECKED: jina: not fetched: HTTP {code}"
    assert lines[2] == f"hint: the reading service got HTTP {code} from the site; {OK_HINT}"
    assert not any(l.startswith("hint: the site answered") for l in lines)


@pytest.mark.parametrize("code", [404, 410])
def test_a_gone_page_through_the_service_gets_no_saved_copy_hint(tmp_path, code):
    exit_code, lines = _service(_jina_reply(GOOD_TEXT, f"Target URL returned error {code}: Not Found"), tmp_path)
    assert exit_code == 2 and lines[2] == f"hint: the reading service got HTTP {code} from the site: the page is not there"
    assert "--file" not in "\n".join(lines)


# ---- finding 10: the service read is its own command; read_url.py refuses --service


@pytest.mark.parametrize("argv", [[URL, "--service", "jina"], [URL, "--service=jina"], [URL, "--serv", "jina"]])
def test_read_url_refuses_a_service_read_and_points_to_read_service(tmp_path, argv):
    routes = {n: never(n) for n in ("direct", "parallel", "jina", "exa", "archive")}
    code, text = run(argv, routes, tmp_path)
    assert code == 1 and text.startswith("usage error: ") and "read_service.py" in text
    assert all(r.calls == [] for r in routes.values())


def test_read_service_reads_through_jina_alone(tmp_path):
    exit_code, lines = _service(_jina_reply(GOOD_TEXT), tmp_path)
    assert exit_code == 0 and lines[:2] == [f"url: {URL}", "route: reading service (jina)"] and lines[3] == "status: ok"


@pytest.mark.parametrize("extra", [["--service", "exa"], ["--service=jina"], ["--file", "page.html"]])
def test_read_service_takes_no_service_or_file_option(tmp_path, extra):
    routes = {n: never(n) for n in ("direct", "parallel", "jina", "exa", "archive")}
    out = io.StringIO()
    code = read_service.main([URL, *extra], routes=routes, out=out, env={})
    assert code == 1 and out.getvalue().startswith("usage error: ") and "read_service.py --help" in out.getvalue()
    assert all(r.calls == [] for r in routes.values())


def test_read_service_help_is_its_own():
    out = io.StringIO()
    assert read_service.main(["--help"], out=out) == 0 and out.getvalue().startswith("read_service:")


# ---- the help says when the reader uses a service by itself (coordinator, 12 Dec 2026: "never picks a service" was wrong)


def test_help_says_services_follow_a_failed_read_but_never_a_refusal(tmp_path):
    code, text = run(["--help"], {}, tmp_path)
    flat = " ".join(text.split())
    assert code == 0 and "never picks a service" not in flat and "--service" not in flat
    assert "may go on by itself to the reading services" in flat and "(Parallel, Jina, Exa;" in flat
    assert "After a refusal (HTTP 403 or 429, another refusing status, a wall or a bot check) it never uses a reading service" in flat
    assert "read_service.py, run only on the user's yes" in flat


# ---- scanner round (12 Dec 2026): the command reads the one variable it needs, never a copy of the whole environment


def test_without_an_env_the_command_reads_only_the_mirror_variable(tmp_path, monkeypatch):
    from test_chain import ARTICLE
    mirror = tmp_path / "mirror"
    monkeypatch.setenv(read_url.MIRROR_ENV, str(mirror))
    monkeypatch.setenv("SOME_API_KEY", "not-for-the-reader")
    out = io.StringIO()
    code = read_url.main([URL, "--dir", str(tmp_path / "pages")], routes={"direct": route(ARTICLE * 3)}, now=lambda: NOW,
                         out=out, convert=pagelib._convert)
    assert code == 0 and any(mirror.iterdir())
    assert "dict(os.environ)" not in read_url.Path(read_url.__file__).read_text(encoding="utf-8")
