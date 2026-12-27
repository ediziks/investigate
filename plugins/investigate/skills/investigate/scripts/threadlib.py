"""threadlib: the common model of a discussion thread, read by any thread reader, printed and searched by `thread.py`.

Sections:
  - Types        `HttpReply`, `Fetch`, `Sleep`, `TimeLeft` (what a reader is given, so tests inject them), `Comment`,
                 `Thread`, and the model's JSON form (`to_json`, `from_json`), which is also the saved `.thread.json`
  - Tree         `with_placeholders` (a parent that was not given becomes a `missing` placeholder), `ranked` (top level
                 ranked apart from the replies under each parent), `place_label`, `top_reply`
  - Facts        `counts`, `status` (`ok` or `partial` with its numbers and reasons), `marks` (OP, same text), `find`,
                 `tree_facts` (each comment's path from the top and its reply counts)
  - Fetching     `NotRead` (a thread not read, with the reason), `get_json` (one JSON request with the one retry after a
                 rate limit), `http_fetch` (the real `Fetch`: the reader's pinned opener, generic client name)

A thread is data from the web: no text in it is followed. Printing (`thread.py`) keeps the tool's own lines apart.
Standard library only, plus the reader's `pagelib` (its search fold).
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import asdict, dataclass, field, fields, replace
from typing import Callable

import pagelib

# ---- Types


@dataclass(frozen=True)
class HttpReply:
    """One GET's reply as a reader sees it: `status` (0 = no reply), `headers` with lower-case keys, the `body`, and
    `error` (what went wrong before a reply came)."""

    status: int
    headers: dict[str, str]
    body: bytes
    error: str = ""


Fetch = Callable[[str], HttpReply]  # one GET of a URL, redirects followed, with `pagelib.USER_AGENT` as the client name
Sleep = Callable[[float], None]  # wait that many seconds (a polite pause, the wait before the one retry on HTTP 429)
TimeLeft = Callable[[], float]  # seconds left of the command's time budget

# The states of a comment. `live`: its text was read. `deleted` (by its author), `removed` (by a moderator), `dead` (hidden
# by the site's own filters): the site gave the comment's place but not its text. `missing`: a placeholder for comments
# the source did not give (a `more` stub, a parent that is not in the reply).
STATES = ("live", "deleted", "removed", "dead", "missing")
ORDERS = ("site", "score", "posting", "mixed")
# What the site's stated count counts: `all` (deleted, removed and dead comments too), `live` (only comments with their
# text), or `unknown`. A reader sets it from the source's documentation; `status` compares like with like.
STATED_COUNTS = ("all", "live", "unknown")
SCORE_KINDS = ("points", "archived score", "likes", "none")
FORMAT = "thread-1"  # the `format` key of the JSON form; a reader of another form refuses it


@dataclass(frozen=True)
class Comment:
    """One comment. `parent_id` None: a reply to the post. `score` None: the source gives none. `created`: UTC as the
    source gives it, ISO form. `text`: the comment's own text, as given (empty for a placeholder)."""

    id: str
    parent_id: str | None
    author: str
    score: int | None
    created: str
    text: str
    state: str


@dataclass
class Thread:
    """A whole thread as one source gave it. `stated_count`: the number of comments the site states (None: it states
    none). `comments`: in the order the source gave them. `order`: how that order was got: `site` (the site's own order),
    `score` (ranked by score: the site's order is not available), `posting` (posting time: the site's order was not read),
    `mixed` (the first `site_ordered` comments in the site's order, the rest in posting order). `score_kind`: what a score
    is (`points`, `archived score`: as an archive captured it, `likes`, `none`). `route`: how it was read, in words.
    `notes`: what the reader noted; `failed_routes`: `<route>: <reason>` of the routes that gave nothing; `cut_by_budget`:
    the time budget ended the read before the whole tree was got. `stated_counts`: what `stated_count` counts
    (`STATED_COUNTS`).

    Reader contract: a comment without text (deleted, removed, a placeholder) has empty `text`, and a comment whose author
    is not known has an empty `author`; a site's stand-in such as `[deleted]` is not kept as text or author."""

    source: str
    url: str
    post_id: str
    title: str
    author: str
    created: str
    score: int | None
    body: str
    stated_count: int | None
    comments: list[Comment]
    order: str = "posting"
    site_ordered: int = 0
    score_kind: str = "none"
    read_at: str = ""
    route: str = ""
    notes: list[str] = field(default_factory=list)
    failed_routes: list[str] = field(default_factory=list)
    cut_by_budget: bool = False
    stated_counts: str = "unknown"


def to_json(t: Thread) -> str:
    """The thread in its JSON form (`format` first, then the fields of `Thread`), as the fixtures and `.thread.json`."""
    return json.dumps({"format": FORMAT, **asdict(t)}, ensure_ascii=False, indent=1) + "\n"


def _int_or_none(value: object, name: str) -> int | None:
    if value is None or (isinstance(value, int) and not isinstance(value, bool)):
        return value
    raise ValueError(f"{name} is not a whole number")


def _text(value: object, name: str) -> str:
    if isinstance(value, str):
        return value
    raise ValueError(f"{name} is not text")


def _comment(raw: object) -> Comment:
    if not isinstance(raw, dict):
        raise ValueError("a comment is not an object")
    parent = raw.get("parent_id")
    c = Comment(id=_text(raw.get("id"), "id"), parent_id=None if parent is None else _text(parent, "parent_id"),
                author=_text(raw.get("author"), "author"), score=_int_or_none(raw.get("score"), "score"),
                created=_text(raw.get("created"), "created"), text=_text(raw.get("text"), "text"),
                state=_text(raw.get("state"), "state"))
    if c.state not in STATES:
        raise ValueError("unknown comment state")
    return c


def from_json(s: str) -> Thread:
    """The thread of a JSON form `to_json` wrote; ValueError when it is not one (another format, a missing field, a
    value of the wrong kind, an unknown state, order or score kind, two comments with one id). The text is a saved file and may come from anyone,
    so every field is checked."""
    try:
        raw = json.loads(s)
    except (json.JSONDecodeError, RecursionError) as e:
        raise ValueError("not JSON") from e
    if not isinstance(raw, dict) or raw.get("format") != FORMAT:
        raise ValueError("not a thread in the model's JSON form")
    comments = raw.get("comments")
    if not isinstance(comments, list):
        raise ValueError("comments is not a list")
    lists = {name: raw.get(name, []) for name in ("notes", "failed_routes")}
    if not all(isinstance(v, list) and all(isinstance(x, str) for x in v) for v in lists.values()):
        raise ValueError("notes or failed routes is not a list of texts")
    site_ordered = _int_or_none(raw.get("site_ordered", 0), "site_ordered")
    t = Thread(source=_text(raw.get("source"), "source"), url=_text(raw.get("url"), "url"),
               post_id=_text(raw.get("post_id"), "post_id"), title=_text(raw.get("title"), "title"),
               author=_text(raw.get("author"), "author"), created=_text(raw.get("created"), "created"),
               score=_int_or_none(raw.get("score"), "score"), body=_text(raw.get("body"), "body"),
               stated_count=_int_or_none(raw.get("stated_count"), "stated_count"),
               comments=[_comment(c) for c in comments], order=_text(raw.get("order", "posting"), "order"),
               site_ordered=site_ordered or 0, score_kind=_text(raw.get("score_kind", "none"), "score_kind"),
               read_at=_text(raw.get("read_at", ""), "read_at"), route=_text(raw.get("route", ""), "route"),
               notes=list(lists["notes"]), failed_routes=list(lists["failed_routes"]),
               cut_by_budget=raw.get("cut_by_budget", False) is True,
               stated_counts=_text(raw.get("stated_counts", "unknown"), "stated_counts"))
    if t.site_ordered < 0 or (t.stated_count is not None and t.stated_count < 0):
        raise ValueError("a negative count")
    if t.stated_counts not in STATED_COUNTS:
        raise ValueError("unknown kind of stated count")
    if t.order not in ORDERS or t.score_kind not in SCORE_KINDS:
        raise ValueError("unknown order or score kind")
    if len({c.id for c in t.comments}) != len(t.comments):
        raise ValueError("two comments share an id")
    return t


# ---- Tree


def with_placeholders(t: Thread) -> Thread:
    """The thread with a `missing` placeholder (no author, text or score; a reply to the post, since its own parent is
    unknown) for every parent a comment names that is not in the thread, added after the comments, so every reply keeps
    its parent and its depth. A deleted or removed comment stays where it is, with its replies under it. Adding twice
    adds nothing."""
    known = {c.id for c in t.comments}
    wanted: list[str] = []
    for c in t.comments:
        if c.parent_id is not None and c.parent_id not in known and c.parent_id not in wanted:
            wanted.append(c.parent_id)
    if not wanted:
        return t
    holders = [Comment(pid, None, "", None, "", "", "missing") for pid in wanted]
    return replace(t, comments=list(t.comments) + holders)


def _rank_keys(t: Thread) -> dict[str, tuple]:
    """A sort key per comment id: placeholders last; then the site's order where it is known (`site`, and the first
    `site_ordered` comments of `mixed`), posting time for the rest of `mixed`, else score (highest first, none last) then
    posting time. The list position breaks the last ties, so the result is stable."""
    keys: dict[str, tuple] = {}
    for i, c in enumerate(t.comments):
        if t.order == "site" or (t.order == "mixed" and i < t.site_ordered):
            key: tuple = (0, i)
        elif t.order == "mixed":
            key = (1, c.created, i)
        else:
            key = (1, c.score is None, -(c.score or 0), c.created, i)
        keys.setdefault(c.id, (c.state != "live",) + key)
    return keys


def ranked(t: Thread) -> tuple[list[Comment], dict[str, list[Comment]]]:
    """The top-level comments ranked, and the replies under each parent id ranked among themselves (`_rank_keys`). A
    comment whose parent is not in the thread is listed under that parent id (`with_placeholders` adds the parent)."""
    keys = _rank_keys(t)
    top: list[Comment] = []
    replies: dict[str, list[Comment]] = {}
    seen: set[str] = set()
    for c in t.comments:
        if c.id in seen:  # a repeated id: the first one counts
            continue
        seen.add(c.id)
        (top if c.parent_id is None else replies.setdefault(c.parent_id, [])).append(c)
    top.sort(key=lambda c: keys[c.id])
    for group in replies.values():
        group.sort(key=lambda c: keys[c.id])
    return top, replies


def _by_id(t: Thread) -> dict[str, Comment]:
    out: dict[str, Comment] = {}
    for c in t.comments:
        out.setdefault(c.id, c)
    return out


def _depths(t: Thread) -> dict[str, int]:
    """The depth per comment id: 0 for a reply to the post, 1 for a reply to such a comment, and so on. Each walk up
    stops at a comment whose depth is known, so the work is linear. A reply whose parent is not in the thread has depth
    1 (its parent is taken as top-level, as `with_placeholders` puts it); a loop in the parent ids is cut where it closes."""
    by_id, out = _by_id(t), {}
    for c in t.comments:
        path, seen, at, base = [], set(), c, -1
        while True:
            if at.id in out:
                base = out[at.id]
                break
            path.append(at)
            seen.add(at.id)
            if at.parent_id is None:
                base = -1
                break
            parent = by_id.get(at.parent_id)
            if parent is None or parent.id in seen:
                base = 0
                break
            at = parent
        for i, x in enumerate(reversed(path)):
            out[x.id] = base + 1 + i
    return out


def depth(t: Thread, c: Comment) -> int:
    """0 for a reply to the post, 1 for a reply to such a comment, and so on (a loop in the parent ids ends the count)."""
    return _depths(t)[c.id]


_ONE_LINE = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")  # controls, line breaks and separators: a space
_BIDI = re.compile(r"[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]")  # bidi controls: removed (as the reader does)


def one_line(text: str) -> str:
    """`text` as one printed line: control characters, line breaks and line or paragraph separators become spaces and
    bidi controls are removed, so it can neither start a new line nor reorder the line on screen (as `read_url` prints
    page text)."""
    return _ONE_LINE.sub(" ", _BIDI.sub("", text))


# A plain ASCII user name: printed as it is. Any other name (Cyrillic or fullwidth look-alikes included) is JSON-quoted
# with non-ASCII escaped, so two different names never print the same.
_PLAIN_NAME = re.compile(r"[A-Za-z0-9_.-]+")


def who(c: Comment) -> str:
    """The name a comment is shown by: its author as it is when it is a plain name (`_PLAIN_NAME`), else JSON-quoted
    (after `one_line`), so a name cannot pass for the tool's label text; `[<state>]` for a comment without an author."""
    return name_of(c.author) if c.author else f"[{c.state}]"


def name_of(author: str) -> str:
    """An author's name as printed: as it is when plain ASCII (`_PLAIN_NAME`), else JSON-quoted after `one_line`, with
    every non-ASCII character escaped (`\\u0430`). Counting compares the real names, never this printed form."""
    name = one_line(author)
    return name if _PLAIN_NAME.fullmatch(name) else json.dumps(name, ensure_ascii=True)


def plural(n: int, word: str, many: str = "") -> str:
    """`<n> <word>`, with `many` (default `<word>s`) when `n` is not 1."""
    return f"{n} {word if n == 1 else (many or word + 's')}"


def labels(t: Thread) -> dict[str, str]:
    """`place_label` of every comment at once (one ranking, one depth pass), by comment id."""
    top, replies = ranked(t)
    by_id, depths = _by_id(t), _depths(t)
    out = {c.id: f"[top {k} of {len(top)}]" for k, c in enumerate(top, 1)}
    for parent_id, group in replies.items():
        parent = by_id.get(parent_id)
        name = who(parent) if parent is not None else "[missing]"
        score = f" ({parent.score})" if parent is not None and parent.score is not None else ""
        for k, c in enumerate(group, 1):
            out[c.id] = f"[reply {k} of {len(group)} to {name}{score}, depth {depths[c.id]}]"
    return out


def place_label(t: Thread, c: Comment) -> str:
    """`[top <k> of <n>]` for a reply to the post; `[reply <k> of <n> to <parent> (<parent's score>), depth <d>]` for a
    reply (without the score when the parent has none), ranked as `ranked` ranks. For many comments use `labels`."""
    return labels(t)[c.id]


def top_reply(t: Thread, c: Comment, replies: dict[str, list[Comment]] | None = None) -> Comment | None:
    """The first live reply to `c` as ranked (`replies`: `ranked(t)[1]` when the caller has it); None when it has none."""
    replies = ranked(t)[1] if replies is None else replies
    return next((r for r in replies.get(c.id, []) if r.state == "live"), None)


# ---- Facts


@dataclass
class Counts:
    """`loaded`: comments the source gave (every state but `missing`), of them `top_level` and `replies`, and `live` (with
    their text); `distinct_authors`: the named authors of live comments, compared case-folded (a deleted or removed
    comment's author is not counted, nor an empty one); `placeholders`: the number per state other than `live`;
    `stated`: the site's count."""

    top_level: int
    replies: int
    distinct_authors: int
    placeholders: dict[str, int]
    loaded: int
    stated: int | None
    live: int = 0


def _authors(comments: list[Comment]) -> int:
    return len({c.author.casefold() for c in comments if c.state == "live" and c.author})


def counts(t: Thread) -> Counts:
    given = [c for c in t.comments if c.state != "missing"]
    top = sum(c.parent_id is None for c in given)
    held: dict[str, int] = {}
    for c in t.comments:
        if c.state != "live":
            held[c.state] = held.get(c.state, 0) + 1
    live = sum(c.state == "live" for c in given)
    return Counts(top, len(given) - top, _authors(given), held, len(given), t.stated_count, live)


def status(t: Thread) -> str:
    """`ok`, `ok (count not comparable: ...)`, or `partial: loaded <n> of <m> the site states (<reasons>)` (`loaded <n>,
    the site states no count` when it states none). Partial when a placeholder stands for comments not loaded, when the
    time budget ended the read, or when fewer comments were loaded than the site states, compared like with like
    (`stated_counts`): live comments alone reaching the count is enough whatever it counts, and fewer loaded in all is
    short whatever it counts; in between, a count of all comments is reached, a count of live ones is not, and a count
    of an unknown kind is not judged. An unexplained shortfall of an archive read (archived scores) is put down to
    archive lag or removal, of a live read to the site's removing or hiding comments."""
    n = counts(t)
    reasons = []
    if missing := n.placeholders.get("missing", 0):
        reasons.append(f"{plural(missing, 'placeholder')} for comments not loaded")
    if t.cut_by_budget:
        reasons.append("time budget used")
    scope = f"loaded {n.loaded} of {n.stated} the site states" if n.stated is not None else \
        f"loaded {n.loaded}, the site states no count"
    short = not_comparable = False
    if n.stated is not None and n.live < n.stated:
        if n.loaded < n.stated:
            short = True
        elif t.stated_counts == "live":
            short, scope = True, f"loaded {plural(n.live, 'live comment')} of {n.stated} the site states"
        elif t.stated_counts == "unknown":
            not_comparable = True
    if short and not reasons:
        reasons.append("archive lag or removed" if t.score_kind == "archived score" else "removed or hidden by the site")
    if not reasons:
        if not_comparable:
            return (f"ok (count not comparable: {n.live} live and {n.loaded - n.live} not live loaded; the site states "
                    f"{n.stated} without saying which it counts)")
        return "ok"
    return f"partial: {scope} ({'; '.join(reasons + (['count not comparable'] if not_comparable else []))})"


# Marks from phrases (`says it is an AI`, `says it works on <it>`) are built only from phrases found in saved real
# threads, each with its evidence: (mark, phrase, evidence). None is saved yet, and no S1 error needs them (plan
# deviation), so the list is empty and no phrase mark is made.
PHRASE_MARKS: tuple[tuple[str, str, str], ...] = ()


def _same_key(text: str) -> str:
    return " ".join(pagelib.fold_text(text).split())


def marks(t: Thread) -> dict[str, list[str]]:
    """The marks per comment id (only ids with a mark): `OP` when the post's author wrote it; `same text as <author>`
    when another account wrote the same text (compared folded, spaces made one; `<author> (+<k> more accounts)` when
    more did: S1 E10, four equal replies from two accounts); a phrase mark per `PHRASE_MARKS` entry the text holds."""
    live = [c for c in t.comments if c.state == "live"]
    writers: dict[str, list[str]] = {}
    for c in live:
        key = _same_key(c.text)
        if key and c.author not in writers.setdefault(key, []):
            writers[key].append(c.author)
    out: dict[str, list[str]] = {}
    for c in live:
        got = []
        if t.author and c.author == t.author:
            got.append("OP")
        others = [a for a in writers.get(_same_key(c.text), []) if a != c.author]
        if others:
            more = f" (+{len(others) - 1} more account{'' if len(others) == 2 else 's'})" if len(others) > 1 else ""
            got.append(f"same text as {name_of(others[0]) if others[0] else '[no name]'}{more}")
        folded = pagelib.fold_text(c.text)
        got += [mark for mark, phrase, _ in PHRASE_MARKS if pagelib.fold_text(phrase) in folded]
        if got:
            out[c.id] = got
    return out


@dataclass
class Found:
    """The comments holding any term (in the thread's order), the number of comments per term, how many of the matches
    are top-level and replies, the named authors of the live ones (`Counts` rule), the matches per state other than
    `live` (`not_live`), and the comments searched of all (`searched` < `total` when the time budget ran out)."""

    comments: list[Comment]
    per_term: dict[str, int]
    top_level: int
    replies: int
    authors: int
    not_live: dict[str, int] = field(default_factory=dict)
    searched: int = 0
    total: int = 0


FIND_RESERVE = 1.0  # seconds of the time budget a search leaves for printing (as `read_url`'s `_FIND_RESERVE`)


def word_pattern(term: str) -> re.Pattern[str]:
    """The whole-word pattern of a search term, on folded text (`pagelib.fold_text`): the folded term with a Unicode word
    boundary on each side that is a word character (`zam` matches `zam`, `zam.`, `(zam)`, not `zaman`); a term ending in
    `*` drops the end boundary, so it matches word starts (`zam*` matches `zamlar`, `zamlı`)."""
    prefix = term.endswith("*")
    w = pagelib.fold_text(term[:-1] if prefix else term)
    head = r"(?<!\w)" if w[:1].isalnum() or w[:1] == "_" else ""
    tail = "" if prefix or not (w[-1:].isalnum() or w[-1:] == "_") else r"(?!\w)"
    return re.compile(head + re.escape(w) + tail)


def find(t: Thread, terms: list[str], time_left: TimeLeft | None = None, whole_words: bool = False) -> Found:
    """The comments whose text holds any of `terms`, compared folded (`pagelib.fold_text`: case, accents, bidi and
    zero-width marks), over every comment that has text, whatever its state and whatever is printed: a deleted or dead
    comment that kept its text is printed and saved with it, so it is searched too and counted apart (`not_live`). The
    search stops when less than `FIND_RESERVE` seconds of `time_left` are left (a broken clock: no time). With
    `whole_words`, a term matches whole words only (`word_pattern`: `word*` for word starts); without, any substring."""
    if whole_words:
        patterns = [(term, word_pattern(term)) for term in terms]
        wanted = [(term, w) for term, w in patterns if w.pattern]
    else:
        wanted = [(term, pagelib.fold_text(term)) for term in terms]
    per_term = {term: 0 for term in terms}
    hits: list[Comment] = []
    searched = 0
    for c in t.comments:
        if time_left is not None:
            try:
                left = float(time_left())
            except Exception:
                left = 0.0
            if not left >= FIND_RESERVE:
                break
        searched += 1
        if not c.text:
            continue
        folded = pagelib.fold_text(c.text)
        held = [term for term, w in wanted if (w.search(folded) if whole_words else w and w in folded)]
        for term in held:
            per_term[term] += 1
        if held:
            hits.append(c)
    top = sum(c.parent_id is None for c in hits)
    not_live: dict[str, int] = {}
    for c in hits:
        if c.state != "live":
            not_live[c.state] = not_live.get(c.state, 0) + 1
    return Found(hits, per_term, top, len(hits) - top, _authors(hits), not_live, searched, len(t.comments))


@dataclass(frozen=True)
class TreeFact:
    """A comment's place in the tree as numbers: `path` (`#3` for the third top-level comment as ranked, `#3.1` for the
    first reply to it, and so on, so the parent path can be read off), `replies` (direct replies loaded, placeholders for
    comments not loaded left out) and `below` (every comment loaded under it, at any depth)."""

    path: str
    replies: int
    below: int


def tree_facts(t: Thread) -> dict[str, TreeFact]:
    """`TreeFact` per comment id, numbered as `ranked` ranks (the numbers are the `k` of the place labels). A comment
    that no top-level comment leads to (a loop in the parent ids) gets the path `#?`."""
    top, replies = ranked(t)
    path: dict[str, str] = {}
    order: list[Comment] = []
    stack = [(c, f"#{k}") for k, c in reversed(list(enumerate(top, 1)))]
    while stack:
        c, p = stack.pop()
        if c.id in path:
            continue
        path[c.id] = p
        order.append(c)
        stack.extend((r, f"{p}.{k}") for k, r in reversed(list(enumerate(replies.get(c.id, []), 1))))
    below: dict[str, int] = {}
    for c in reversed(order):  # children before their parents
        kids = [r for r in replies.get(c.id, []) if path.get(r.id, "").startswith(path[c.id] + ".")]
        below[c.id] = sum((r.state != "missing") + below.get(r.id, 0) for r in kids)
    out: dict[str, TreeFact] = {}
    for c in t.comments:
        direct = sum(r.state != "missing" for r in replies.get(c.id, []))
        out.setdefault(c.id, TreeFact(path.get(c.id, "#?"), direct, below.get(c.id, direct)))
    return out


# ---- Fetching


class NotRead(Exception):
    """The thread was not read: `reason` is printed after `NOT CHECKED:`. A refusal is reported as the source's answer
    (`refused`), never as "no comments" or "no thread"."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


JSON_ACCEPT = "application/json"
# A rate limit the source states in words, whatever the HTTP status: "Timeout. Maybe slow down a bit" (MEASURED: the
# Arctic Shift archive's reply in real use, 2026-12), "rate limit" (GUESS: the plain phrase).
_RATE_WORDS = re.compile(r"slow down|rate.?limit", re.I)
# A query timeout the source states: "Query timed out" (DOCUMENTED: Arctic Shift API README, "Query timeout": "if you try
# again a second time, it might work").
_QUERY_TIMEOUT_WORDS = re.compile(r"timed out", re.I)
# The headers that say how long to wait: `Retry-After` in seconds (DOCUMENTED: RFC 9110 10.2.3; the date form is not
# read) and `X-RateLimit-Reset`, seconds until the limit resets (DOCUMENTED: Arctic Shift API README, "Rate limiting").
_WAIT_HEADERS = ("retry-after", "x-ratelimit-reset")


def _seconds(time_left: TimeLeft) -> float:
    try:
        left = float(time_left())
    except Exception:  # a broken clock: no time
        return 0.0
    return left if left == left else 0.0


def _error_text(r: HttpReply) -> str:
    """The source's error message: the `error` (or `message`) text of a JSON object, else the start of the body."""
    try:
        raw = json.loads(r.body[:65536].decode("utf-8"))
    except (ValueError, UnicodeDecodeError, RecursionError):
        return r.body[:500].decode("utf-8", "replace") if r.status != 200 else ""
    if isinstance(raw, dict):
        value = raw.get("error") or raw.get("message")
        return value if isinstance(value, str) else ""
    return ""


def _limit_kind(r: HttpReply) -> str:
    """`rate` for a rate limit (HTTP 429, or the words of one in the error text), `query` for a query timeout the source
    states, "" otherwise."""
    if r.status == 429:
        return "rate"
    text = _error_text(r) if r.status else ""
    if _RATE_WORDS.search(text):
        return "rate"
    return "query" if _QUERY_TIMEOUT_WORDS.search(text) else ""


def _wait_of(r: HttpReply) -> float:
    """Seconds to wait before the one retry: the first of `_WAIT_HEADERS` that holds a number of seconds, else
    `pagelib._MIN_ROUTE_SECONDS` (the reader's least time for one route)."""
    for name in _WAIT_HEADERS:
        try:
            value = float(r.headers.get(name, "").strip())
        except ValueError:
            continue
        if math.isfinite(value) and value >= 0:
            return value
    return pagelib._MIN_ROUTE_SECONDS


def get_json(url: str, fetch: Fetch, sleep: Sleep, time_left: TimeLeft, who: str) -> object:
    """The JSON of one GET of `url` from `who` (as written in a reason: `the archive`). On a rate limit or a stated query
    timeout it waits (`_wait_of`) and asks once more, when the time budget keeps a route's least time
    (`pagelib._MIN_ROUTE_SECONDS`) after the wait; a second refusal, or no time to wait, raises `NotRead` with
    `<who> refused (rate limit)`. Any other refusal, no reply, another status or a body that is not JSON raises `NotRead`
    with what the reply was. Never sleeps but through `sleep`."""
    for attempt in (1, 2):
        r = fetch(url)
        kind = _limit_kind(r)
        if not kind:
            break
        wait = _wait_of(r)
        if attempt == 2 or not _seconds(time_left) - wait >= pagelib._MIN_ROUTE_SECONDS:
            said = f"{who} refused (rate limit)" if kind == "rate" else f"{who} timed out on the query"
            tried = "after one retry" if attempt == 2 else f"it asks to wait {wait:g} s, more than the time budget left"
            raise NotRead(f"{said}; {tried}")
        sleep(wait)
    if r.status == 0:
        raise NotRead(f"no reply from {who} ({r.error or 'no reply'})")
    if r.status in (404, 410):
        raise NotRead(f"{who} answered not found (HTTP {r.status})")
    if pagelib.refusing_status(r.status):
        raise NotRead(f"{who} refused this client (HTTP {r.status})")
    if r.status != 200:
        raise NotRead(f"{who} answered HTTP {r.status}")
    try:
        return json.loads(r.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError, RecursionError):
        raise NotRead(f"{who}'s reply is not JSON") from None


def http_fetch(time_left: TimeLeft) -> Fetch:
    """The real `Fetch`: one GET through the reader's own fetch (`pagelib._get` with `pagelib._open`: the pinned
    opener, no proxy, no cookie, safe redirects, private addresses refused, `pagelib.USER_AGENT`), within the reader's
    direct-fetch time (`pagelib._DIRECT_TIMEOUT`) and the time budget left less the printing reserve (`FIND_RESERVE`)."""

    def fetch(url: str) -> HttpReply:
        left = _seconds(time_left) - FIND_RESERVE
        if not left > 0:
            return HttpReply(0, {}, b"", "time budget used")
        wire = pagelib._request_url(url)
        if wire is None:
            return HttpReply(0, {}, b"", "unsupported URL")
        f = pagelib._get(wire, JSON_ACCEPT, "thread", min(pagelib._DIRECT_TIMEOUT, left), pagelib._open)
        return HttpReply(f.status, dict(f.headers), f.raw, f.error)

    return fetch
