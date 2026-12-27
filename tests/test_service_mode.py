"""Two rules around a site's refusal. (1) `read_service.py URL` (read_url's `--service jina`) reads the page through the Jina route only, an
explicit choice of the caller, with every check that route has as a fallback; the reader never picks a service by itself.
(2) The site's own 403 or 429 is a plain refusal by status only when its body is empty or whitespace; any other body is a
wall (a wall phrase names its kind, else a bot check): fail closed. Hand-made replies, fake openers and routes; no network."""
from __future__ import annotations

import functools

import pytest

import pagelib
from conftest import page
from test_chain import ARTICLE, Resp
from test_read_url import failing, header, never, route
from test_read_url import run as _run


def run(argv, routes, tmp_path, **kw):
    """read_url's main; a `--service` call comes in as read_service.py hands it over (`service_entry`)."""
    return _run(argv, routes, tmp_path, service_entry="--service" in argv, **kw)

URL = "https://news.example/a"
OK_HINT = "the user can open it and pass a saved copy with --file"
WALL_HINT = f"hint: the page refuses scripts; {OK_HINT}"

# Akamai's classic "Access Denied" page, as its edge sends it (entities included); hand-made, no real reference number.
AKAMAI_403 = (b'<HTML><HEAD>\n<TITLE>Access Denied</TITLE>\n</HEAD><BODY>\n<H1>Access Denied</H1>\n \n'
              b'You don\'t have permission to access "http&#58;&#47;&#47;news&#46;example&#47;a" on this server.<P>\n'
              b'Reference&#32;&#35;18&#46;6f2d3e17&#46;1702300000&#46;1a2b3c4d\n</BODY>\n</HTML>\n')
LONG_ORDINARY = ("<html><head><title>Night buses</title></head><body><h1>Night buses</h1>"
                 + "<p>The night buses will run every thirty minutes between midnight and five from March onwards.</p>" * 40
                 + "</body></html>").encode()


def _jina_reply(text: str, warning: str = "") -> bytes:
    head = f"Title: Night buses\n\nURL Source: {URL}\n\n" + (f"Warning: {warning}\n\n" if warning else "")
    return (head + "Markdown Content:\n" + text).encode()


class Recorder:
    """A fake opener for every route: records each request URL and answers Jina's with `jina_raw`."""

    def __init__(self, jina_raw: bytes, status: int = 200):
        self.raw, self.status, self.calls = jina_raw, status, []

    def __call__(self, req, timeout=0):
        self.calls.append(req.full_url)
        if not req.full_url.startswith("https://r.jina.ai/"):
            raise AssertionError(f"only Jina may be asked in service mode, not {req.full_url}")
        return Resp(self.raw, headers={"Content-Type": "text/plain"}, status=self.status)


def _routes(op: Recorder) -> dict:
    """Every route over the one recording opener, so a request by any of them is seen."""
    return {"direct": functools.partial(pagelib.direct, opener=op), "jina": functools.partial(pagelib.jina, opener=op),
            "parallel": never("parallel"), "exa": never("exa"),
            "archive": never("archive")}


# ---- 1. the explicit service mode


ERROR_PAGE = ("We are sorry, but your request could not be completed. Our systems could not handle it. "
              "Please contact support with the details of your request and the time it was made. ") * 15


def test_a_jina_reply_stating_a_target_403_with_a_long_error_page_is_not_checked(tmp_path):
    assert len(ERROR_PAGE) > 2000
    op = Recorder(_jina_reply(ERROR_PAGE, "Target URL returned error 403: Forbidden"))
    code, text = run([URL, "--service", "jina"], _routes(op), tmp_path, convert=pagelib._convert)
    lines = text.splitlines()
    assert code == 2 and lines[0] == f"url: {URL}" and lines[1] == "NOT CHECKED: jina: not fetched: HTTP 403", text
    assert lines[2:] == [f"hint: the reading service got HTTP 403 from the site; {OK_HINT}"] and "status: ok" not in text
    assert op.calls == [f"https://r.jina.ai/{URL}"]


def test_a_jina_usage_limit_reply_is_not_checked(tmp_path):
    op = Recorder(b"Your daily limit was reached. Add an API key to continue, or stop here and try again tomorrow.")
    code, text = run([URL, "--service", "jina"], _routes(op), tmp_path, convert=pagelib._convert)
    assert code == 2 and text.splitlines()[1] == "NOT CHECKED: jina: not fetched: service message", text
    assert op.calls == [f"https://r.jina.ai/{URL}"]


def test_a_jina_429_of_its_own_is_not_checked(tmp_path):
    op = Recorder(b'{"code":429,"message":"Per IP rate limit exceeded"}', status=429)
    code, text = run([URL, "--service", "jina"], _routes(op), tmp_path, convert=pagelib._convert)
    assert code == 2 and text.splitlines()[1] == "NOT CHECKED: jina: not fetched: HTTP 429", text
    assert not any(l.startswith("hint: the site answered") for l in text.splitlines())  # the service answered, not the site


def test_a_normal_jina_page_is_ok_with_the_jina_route_line_and_saved(tmp_path):
    op = Recorder(_jina_reply("The night buses will run every thirty minutes between midnight and five. " * 30))
    code, text = run([URL, "--service", "jina"], _routes(op), tmp_path, convert=pagelib._convert)
    head = header(text)
    assert code == 0 and head[:2] == [f"url: {URL}", "route: reading service (jina)"] and head[3] == "status: ok", text
    assert op.calls == [f"https://r.jina.ai/{URL}"]
    row = (tmp_path / "pages/index.tsv").read_text(encoding="utf-8").splitlines()[0].split("\t")
    assert row[0] == URL and row[2] == "reading service (jina)" and row[5] == "ok"
    assert (tmp_path / "pages" / row[1]).exists() and (tmp_path / "pages" / row[7]).exists()


def test_service_mode_makes_no_direct_or_archive_request_even_when_jina_fails(tmp_path):
    op = Recorder(b"")
    direct, archive = never("direct"), never("archive")
    code, text = run([URL, "--service", "jina"], {"direct": direct, "jina": functools.partial(pagelib.jina, opener=op),
                                                  "parallel": never("parallel"), "exa": never("exa"), "archive": archive},
                     tmp_path, convert=pagelib._convert)
    assert code == 2 and text.splitlines()[1] == "NOT CHECKED: jina: not fetched: empty body"
    assert direct.calls == archive.calls == [] and op.calls == [f"https://r.jina.ai/{URL}"]
    assert (tmp_path / "pages/index.tsv").read_text(encoding="utf-8").split("\t")[2] == "reading service (jina)"


@pytest.mark.parametrize("argv, message", [
    ([URL, "--service", "exa"], "--service takes only jina"),
    ([URL, "--service", "parallel"], "--service takes only jina"),
    ([URL, "--service", ""], "--service takes only jina"),
    ([URL, "--service", "JINA"], "--service takes only jina"),
    (["--file", "page.html", "--service", "jina"], "--service reads a URL; it cannot be used with --file")])
def test_service_usage_errors(tmp_path, argv, message):
    routes = {n: never(n) for n in ("direct", "parallel", "jina", "exa", "archive")}
    code, text = run(argv, routes, tmp_path)
    assert code == 1 and text == f"usage error: {message} (see read_service.py --help)\n"


@pytest.mark.parametrize("direct, status", [
    (route(ARTICLE, 403), "wall: bot check"), (route(AKAMAI_403, 403), "wall: bot check"), (route(b"", 429), "not fetched: HTTP 429"),
    (route(b"<html><title>Just a moment...</title><p>Checking your browser.</p></html>"), "wall: bot check")])
def test_without_the_flag_no_service_is_called_after_a_refusal(tmp_path, direct, status):
    """Pinned: the reader never picks a service by itself. A refusal (status, wall) is followed by copies only, and the
    direct status is the wall a 403 body now is."""
    routes = {"direct": direct, "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive", "no capture")}
    code, text = run([URL], routes, tmp_path, convert=pagelib._convert)
    assert code == 2 and text.splitlines()[1] == f"NOT CHECKED: direct: {status}; archive: not fetched: no capture"
    assert routes["archive"].calls == [URL] and routes["parallel"].calls == routes["jina"].calls == routes["exa"].calls == []


def test_read_service_takes_only_known_services():
    with pytest.raises(ValueError):
        pagelib.read_service(URL, "exa", {"exa": never("exa")})


# ---- 2. walls behind 403 and 429


def _judge(raw: bytes, status: int, content_type: str = "text/html") -> pagelib.Verdict:
    f = pagelib.Fetched(URL, status, {"content-type": content_type}, raw, "direct")
    return pagelib.judge_result(f, pagelib._convert(f, pagelib.page_class(f)))


def test_an_akamai_style_403_is_a_wall():
    v = _judge(AKAMAI_403, 403)
    assert not v.ok and v.status == "wall: bot check"


def test_an_akamai_style_403_gets_the_wall_hint(tmp_path):
    routes = {"direct": route(AKAMAI_403, 403), "archive": failing("archive", "no capture")}
    code, text = run([URL], routes, tmp_path, convert=pagelib._convert)
    assert code == 2 and text.splitlines()[1:] == ["NOT CHECKED: direct: wall: bot check; archive: not fetched: no capture", WALL_HINT]


@pytest.mark.parametrize("status", [403, 429])
@pytest.mark.parametrize("raw", [b"", b"  \r\n\t \n"])
def test_an_empty_or_blank_403_or_429_keeps_the_plain_hint(tmp_path, status, raw):
    routes = {"direct": route(raw, status), "archive": failing("archive", "no capture")}
    code, text = run([URL], routes, tmp_path, convert=pagelib._convert)
    assert code == 2 and text.splitlines()[1:] == [
        f"NOT CHECKED: direct: not fetched: HTTP {status}; archive: not fetched: no capture",
        f"hint: the site answered HTTP {status}; only stored copies were tried; {OK_HINT}"]


# The reviewer's inputs (section B), each a bot check or block that a size or phrase rule let through.
KASADA_STUB = b'<html><head><script src="/149e9513-01fa-4fb0-aad4-566afd725d1b/2d206a39-8ed7-437e-a3be-862e0f06eea3/ips.js"></script></head><body></body></html>'
REVIEW_INPUTS = [
    (429, "text/html", KASADA_STUB),  # a small script stub, no text
    (403, "text/html", b"<html><head><title>Are you a robot?</title></head><body></body></html>"),  # wall phrase in the title only
    (403, "application/octet-stream", b"\x00\x01\x02blocked\x00"),  # a non-HTML body
    (403, "text/plain", b"error code: 1020"),  # Cloudflare's plain block line
    (429, "application/json", b'{"error":"blocked"}'),  # a short JSON block
    (403, "text/html", b"<html><body><center><h1>403 Forbidden</h1></center><hr><center>nginx</center></body></html>"),
    (403, "text/plain", b"Forbidden"),
]


@pytest.mark.parametrize("status, ctype, raw", REVIEW_INPUTS)
def test_any_403_or_429_body_is_a_wall(status, ctype, raw):
    assert _judge(raw, status, ctype).status == "wall: bot check"


@pytest.mark.parametrize("status, ctype, raw", REVIEW_INPUTS)
def test_any_403_or_429_body_gets_the_wall_hint(tmp_path, status, ctype, raw):
    routes = {"direct": route(raw, status, headers={"content-type": ctype}), "archive": failing("archive", "no capture")}
    code, text = run([URL], routes, tmp_path, convert=pagelib._convert)
    assert code == 2 and text.splitlines()[1:] == ["NOT CHECKED: direct: wall: bot check; archive: not fetched: no capture", WALL_HINT]


def test_a_403_whose_conversion_failed_is_a_wall(tmp_path):
    def broken(f, klass): raise pagelib.ConversionStopped("crash")
    raw = b"<html><title>Access</title><body><p>Please complete the security check.</p></body></html>"
    routes = {"direct": route(raw, 403), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive", "no capture")}
    code, text = run([URL], routes, tmp_path, convert=broken)
    lines = text.splitlines()
    assert code == 2 and lines[1].startswith("NOT CHECKED: direct: wall: bot check; archive: ") and lines[2:] == [WALL_HINT]


def test_a_429_with_a_wall_phrase_is_that_wall_and_a_login_phrase_names_login():
    raw = b"<html><title>Sorry</title><body><p>Please complete the security check to access this site.</p></body></html>"
    assert _judge(raw, 429).status == "wall: bot check"
    assert _judge(b"<html><body><p>Sign in to continue reading.</p></body></html>", 403).status == "wall: login"


@pytest.mark.parametrize("status", [401, 402, 451, 500])
def test_other_statuses_keep_their_plain_status(status):
    assert _judge(LONG_ORDINARY, status).status == f"not fetched: HTTP {status}"


def test_a_service_routes_own_403_is_not_judged_as_the_sites_wall():
    f = pagelib.Fetched(URL, 403, {"content-type": "text/html"}, LONG_ORDINARY, "jina")
    assert pagelib.judge_result(f, pagelib._convert(f, "html")).status == "not fetched: HTTP 403"


@pytest.mark.parametrize("name", ["bls_cpi.html", "shop_bol.html", "ziggo_thread.html", "shop_coolblue.html"])
def test_the_saved_real_403s_are_walls(name):
    """The saved direct 403s: three block pages, and Coolblue's bare 34-character block, all bot checks now."""
    assert _judge(page(name).read_bytes(), 403).status == "wall: bot check"


# ---- 1b. service mode: target errors, the header block, Jina's own warnings, the hints


def _service(raw: bytes, tmp_path, status: int = 200, **kw):
    op = Recorder(raw, status)
    code, text = run([URL, "--service", "jina"], _routes(op), tmp_path, convert=pagelib._convert, **kw)
    assert op.calls in ([f"https://r.jina.ai/{URL}"], [])
    return code, text.splitlines()


GOOD_TEXT = "The night buses will run every thirty minutes between midnight and five. " * 30


@pytest.mark.parametrize("code", [400, 404, 500, 503])
def test_any_target_error_through_jina_is_not_checked_with_its_status(tmp_path, code):
    exit_code, lines = _service(_jina_reply(GOOD_TEXT, f"Target URL returned error {code}: Error"), tmp_path)
    hint = ("the page is not there" if code == 404 else None)
    assert exit_code == 2 and lines[1:] == [f"NOT CHECKED: jina: not fetched: HTTP {code}",
                                            f"hint: the reading service got HTTP {code} from the site: {hint}" if hint else
                                            f"hint: the reading service got HTTP {code} from the site; {OK_HINT}"]


def test_a_long_title_does_not_hide_the_targets_error(tmp_path):
    raw = (f"Title: {'Forbidden ' * 260}\n\nURL Source: {URL}\n\nWarning: Target URL returned error 403: Forbidden\n\n"
           f"Markdown Content:\n{ERROR_PAGE}").encode()
    assert raw.index(b"Markdown Content:") > 2000
    exit_code, lines = _service(raw, tmp_path)
    assert exit_code == 2 and lines[1] == "NOT CHECKED: jina: not fetched: HTTP 403"


def test_a_reply_without_the_header_block_is_not_checked(tmp_path):
    exit_code, lines = _service(GOOD_TEXT.encode(), tmp_path)
    assert exit_code == 2 and lines[1:] == ["NOT CHECKED: jina: not fetched: no reader header block"]


@pytest.mark.parametrize("warning", [
    "This page maybe requiring CAPTCHA, please make sure you are authorized to access this page.",
    "This page requires login to view its content.",
    "The target blocked the request."])
def test_a_jina_warning_of_a_captcha_login_or_block_is_a_wall(tmp_path, warning):
    exit_code, lines = _service(_jina_reply(GOOD_TEXT, warning), tmp_path)
    assert exit_code == 2 and lines[1:] == ["NOT CHECKED: jina: wall: bot check", WALL_HINT]


def test_another_jina_warning_is_no_wall(tmp_path):
    exit_code, lines = _service(_jina_reply(GOOD_TEXT, "This page contains iframe that are currently hidden."), tmp_path)
    assert exit_code == 0 and "status: ok" in lines


def test_a_jina_reading_of_an_empty_shell_gets_the_browser_hint(tmp_path):
    exit_code, lines = _service(_jina_reply("You need to enable JavaScript to run this app. " * 8), tmp_path)
    assert exit_code == 2 and lines[1:] == ["NOT CHECKED: jina: empty shell", f"hint: the page needs a browser; {OK_HINT}"]


def test_a_jina_reading_of_a_wall_text_gets_the_wall_hint(tmp_path):
    exit_code, lines = _service(_jina_reply("Please verify you are a human to continue. " * 3), tmp_path)
    assert exit_code == 2 and lines[1:] == ["NOT CHECKED: jina: wall: bot check", WALL_HINT]


def test_a_jina_final_address_elsewhere_is_read_with_the_warning(tmp_path):
    raw = (f"Title: Night buses\n\nURL Source: {URL}\n\nFinal URL: https://news.example/b\n\nMarkdown Content:\n{GOOD_TEXT}").encode()
    exit_code, lines = _service(raw, tmp_path)
    assert exit_code == 0 and "status: ok WITH A WARNING" in lines
    assert "warning: redirected to another address: https://news.example/b" in lines


def test_a_jina_reply_for_another_url_is_not_checked(tmp_path):
    raw = _jina_reply(GOOD_TEXT).replace(f"URL Source: {URL}".encode(), b"URL Source: https://other.example/z")
    exit_code, lines = _service(raw, tmp_path)
    assert exit_code == 2 and lines[1] == "NOT CHECKED: jina: not fetched: reply is for another URL"


def test_a_jina_reply_with_a_long_title_for_another_url_is_not_checked(tmp_path):
    raw = (f"Title: {'x' * 2100}\n\nURL Source: https://other.example/z\n\nMarkdown Content:\n{GOOD_TEXT}").encode()
    exit_code, lines = _service(raw, tmp_path)
    assert exit_code == 2 and lines[1] == "NOT CHECKED: jina: not fetched: reply is for another URL"


def test_read_service_with_no_time_left_calls_nothing():
    jina = never("jina")
    got = pagelib.read_service(URL, "jina", {"jina": jina}, time_left=lambda: 1.0)
    assert got.route == "none" and got.tried == [("jina", pagelib.SKIPPED)] and jina.calls == []
