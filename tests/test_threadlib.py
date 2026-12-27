"""The common thread model (`threadlib`): types, placeholders, ranking, place labels, counts, marks, find and status.
Every tree is a hand-made fixture in the model's JSON form (`tests/fixtures/made/threads/`)."""

from __future__ import annotations

from pathlib import Path

import pytest

import pagelib
import read_url
import threadlib
from threadlib import (Comment, Counts, Found, HttpReply, Thread, counts, find, from_json, marks, place_label, ranked,
                       status, to_json, top_reply, with_placeholders)

MADE = Path(__file__).parent / "fixtures" / "made" / "threads"


def load(name: str) -> Thread:
    return from_json((MADE / name).read_text(encoding="utf-8"))


def by_score(t: Thread, score: int) -> Comment:
    return next(c for c in t.comments if c.score == score)


def by_author(t: Thread, author: str) -> Comment:
    return next(c for c in t.comments if c.author == author)


# ---- fold_text, moved from read_url


@pytest.mark.parametrize("text, folded", [("İstanbul", "istanbul"), ("ŞİŞLİ", "sisli"), ("Straße", "strasse"),
                                          ("ĳs", "ijs"), ("a​b", "ab"), ("Plain", "plain")])
def test_fold_text_is_the_readers_fold(text, folded):
    assert pagelib.fold_text(text) == folded
    assert read_url._fold(text) == folded  # the reader folds through the same function


# ---- the model


def test_json_round_trip():
    t = load("reddit_ipad_like.json")
    again = from_json(to_json(t))
    assert again == t
    assert isinstance(again.comments[0], Comment)


def test_from_json_refuses_an_unknown_state_or_order():
    text = to_json(load("small.json"))
    with pytest.raises(ValueError):
        from_json(text.replace('"state": "live"', '"state": "hidden"', 1))
    with pytest.raises(ValueError):
        from_json(text.replace('"order": "site"', '"order": "random"', 1))
    with pytest.raises(ValueError):
        from_json("[1, 2]")


def test_http_reply_defaults_to_no_error():
    assert HttpReply(200, {}, b"x").error == ""


# ---- placeholders and ranking


def test_deleted_parent_keeps_its_replies():
    t = with_placeholders(load("deleted_parent.json"))
    assert {c.parent_id for c in t.comments if c.author == "b"} == {"p1"}
    assert next(c for c in t.comments if c.id == "p1").state == "deleted"


def test_a_parent_not_given_becomes_a_missing_placeholder():
    t = with_placeholders(load("deleted_parent.json"))
    gone = next(c for c in t.comments if c.id == "gone")
    assert (gone.state, gone.parent_id, gone.text) == ("missing", None, "")
    assert place_label(t, by_author(t, "orphan")) == "[reply 1 of 1 to [missing], depth 1]"
    assert with_placeholders(t) == t  # adding twice adds nothing


def test_placeholders_rank_last():
    t = with_placeholders(load("deleted_parent.json"))
    top, _ = ranked(t)
    assert [c.state for c in top] == ["live", "deleted", "missing"]


def test_place_labels_rank_top_level_and_replies_apart():   # S1 E12
    t = load("reddit_ipad_like.json")
    assert place_label(t, by_score(t, 236)).startswith("[reply 1 of")
    assert place_label(t, by_score(t, 532)) == "[top 2 of 2]"


def test_reply_label_names_parent_and_its_score():           # S1 E22
    t = load("reddit_ipad_like.json")
    assert place_label(t, by_author(t, "matrixus")) == "[reply 1 of 1 to loskiarman (16), depth 2]"


def test_label_without_parent_score():                        # HN
    hn = load("hn_small.json")
    hn_reply = next(c for c in hn.comments if c.id == "r1")
    assert place_label(hn, hn_reply) == "[reply 1 of 3 to pg, depth 1]"
    assert place_label(hn, next(c for c in hn.comments if c.id == "r3")) == "[reply 3 of 3 to pg, depth 1]"


def test_site_order_wins_over_score():
    hn = load("hn_small.json")
    top, replies = ranked(hn)
    assert [c.id for c in top] == ["t1", "t2"]
    assert [c.id for c in replies["t1"]] == ["r1", "r2", "r3"]


def test_mixed_order_counts_site_ordered():
    t = load("mixed.json")
    top, _ = ranked(t)
    # the first two in the site's order as given, the rest by posting time
    assert [c.id for c in top] == ["s1", "s2", "p_early", "p_mid", "p_late"]
    assert place_label(t, next(c for c in t.comments if c.id == "p_early")) == "[top 3 of 5]"


def test_score_order_ties_go_by_time():
    t = load("reddit_ipad_like.json")
    _, replies = ranked(t)
    top_id = by_score(t, 900).id
    assert [c.score for c in replies[top_id]] == [236, 40, 40]
    assert replies[top_id][1].created < replies[top_id][2].created


# ---- counts, status, marks, top reply


def test_counts():
    t = with_placeholders(load("deleted_parent.json"))
    got = counts(t)
    assert isinstance(got, Counts)
    assert (got.top_level, got.replies, got.loaded, got.stated) == (2, 4, 6, 7)
    assert got.placeholders == {"deleted": 2, "missing": 1}
    assert got.distinct_authors == 3  # a, b, orphan; the deleted comments have no author


def test_distinct_authors_are_live_named_and_case_folded():   # review M3
    t = Thread("test", "u", "1", "t", "op", "", None, "", None,
               [Comment("a", None, "Bob", 1, "", "x", "live"), Comment("b", None, "bob", 1, "", "y", "live"),
                Comment("c", None, "[deleted]", None, "", "", "deleted"), Comment("d", None, "", 1, "", "z", "live")],
               "site")
    assert counts(t).distinct_authors == 1


def test_shortfall_is_partial():
    assert status(load("stated45_loaded28.json")) == "partial: loaded 28 of 45 the site states (archive lag or removed)"


def test_full_read_is_ok():
    assert status(load("small.json")) == "ok"
    assert status(load("hn_small.json")) == "ok"  # the site states no count: nothing to fall short of


def test_missing_placeholders_and_budget_make_a_read_partial():
    t = with_placeholders(load("deleted_parent.json"))
    assert status(t) == "partial: loaded 6 of 7 the site states (1 placeholder for comments not loaded)"
    t.cut_by_budget = True
    t.stated_count = None
    assert status(t) == "partial: loaded 6, the site states no count (1 placeholder for comments not loaded; time budget used)"


def _counted(kind: str, stated: int) -> Thread:
    comments = [Comment(f"l{i}", None, f"u{i}", 1, "", "x", "live") for i in range(3)]
    comments += [Comment(f"d{i}", None, "", None, "", "", "dead") for i in range(2)]
    return Thread("test", "u", "1", "t", "op", "", None, "", stated, comments, "site", stated_counts=kind)


@pytest.mark.parametrize("kind, stated, want", [
    ("unknown", 3, "ok"),  # live comments alone reach the stated count: enough whatever it counts
    ("unknown", 6, "partial: loaded 5 of 6 the site states (removed or hidden by the site)"),  # short whatever it counts
    ("unknown", 5, "ok (count not comparable: 3 live and 2 not live loaded; the site states 5 without saying which it counts)"),
    ("all", 5, "ok"),
    ("live", 5, "partial: loaded 3 live comments of 5 the site states (removed or hidden by the site)"),
])
def test_status_compares_like_with_like(kind, stated, want):   # review M5
    assert status(_counted(kind, stated)) == want


def test_from_json_refuses_negative_counts():   # review M8
    text = to_json(load("small.json"))
    for key in ("stated_count", "site_ordered"):
        with pytest.raises(ValueError):
            from_json(text.replace(f'"{key}": ', f'"{key}": -1, "x_{key}": ', 1))
    with pytest.raises(ValueError):
        from_json(text.replace('"stated_counts": "unknown"', '"stated_counts": "some"', 1))


def test_shortfall_of_a_live_read_names_the_site():
    t = load("stated45_loaded28.json")
    t.score_kind = "points"
    assert status(t) == "partial: loaded 28 of 45 the site states (removed or hidden by the site)"


def test_same_text_from_two_accounts_is_marked():             # S1 E10
    t = load("recession.json")
    got = marks(t)
    a = [c.id for c in t.comments if c.author == "acct_a"]
    b = [c.id for c in t.comments if c.author == "acct_b"]
    assert all("same text as acct_b" in got[i] for i in a)
    assert all("same text as acct_a" in got[i] for i in b)
    assert "same text as" not in " ".join(got.get(next(c.id for c in t.comments if c.author == "loner"), []))


def test_op_is_marked():
    t = load("reddit_ipad_like.json")
    op = next(c for c in t.comments if c.author == t.author)
    assert "OP" in marks(t)[op.id]


def test_no_phrase_marks_without_saved_real_phrases():
    assert threadlib.PHRASE_MARKS == ()  # plan deviation: marks only from phrases in saved real threads, none saved yet


def test_top_reply_is_the_first_live_ranked_reply():
    t = load("reddit_ipad_like.json")
    assert top_reply(t, by_score(t, 900)).score == 236
    assert top_reply(t, by_author(t, "matrixus")) is None
    d = with_placeholders(load("deleted_parent.json"))
    assert top_reply(d, by_author(d, "a")) is None  # its only reply is deleted


# ---- find


def test_find_counts_per_term_and_by_level():
    t = load("find_terms.json")
    f = find(t, ["fix", "patch"])
    assert isinstance(f, Found)
    assert (f.per_term, f.top_level, f.replies) == ({"fix": 2, "patch": 1}, 1, 2)
    assert f.authors == 3 and len(f.comments) == 3


def test_find_folds_case_and_accents():
    t = load("find_terms.json")
    f = find(t, ["sisli", "ISTANBUL"])
    assert f.per_term == {"sisli": 1, "ISTANBUL": 1}
    assert [c.author for c in f.comments] == ["turk"]


def test_find_skips_comments_without_text():
    t = with_placeholders(load("deleted_parent.json"))
    assert [c.id for c in find(t, ["deleted"]).comments] == ["b1"]  # x1 and the placeholders have no text


def _two(dead_text: str, state: str = "dead") -> Thread:
    return Thread("test", "https://example.org/t", "1", "t", "op", "", None, "", None,
                  [Comment("a", None, "x", 1, "", "a live comment", "live"),
                   Comment("b", None, "y", None, "", dead_text, state)], "site")


@pytest.mark.parametrize("state", ["dead", "deleted", "removed"])
def test_a_non_live_comment_with_the_word_is_found(state):   # review I2: never a false "0 matching"
    f = find(_two("the word eurobond here", state), ["eurobond"])
    assert [c.id for c in f.comments] == ["b"]
    assert f.per_term == {"eurobond": 1} and f.not_live == {state: 1}
    assert f.authors == 0  # authors are counted of live comments only


def test_find_stops_when_the_time_budget_is_used():
    t = load("big_220.json")
    f = find(t, ["fixed"], time_left=lambda: 0.0)
    assert (f.searched, f.total, f.comments) == (0, 220, [])
    full = find(t, ["fixed"])
    assert (full.searched, full.total, len(full.comments)) == (220, 220, 1)


def test_names_print_unquoted_only_when_plain_ascii():   # follow-up m2
    assert threadlib.name_of("matrixus") == "matrixus" and threadlib.name_of("a.b-c_1") == "a.b-c_1"
    assert threadlib.name_of("\u0430lpha") == '"\\u0430lpha"'
    assert threadlib.name_of("ｓ") == '"\\uff53"' and threadlib.name_of("é") == '"\\u00e9"'


# ---- tree facts and fetching (Tasks 3-4)


def test_tree_facts_give_paths_and_reply_counts():
    t = load("reddit_ipad_like.json")
    facts = threadlib.tree_facts(t)
    top, replies = ranked(t)
    assert facts[top[0].id].path == "#1" and facts[replies[top[0].id][0].id].path == "#1.1"
    assert facts[top[0].id].replies == len(replies[top[0].id])


def test_tree_facts_count_below_through_a_deleted_parent():
    t = threadlib.with_placeholders(load("deleted_parent.json"))
    facts = threadlib.tree_facts(t)
    assert facts["p1"].replies >= 1 and facts["p1"].below >= facts["p1"].replies


def _limited(status=429, headers=None, body=b""):
    return HttpReply(status, headers or {}, body)


def test_get_json_retries_once_after_the_stated_wait():
    replies = iter([_limited(headers={"retry-after": "4"}), HttpReply(200, {}, b'{"a": 1}')])
    slept = []
    assert threadlib.get_json("u", lambda u: next(replies), slept.append, lambda: 60.0, "the archive") == {"a": 1}
    assert slept == [4.0]


def test_get_json_never_waits_past_the_budget():
    slept = []
    with pytest.raises(threadlib.NotRead, match="rate limit"):
        threadlib.get_json("u", lambda u: _limited(), slept.append, lambda: 6.0, "the archive")
    assert slept == []


def test_get_json_reads_a_rate_limit_in_words():
    replies = iter([HttpReply(200, {}, b'{"error": "Timeout. Maybe slow down a bit"}')] * 2)
    with pytest.raises(threadlib.NotRead) as e:
        threadlib.get_json("u", lambda u: next(replies), lambda s: None, lambda: 60.0, "the archive")
    assert e.value.reason == "the archive refused (rate limit); after one retry"


def test_get_json_does_not_retry_a_refusal():
    calls = []
    with pytest.raises(threadlib.NotRead, match=r"refused this client \(HTTP 403\)"):
        threadlib.get_json("u", lambda u: calls.append(u) or HttpReply(403, {}, b""), lambda s: None, lambda: 60.0, "x")
    assert len(calls) == 1


def test_http_fetch_with_no_time_left_asks_nothing(monkeypatch):
    monkeypatch.setattr(pagelib, "_get", lambda *a, **k: (_ for _ in ()).throw(AssertionError("asked")))
    assert threadlib.http_fetch(lambda: 0.5)("https://example.org/").error == "time budget used"
