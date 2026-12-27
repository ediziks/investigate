"""`thread_reddit`: the Reddit reader behind `thread.py` (the archive's post record and whole comment tree), share links
through `first_reply`, the one retry after a rate limit, and `thread.py`'s output for a read thread (the size line, each
comment's path and reply count, `--count`). Every test injects `fetch`, `sleep` and `ask`: no network, no real wait."""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

pytest.importorskip("threadlib", reason="the thread tool is not shipped in the plugin yet")

import first_reply
import thread
import thread_reddit as tr
import threadlib
from threadlib import HttpReply, NotRead, status

MADE = Path(__file__).parent / "fixtures" / "made" / "threads"
PAGES = Path(__file__).parent / "fixtures" / "pages" / "threads"
TREE = (MADE / "reddit_as_tree.json").read_bytes()
POST = (MADE / "reddit_as_post.json").read_bytes()
OK = {"content-type": "application/json; charset=utf-8", "x-ratelimit-reset": "3"}


def no_sleep(seconds: float) -> None:
    raise AssertionError("no wait expected")


def fake_fetch(replies: dict[str, list[HttpReply]] | None = None, asked: list[str] | None = None):
    """A `Fetch` answering the post and tree endpoints from the made fixtures; `replies` puts replies first, by the
    endpoint word (`posts` or `tree`), one per call."""
    queue = {k: list(v) for k, v in (replies or {}).items()}

    def fetch(url: str) -> HttpReply:
        if asked is not None:
            asked.append(url)
        word = "tree" if "/comments/tree" in url else "posts"
        if queue.get(word):
            return queue[word].pop(0)
        return HttpReply(200, OK, TREE if word == "tree" else POST)

    return fetch


def read(**kw) -> threadlib.Thread:
    return tr.read("abc123", kw.get("fetch") or fake_fetch(), kw.get("sleep", no_sleep), kw.get("time_left", lambda: 60.0))


# ---- the tree


def test_nested_replies_are_all_found():                     # S1 E19
    cs = tr.parse_tree(json.loads(TREE), "abc123")
    live = [c for c in cs if c.state != "missing"]
    assert [c.id for c in live] == ["c1", "c2", "c3", "c4", "c5", "c6", "c7"]
    assert {c.id: c.parent_id for c in live} == {"c1": None, "c2": "c1", "c3": "c2", "c4": "c1", "c5": "c4", "c6": None,
                                                 "c7": None}
    assert any(c.author == "op_user" and c.parent_id for c in cs)
    assert next(c for c in cs if c.id == "c1").created == "2026-01-05T10:10Z"


def test_deleted_and_removed_bodies_are_placeholders():
    cs = {c.id: c for c in tr.parse_tree(json.loads(TREE), "abc123")}
    assert (cs["c4"].state, cs["c4"].author, cs["c4"].text) == ("deleted", "", "")
    assert (cs["c6"].state, cs["c6"].author, cs["c6"].text) == ("removed", "delta", "")
    assert cs["c5"].parent_id == "c4" and cs["c5"].state == "live"


def test_more_stub_becomes_missing_placeholders_per_id():
    cs = tr.parse_tree(json.loads(TREE), "abc123")
    assert [(c.id, c.parent_id, c.state) for c in cs if c.state == "missing"] == [("c8", "c7", "missing"),
                                                                                  ("c9", "c7", "missing")]


def test_a_deep_tree_does_not_hit_the_recursion_limit():
    node: dict = {"kind": "t1", "data": {"id": "d4999", "parent_id": "t1_d4998", "author": "x", "score": 1,
                                         "created_utc": 0, "body": "deepest", "replies": ""}}
    for i in range(4998, -1, -1):
        node = {"kind": "t1", "data": {"id": f"d{i}", "parent_id": f"t1_d{i - 1}" if i else "t3_p", "author": "x",
                                       "score": 1, "created_utc": 0, "body": "b",
                                       "replies": {"kind": "Listing", "data": {"children": [node]}}}}
    assert len(tr.parse_tree({"data": [node]}, "p")) == 5000


def test_a_reply_that_is_not_a_tree_is_not_read():
    with pytest.raises(NotRead, match="not a comment tree"):
        read(fetch=fake_fetch({"tree": [HttpReply(200, OK, b'{"data": "x"}')]}))


# ---- the read


def test_read_asks_the_post_record_and_the_whole_tree():
    asked: list[str] = []
    t = read(fetch=fake_fetch(asked=asked))
    assert asked == [f"{tr.API}/posts/ids?ids=abc123", f"{tr.API}/comments/tree?link_id=abc123&limit={tr.TREE_LIMIT}"]
    assert (t.title, t.author, t.created, t.score, t.body, t.stated_count) == (
        "A made-up thread", "op_user", "2026-01-05T10:00Z", 120, "A made-up post body.", 9)
    assert (t.order, t.score_kind, t.route, t.stated_counts) == ("score", "archived score", tr.ROUTE, "all")
    assert t.url == "https://www.reddit.com/r/example/comments/abc123/a_made_up_thread/"
    assert any("36 hours" in n for n in t.notes)


def test_more_stub_makes_partial():
    t = read()
    assert status(t).startswith("partial:") and t.comments[-1].state == "missing"


def test_429_waits_then_retries_once():
    slept: list[float] = []
    t = read(fetch=fake_fetch({"tree": [HttpReply(429, {"x-ratelimit-reset": "3"}, b"")]}), sleep=slept.append)
    assert slept == [3.0] and t.comments


def test_slow_down_reply_is_a_rate_limit_whatever_its_status():
    slept: list[float] = []
    body = b'{"error": "Timeout. Maybe slow down a bit"}'
    t = read(fetch=fake_fetch({"posts": [HttpReply(200, {}, body)]}), sleep=slept.append)
    assert slept == [threadlib.pagelib._MIN_ROUTE_SECONDS] and t.title == "A made-up thread"


def test_rate_limit_twice_is_not_checked_never_no_comments():
    limited = HttpReply(429, {"x-ratelimit-reset": "2"}, b'{"error": "Timeout. Maybe slow down a bit"}')
    slept: list[float] = []
    with pytest.raises(NotRead) as e:
        read(fetch=fake_fetch({"tree": [limited, limited]}), sleep=slept.append)
    assert e.value.reason.startswith("the archive refused (rate limit)") and slept == [2.0]
    assert "no comments" not in e.value.reason


def test_no_wait_past_the_time_budget():
    limited = HttpReply(429, {"x-ratelimit-reset": "300"}, b"")
    with pytest.raises(NotRead, match=r"^the archive refused \(rate limit\); it asks to wait 300 s"):
        read(fetch=fake_fetch({"posts": [limited]}))


def test_query_timeout_is_retried_once():
    slept: list[float] = []
    t = read(fetch=fake_fetch({"tree": [HttpReply(422, {}, b'{"error": "Query timed out"}')]}), sleep=slept.append)
    assert len(slept) == 1 and t.comments


def test_refusal_is_reported_as_the_archives_answer():
    with pytest.raises(NotRead, match=r"^the archive refused this client \(HTTP 403\)$"):
        read(fetch=fake_fetch({"posts": [HttpReply(403, {}, b"no")]}))


def test_no_reply_says_so():
    with pytest.raises(NotRead, match=r"^no reply from the archive \(timeout\)$"):
        read(fetch=fake_fetch({"tree": [HttpReply(0, {}, b"", "timeout")]}))


def test_an_unknown_post_is_not_read():
    empty = HttpReply(200, OK, b'{"data": []}')
    with pytest.raises(NotRead, match="holds no post abc123"):
        read(fetch=fake_fetch({"posts": [empty], "tree": [empty]}))


def test_comments_without_the_post_record_are_read_with_a_note():
    t = read(fetch=fake_fetch({"posts": [HttpReply(200, OK, b'{"data": []}')]}))
    assert t.title == "" and t.comments and any("post record" in n for n in t.notes)


# ---- addresses and share links


@pytest.mark.parametrize("address,want", [
    ("https://www.reddit.com/r/example/comments/abc123/a_title/", "abc123"),
    ("https://old.reddit.com/comments/ABC123", "abc123"),
    ("https://redd.it/abc123", "abc123"),
    ("abc123", "abc123"),
    ("https://www.reddit.com/r/example/", None),
    ("https://example.org/comments/abc123", None),
])
def test_post_id_from_known_address_forms(address, want):
    assert tr.post_id_from(address) == want


def test_share_link_resolved_without_following():            # 3.10
    asked = []

    def ask(u):
        asked.append(u)
        return first_reply.Reply(301, {"location": "https://www.reddit.com/r/x/comments/1abc2d/t/?share_id=z"})

    assert tr.resolve_share("https://www.reddit.com/r/x/s/Zz9", ask) == ("1abc2d", "share link points to post 1abc2d")
    assert len(asked) == 1


def test_share_link_refused_is_reported_not_blocked():
    pid, note = tr.resolve_share("https://www.reddit.com/r/x/s/Zz9", lambda u: first_reply.Reply(403, {}))
    assert pid is None and note == "share link not resolved: refused" and "blocked" not in note


def test_share_link_to_another_site_is_not_followed():
    pid, note = tr.resolve_share("https://www.reddit.com/r/x/s/Zz9",
                                 lambda u: first_reply.Reply(302, {"location": "https://example.org/comments/1abc2d/"}))
    assert pid is None and note.startswith("share link not resolved")


# ---- thread.py with the reader


def run(args: list, fetch=None, sleep=no_sleep, ask=None) -> tuple[int, str]:
    out = io.StringIO()
    code = thread.main([str(a) for a in args], out=out, now=lambda: "2026-12-13T08:00Z", env={},
                       fetch=fetch or fake_fetch(), sleep=sleep, ask=ask)
    return code, out.getvalue()


def lines_of(out: str) -> dict[str, str]:
    return dict(line.split(": ", 1) for line in out.partition(thread.MARKER)[0].splitlines() if ": " in line)


def test_cli_reads_a_thread_and_prints_the_archive_size(tmp_path):
    code, out = run(["https://www.reddit.com/r/example/comments/abc123/x/", "--dir", tmp_path])
    assert code == 0, out
    head = lines_of(out)
    assert head["source"] == tr.ROUTE
    assert head["size"] == "7 comments in the archive (the post says 9)"
    assert head["status"].startswith("partial: loaded 7 of 9")
    saved = list(tmp_path.glob("*.full.txt"))
    assert len(saved) == 1 and len(list(tmp_path.glob("*.thread.json"))) == 1
    full = saved[0].read_text(encoding="utf-8")
    assert "Which version are you on?" in full and "A reply under a deleted comment." in full


def test_cli_prints_each_comments_path_and_reply_count(tmp_path):
    _, out = run(["https://redd.it/abc123", "--dir", tmp_path])
    full = next(tmp_path.glob("*.full.txt")).read_text(encoding="utf-8")
    assert "[top 1 of 3] alpha | 50 archived score | #1, 2 replies (4 below) |" in out
    assert "[reply 1 of 1 to beta (10), depth 2] op_user | 3 archived score | #1.1.1, no replies |" in full


def test_cli_count_states_k_of_n_with_places(tmp_path):
    _, out = run(["https://redd.it/abc123", "--count", "fix*|FİYAT*", "--dir", tmp_path])
    last = out.splitlines()[-1]
    assert last.startswith("counted (whole words; word* matches word starts): 3 of 5 comments with text mention "
                           "fix*|FİYAT* (whole thread: 7 comments loaded, 2 without text, "
                           "partial: loaded 7 of 9 the site states")
    assert "per word: fix* 2, FİYAT* 1" in last and last.endswith("at: #1, #1.1, #2")


def test_cli_rate_limit_is_not_checked(tmp_path):
    limited = HttpReply(429, {"x-ratelimit-reset": "1"}, b'{"error": "Timeout. Maybe slow down a bit"}')
    code, out = run(["https://redd.it/abc123", "--dir", tmp_path], fetch=fake_fetch({"posts": [limited, limited]}),
                    sleep=lambda s: None)
    assert code == 2
    assert out.splitlines()[1].startswith("NOT CHECKED: the archive refused (rate limit)")
    assert "no comments" not in out and "no thread" not in out


def test_cli_share_link_goes_through_first_reply(tmp_path):
    asked = []

    def ask(u):
        asked.append(u)
        return first_reply.Reply(301, {"location": "https://www.reddit.com/r/example/comments/abc123/x/"})

    code, out = run(["https://www.reddit.com/r/example/s/Zz9", "--dir", tmp_path], ask=ask)
    assert code == 0 and asked == ["https://www.reddit.com/r/example/s/Zz9"]
    assert "share link points to post abc123" in lines_of(out)["notes"]


def test_cli_share_link_refused_is_not_checked(tmp_path):
    code, out = run(["https://www.reddit.com/r/example/s/Zz9", "--dir", tmp_path],
                    ask=lambda u: first_reply.Reply(403, {}))
    assert code == 2 and "NOT CHECKED: share link not resolved: refused" in out and "blocked" not in out


# ---- a real capture (local only)


def test_real_tree_counts():
    tree, post = PAGES / "reddit_1u0g89a_tree.json", PAGES / "reddit_1u0g89a_post.json"
    if not tree.exists() or not post.exists():
        pytest.skip("local capture missing: threads/reddit_1u0g89a_*.json")
    t = tr.read("1u0g89a", lambda u: HttpReply(200, OK, (tree if "/tree" in u else post).read_bytes()), no_sleep,
                lambda: 60.0)
    n = threadlib.counts(t)
    assert (n.loaded, t.stated_count) == (70, 60) and status(t) == "ok"
