"""thread_reddit: read one Reddit thread whole through the Arctic Shift archive, for `thread.py`.

Sections:
  - Addresses    `post_id_from` (a comments link, `redd.it/<id>`, a bare id), `resolve_share` (a `/s/` share link: one
                 request through `first_reply`, no redirect followed)
  - The tree     `parse_tree` (the archive's comment tree, nested replies and `more` stubs, into the thread model)
  - The read     `read` (the post record and the whole tree, two requests, one retry after a rate limit),
                 `read_address` (what `thread.py` calls)

The archive is a documented public API (https://github.com/ArthurHeitmann/arctic_shift/blob/master/api/README.md),
asked one request at a time with the reader's generic client name. A refusal ends the read: it is reported as the
archive's answer (`the archive refused ...`), never as "no comments".

Standard library only, plus the reader's modules.
"""

from __future__ import annotations

import re
import urllib.parse
from datetime import datetime, timezone

import first_reply
import threadlib
from threadlib import Comment, Fetch, NotRead, Sleep, Thread, TimeLeft

API = "https://arctic-shift.photon-reddit.com/api"
# DOCUMENTED (the API README, "Comments tree": `limit` 1-25000, "Something like 9999 returns all comments").
TREE_LIMIT = 9999
ROUTE = "reddit through the Arctic Shift archive"
ROUTE_KEY = "arctic-shift"  # the route name in the saved copies' key and index row
WHO = "the archive"
# DOCUMENTED (the API README, "Upvotes count and number of comments": data is archived when posted and updated after
# roughly 36 hours).
LAG_NOTE = ("the archive captures a comment when it is posted and updates scores and counts after about 36 hours, so "
            "scores and the newest comments can lag the site")
_STAND_INS = {"[deleted]": "deleted", "[removed]": "removed"}  # the site's text in place of a deleted or removed body
_ID = re.compile(r"[a-z0-9]{1,13}")  # a base36 post id (lower case; Reddit's ids are case-insensitive)
_HOSTS = re.compile(r"(?:[a-z0-9-]+\.)*reddit\.com")


# ---- Addresses


def post_id_from(address: str) -> str | None:
    """The post id of a comments link (`/r/<sub>/comments/<id>/...`, `/comments/<id>`), a `redd.it/<id>` link, or a bare
    id; None for anything else (a share link needs `resolve_share`)."""
    a = address.strip()
    if _ID.fullmatch(a.lower()):
        return a.lower()
    try:
        parts = urllib.parse.urlsplit(a)
        host = (parts.hostname or "").lower()
    except ValueError:
        return None
    segs = [s for s in parts.path.split("/") if s]
    if host == "redd.it" and len(segs) == 1:
        found = segs[0]
    elif _HOSTS.fullmatch(host) and "comments" in segs and segs.index("comments") + 1 < len(segs):
        found = segs[segs.index("comments") + 1]
    else:
        return None
    return found.lower() if _ID.fullmatch(found.lower()) else None


def is_share_link(address: str) -> bool:
    try:
        parts = urllib.parse.urlsplit(address.strip())
        return bool(_HOSTS.fullmatch((parts.hostname or "").lower())) and \
            bool(re.fullmatch(r"/r/[^/]+/s/[A-Za-z0-9]+/?", parts.path))
    except ValueError:
        return False


def resolve_share(address: str, ask) -> tuple[str | None, str]:
    """The post id a share link points to, and a note. One GET through `first_reply.check` (no redirect followed): the id
    is the segment after `comments` in the redirect's target on a Reddit host. Otherwise `(None, "share link not resolved:
    <the reply's word>")`; a refusal is the site's reply (`refused`), never "blocked"."""
    result = first_reply.check(address, ask, follow=False)
    if result.kind == "redirect" and result.target:
        try:
            host = (urllib.parse.urlsplit(result.target).hostname or "").lower()
        except ValueError:
            host = ""
        segs = first_reply.segments(result.target)
        if _HOSTS.fullmatch(host) and "comments" in segs and segs.index("comments") + 1 < len(segs):
            found = segs[segs.index("comments") + 1].lower()
            if _ID.fullmatch(found):
                return found, f"share link points to post {found}"
        return None, "share link not resolved: it points to no Reddit post"
    return None, f"share link not resolved: {result.kind}"


# ---- The tree


def _when(value: object) -> str:
    """A Unix time as `YYYY-MM-DDTHH:MMZ`; "" when it is not one."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return ""
    try:
        return datetime.fromtimestamp(value, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    except (OverflowError, OSError, ValueError):
        return ""


def _bare(fullname: object) -> str | None:
    """`t1_abc` -> `abc`; a post (`t3_...`) or nothing -> None."""
    if not isinstance(fullname, str) or fullname.startswith("t3_") or not fullname:
        return None
    return fullname.split("_", 1)[1] if fullname[:3] in ("t1_",) else fullname


def _score(value: object) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _comment(d: dict) -> Comment:
    body = d.get("body") if isinstance(d.get("body"), str) else ""
    author = d.get("author") if isinstance(d.get("author"), str) else ""
    state = _STAND_INS.get(body.strip(), "live")
    return Comment(id=str(d.get("id", "")), parent_id=_bare(d.get("parent_id")),
                   author="" if author in _STAND_INS else author, score=_score(d.get("score")),
                   created=_when(d.get("created_utc")), text="" if state != "live" else body, state=state)


def parse_tree(payload: object, post_id: str) -> list[Comment]:
    """Every comment of the archive's tree (`{"data": [<t1 or more>, ...]}`, replies under `replies.data.children`, `""`
    on a leaf), in tree order (each comment, then its replies). A `[deleted]` or `[removed]` body becomes a placeholder
    of that state, and a `[deleted]` author an empty one. A `more` stub becomes one `missing` placeholder per id it lists
    (one for the stub when it lists none), under the stub's parent. Walked without recursion; a repeated id is kept once.
    NotRead when the payload is not a tree."""
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise NotRead(f"{WHO}'s reply is not a comment tree")
    out: list[Comment] = []
    seen: set[str] = set()
    stack = list(reversed(payload["data"]))
    while stack:
        node = stack.pop()
        if not isinstance(node, dict) or not isinstance(node.get("data"), dict):
            continue
        d = node["data"]
        if node.get("kind") == "more":
            parent = _bare(d.get("parent_id"))
            ids = [i for i in d.get("children") or [] if isinstance(i, str) and i] or [f"more-{d.get('id', len(out))}"]
            for i in ids:
                if i not in seen:
                    seen.add(i)
                    out.append(Comment(i, parent, "", None, "", "", "missing"))
            continue
        c = _comment(d)
        if not c.id or c.id in seen:
            continue
        seen.add(c.id)
        out.append(c)
        replies = d.get("replies")
        kids = replies.get("data", {}).get("children") if isinstance(replies, dict) and \
            isinstance(replies.get("data"), dict) else None
        if isinstance(kids, list):
            stack.extend(reversed(kids))
    return out


# ---- The read


def read(post_id: str, fetch: Fetch, sleep: Sleep, time_left: TimeLeft) -> Thread:
    """The thread of `post_id`: the archive's post record (`posts/ids`) and its whole comment tree
    (`comments/tree?link_id=<id>&limit=TREE_LIMIT`), one request at a time, each with the one retry after a rate limit
    (`threadlib.get_json`). Ordered by archived score (the site's order is not in the archive). NotRead when a request
    is refused or fails, or when the archive holds neither the post nor any comment."""
    posts = threadlib.get_json(f"{API}/posts/ids?ids={post_id}", fetch, sleep, time_left, WHO)
    tree = threadlib.get_json(f"{API}/comments/tree?link_id={post_id}&limit={TREE_LIMIT}", fetch, sleep, time_left, WHO)
    comments = parse_tree(tree, post_id)
    rows = posts.get("data") if isinstance(posts, dict) else None
    post = rows[0] if isinstance(rows, list) and rows and isinstance(rows[0], dict) else None
    if post is None and not comments:
        raise NotRead(f"{WHO} holds no post {post_id} and no comment on it (a wrong id, or a post not archived yet)")
    notes = [LAG_NOTE]
    if post is None:
        post = {}
        notes.append(f"{WHO} holds the comments but not the post record")
    body = post.get("selftext") if isinstance(post.get("selftext"), str) else ""
    if body.strip() in _STAND_INS:
        notes.append(f"the post's text is {body.strip()}")
        body = ""
    author = post.get("author") if isinstance(post.get("author"), str) else ""
    permalink = post.get("permalink") if isinstance(post.get("permalink"), str) else ""
    url = f"https://www.reddit.com{permalink}" if permalink.startswith("/r/") else f"https://www.reddit.com/comments/{post_id}/"
    return Thread(source="reddit", url=url, post_id=post_id,
                  title=post.get("title") if isinstance(post.get("title"), str) else "",
                  author="" if author in _STAND_INS else author, created=_when(post.get("created_utc")),
                  score=_score(post.get("score")), body=body, stated_count=_score(post.get("num_comments")),
                  comments=comments, order="score", score_kind="archived score", route=ROUTE, notes=notes,
                  stated_counts="all")


def read_address(address: str, fetch: Fetch, sleep: Sleep, time_left: TimeLeft, ask) -> Thread:
    """The thread an address names: a share link is resolved first (`resolve_share`, with `ask`), its note kept."""
    note = ""
    if is_share_link(address):
        post_id, note = resolve_share(address, ask)
        if post_id is None:
            raise NotRead(note)
    else:
        post_id = post_id_from(address)
        if post_id is None:
            raise NotRead("not a Reddit post address")
    t = read(post_id, fetch, sleep, time_left)
    if note:
        t.notes.insert(0, note)
    return t
