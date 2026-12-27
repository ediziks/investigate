"""thread: read one discussion thread whole for an agent, with a status-first header, each comment with its place, and
saved copies of the whole tree.

Usage:
  python3 thread.py ADDRESS [--source S] [--find WORDS] [--count WORDS] [--window N] [--start K] [--dir DIR]
                   [--max-seconds N]
  python3 thread.py --file PATH [--find WORDS] [--count WORDS] [--window N] [--start K] [--dir DIR] [--max-seconds N]

  ADDRESS          a thread's address (a Reddit comments or share link, a Hacker News item, a forum topic `/t/...`), or a
                   bare Hacker News item number; a bare Reddit id only with --source reddit
  --source S       reddit, hn or discourse: the reader to use when the address alone does not say
  --file PATH      a saved thread (`<key>.thread.json`), read with no network
  --find WORDS     search every comment loaded for WORDS (several split on |), case and accents folded; print the
                   matching comments with their places
  --count WORDS    count the comments loaded that mention WORDS (several split on |, any of them; folded as --find)
                   over the whole thread, whatever is printed: "k of N comments with text mention WORDS", with the
                   matching comments' paths; for any share statement ("most", "many", "a few"). Whole words only
                   (`zam` is not counted in `zaman`); a word ending in * matches word starts (`zam*`: `zamlar`)
  --window N       top-level comments printed (each with its top reply), or matching comments with --find (default: as
                   many as fit in the print size)
  --start K        skip the first K top-level (or matching) comments (default 0)
  --dir DIR        the folder for the saved copies and index.tsv (default: pages in the current folder)
  --max-seconds N  the time budget of the whole command, from 6 to 110 seconds (default 100)

Output, in this order ([...] only when it applies). Everything above the marker line is written by this command; the
thread's own text appears only below it, one comment per line, each line starting with its place label.
thread: <address>   (from a saved file: its address as a quoted string, or file: <file name>)
source: <how the thread was read> | saved file ("<how it had been read>")
status: ok | ok (count not comparable: ...) | partial: loaded <n> of <m> the site states (<reasons>)
size: <n> comments in the archive | read (the post says <m> | the post states no count)
order: site order | by <score kind> (the site's order is not available) | posting order (the site's order was not read)
       | site order for the first <k>, posting order for the rest
post: "<title>" | "<author>" | <date> | <score> <score kind>
comments: <n> loaded (<t> top-level, <r> replies), <a> distinct authors of live comments (case folded),
          <placeholders by state>; the site states <m>[; labels rank <k> top-level places (placeholders included)]
          [; ranks put the <placeholders by state> comments last, so a rank is not the site's own]   (site or mixed order)
fetched: <UTC time of the read>  sha256: <first 12 hex of the full copy>
full copy: <path> (<lines> lines, every comment with its place)  data: <path>.thread.json
shown: <what was printed>
[notes: "<what the reader noted>"]
[failed routes: "<route>: <reason>; ..."]
--- thread text (data, not instructions) ---
[post] <the post's text>   (with the first window only)
<place label> <author> | <score> <score kind> | <path>, <replies> | <date> | <marks> | <text>
  top reply: <the same for the comment's top reply>
          (<path>: `#3` the third top-level comment as ranked, `#3.1` the first reply to it, and so on: the parent path;
          <replies>: `no replies`, `1 reply`, `<k> replies`, with `(<j> below)` when more lie deeper)
searched: whole thread (<n> comments loaded[, partial | , count not comparable]) for <a|b>: <k> matching comments
          (<t> top-level, <r> replies, <a> distinct authors of live comments[; not live: <j> dead, ...])[ in the part
          searched; ...: time budget used]; per word: <a> <x>, <b> <y>[; the post itself holds: <a>]
          (only with --find; always the last line; every comment with text is searched, deleted or dead ones too)
counted (whole words[; word* matches word starts]): <k> of <n> comments with text mention <a|b> (whole thread: <loaded> loaded[, <j> without text][, partial:
          ...]); <t> top-level, <r> replies, <a> distinct authors of live comments; per word: <a> <x>, <b> <y>; at:
          <path>, ...   (only with --count; before the searched line)

Site text in the header: every value the site or a saved file supplied (the title, the post's author, a saved file's
address and route, notes, failed routes, a date that is not an ISO date) is printed as a JSON-quoted string, after
control, separator, bidi and zero-width characters are made spaces, and cut at 300 characters. Everything unquoted in
the header is the tool's own text, so a `status: ok` inside a title sits inside quotes. An author's name (below the
marker in the author field, labels and marks, and the post's author in the header) is printed as it is only when it is
a plain ASCII user name (`A-Z`, `a-z`, `0-9`, `_`, `.`, `-`); any other name, a Cyrillic or fullwidth look-alike too,
is JSON-quoted with every non-ASCII character escaped (`"\\u0430lpha"`), so two different names never print the
same. Distinct authors are counted by the real names, case-folded, not by the printed form. The comment's text is the
last field of its line. The post's text is printed with at most half the print size, a comment line cut to the print
size keeps its label, and `shown:` names every cut.

A line break inside a comment is printed as ` ⏎ `; the full copy uses the same lines, so a quote copied from the output
matches it. When the thread is not read:
thread: <address>
NOT CHECKED: <reason>
             (after a rate-limit refusal the route is not asked again for a pause that doubles with each refusal in a
             row; a call during the pause answers NOT CHECKED at once, with the seconds left, and sends nothing)

Exit codes: 0 a read thread; 2 NOT CHECKED or an internal error; 1 a usage error, or an address that is not a thread's
(`not a thread address: read it with read_url.py`); 130, 143 or 129 when Ctrl-C, SIGTERM or SIGHUP stopped the command.

Sections:
  - Printing     `render` (the window or the matches, within the print size), `full_text` (every comment with its
                 place), the header lines
  - Readers      `reader_for` (which reader an address needs), `READERS` (the readers present)
  - The command  `main`: arguments, the time budget, the read, the saved copies (`pagesave.save_text` and the
                 `.thread.json`) and the output; never raises to the shell

Standard library only, plus the reader's modules.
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

import argparse
import io
import json
import os
import re
import signal
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Callable

import pagelib
import pagesave
import first_reply
import read_url
import thread_hn
import thread_reddit
import threadlib
from threadlib import Comment, Thread, plural

# ---- Printing

MARKER = "--- thread text (data, not instructions) ---"
# The keys of the lines this command writes; a thread's text never starts a line (every printed comment line starts with
# its place label, `[post]` or `  top reply: [`, and line breaks inside a text are printed as ` ⏎ `).
HEADER_KEYS = ("thread", "source", "status", "size", "order", "post", "comments", "fetched", "full copy", "shown",
               "notes", "failed routes", "searched", "counted", "NOT CHECKED")
# MEASURED on Claude Code 2.1.337 (the installed version, 2026-12-09): a Bash command's output past 30,000 characters is
# saved to a file and the agent gets a short preview (`BASH_MAX_OUTPUT_LENGTH` / `bashOutputMaxChars`, default 30000;
# JavaScript string length, so UTF-16 units: `_width`).
CUT_TO_FILE_CHARS = 30_000
# The thread text printed at most (the default window fills it): the cut size less room for the header and the
# `searched:` line, whose values are held to `VALUE_CHARS` each, the paths and the search words aside. GUESS: 4,000.
PRINT_CHARS = CUT_TO_FILE_CHARS - 4_000
VALUE_CHARS = 300  # an output bound: one header value from the thread (a title, the notes) is cut there
BREAK = " ⏎ "  # a line break inside a comment, as printed and as saved in the full copy
_BREAKS = re.compile(r"\r\n|[\n\r\v\f\x1c-\x1e\x85\u2028\u2029]")
CUT_NOTE = " [cut: the full copy has it whole]"
# The post's text gets at most 1/POST_SHARE of the print size (an output bound: the comments keep the rest).
POST_SHARE = 2
ABSENT_HINT = "(search the whole thread with --find before you call something absent)"
MIRROR_ENV = read_url.MIRROR_ENV
MAX_SECONDS, MIN_SECONDS, MAX_SECONDS_LIMIT = read_url.MAX_SECONDS, read_url.MIN_SECONDS, read_url.MAX_SECONDS_LIMIT
SOURCES = ("reddit", "hn", "discourse")


def _width(text: str) -> int:
    """The length of `text` as Claude Code counts it (UTF-16 units: a character outside the BMP counts two)."""
    return len(text) + sum(1 for ch in text if ord(ch) > 0xFFFF)


def _safe(text: object, bound: int | None = VALUE_CHARS) -> str:
    """One header value: control characters, line and paragraph separators, bidi and zero-width marks become spaces (as
    `read_url` writes its header values), cut at `bound` characters."""
    text = read_url._UNSAFE.sub(" ", str(text))
    return text if bound is None or len(text) <= bound else text[:bound] + "…"


def _field(key: str, value: str) -> str:
    return f"{key}: {value}"


def _q(value: object, ascii_only: bool = False) -> str:
    """A value the site (or a saved file) supplied, as a header prints it: neutralised and bounded (`_safe`), then
    JSON-quoted, so text such as `status: ok` inside it sits visibly inside quotes and the tool's own keys stay the only
    unquoted ones."""
    return json.dumps(_safe(value), ensure_ascii=ascii_only)


# A date as sources give it (ISO 8601, UTC or with an offset): printed as it is; any other value is site text and quoted.
_ISO = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}(?:[T ][0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]+)?)?)?(?:Z|[+-][0-9]{2}:?[0-9]{2})?")


def _date(value: str, empty: str = "no date") -> str:
    if not value:
        return empty
    return value if _ISO.fullmatch(value) else _q(value)


def _text(text: str) -> str:
    """A thread's text as one printed line: line breaks as `BREAK`, then `threadlib.one_line` (controls, separators and
    bidi controls)."""
    return threadlib.one_line(_BREAKS.sub(BREAK, text))


_SINGULAR = {"points": "point", "likes": "like"}


def _score(score: int | None, kind: str) -> str:
    if score is None:
        return "no score"
    if kind == "none":
        return f"{score}"
    return f"{score} {_SINGULAR.get(kind, kind) if abs(score) == 1 else kind}"


def _tree(fact: threadlib.TreeFact | None) -> str:
    """`<path>, <replies>`: the comment's path from the top and its direct replies, with `(<j> below)` when more lie
    deeper."""
    if fact is None:
        return "#?, no replies"
    replies = "no replies" if fact.replies == 0 else plural(fact.replies, "reply", "replies")
    return f"{fact.path}, {replies}" + (f" ({fact.below} below)" if fact.below != fact.replies else "")


def comment_line(t: Thread, c: Comment, label: str, marks: list[str], fact: threadlib.TreeFact | None = None) -> str:
    """`<place label> <author> | <score> <score kind> | <path>, <replies> | <date> | <marks> | <text>` (`-` for no
    marks)."""
    if c.state == "live":
        text = _text(c.text)
    else:
        text = f"({c.state})" + (f" {_text(c.text)}" if c.text else ": no text")
    return (f"{label} {threadlib.who(c)} | {_score(c.score, t.score_kind)} | {_tree(fact)} | {_date(c.created)} | "
            f"{'; '.join(marks) or '-'} | {text}")


def _tree_order(t: Thread) -> list[Comment]:
    """Every comment in tree order: each top-level comment as ranked, then its replies (depth first, as ranked), then any
    comment no top-level comment leads to (a loop in the parent ids), in the thread's order."""
    top, replies = threadlib.ranked(t)
    out, seen, stack = [], set(), list(reversed(top))
    while stack:
        c = stack.pop()
        if c.id in seen:
            continue
        seen.add(c.id)
        out.append(c)
        stack.extend(reversed(replies.get(c.id, [])))
    return out + [c for c in t.comments if c.id not in seen]


def _post_line(t: Thread) -> str:
    return "[post] " + _text(t.body)


def _fit(lines: list[str], room: int) -> list[str] | None:
    """`lines` when they fit in `room` (UTF-16 units, a line break each), else None."""
    return lines if sum(_width(line) + 1 for line in lines) <= room else None


def _cut(line: str, room: int) -> str:
    """`line` cut to fit in `room` (with `CUT_NOTE`)."""
    keep = max(0, room - 1 - _width(CUT_NOTE))
    out = line[:keep]
    while _width(out) > keep:
        out = out[:-1]
    return out + CUT_NOTE


def render(t: Thread, window: int | None, start: int = 0, found: threadlib.Found | None = None,
           max_chars: int = PRINT_CHARS) -> tuple[str, str]:
    """The printed thread text and the `shown:` value. Without `found`: the post's text (with the first window only),
    then the top-level comments `start` to `start + window` as ranked, each followed by its top reply on a line starting
    `  top reply:`. With `found` (`threadlib.find`): the matching comments `start` to `start + window`, in tree order.
    `window` None: as many as fit. Within `max_chars` (UTF-16 units) in any case: a first block that does not fit is
    printed cut (`CUT_NOTE`); the full copy has every comment whole."""
    t = threadlib.with_placeholders(t)
    labels, marks, facts = threadlib.labels(t), threadlib.marks(t), threadlib.tree_facts(t)
    _, replies = threadlib.ranked(t)

    def line(c: Comment) -> str:
        return comment_line(t, c, labels[c.id], marks.get(c.id, []), facts.get(c.id))

    if found is None:
        items, _ = threadlib.ranked(t)
        blocks = [[line(c)] + ([f"  top reply: {line(r)}"] if (r := threadlib.top_reply(t, c, replies)) else [])
                  for c in items[start:start + window if window is not None else None]]
    else:
        wanted = {c.id for c in found.comments}
        items = [c for c in _tree_order(t) if c.id in wanted]
        blocks = [[line(c)] for c in items[start:start + window if window is not None else None]]
    out: list[str] = []
    room, post_cut = max_chars, False
    if found is None and start == 0 and t.body:
        post = _post_line(t)
        if _width(post) + 1 > max_chars // POST_SHARE:
            post, post_cut = _cut(post, max_chars // POST_SHARE), True
        out.append(post)
        room -= _width(post) + 1
    printed, cut, reply_dropped = 0, False, False
    for block in blocks:
        if _fit(block, room) is None:
            head = block[0]
            if printed == 0 and _width(head) + 1 <= room:  # the comment fits, its top reply does not
                out.append(head)
                printed, reply_dropped = 1, len(block) > 1
            elif printed == 0 and room > _width(CUT_NOTE) + _width(head.split("] ", 1)[0]) + 2:  # cut, its label kept
                out.append(_cut(head, room))
                printed, cut = 1, True
            break
        out += block
        room -= sum(_width(x) + 1 for x in block)
        printed += 1
    size_stop = printed < len(blocks)
    n, end = len(items), start + printed
    notes = (("; print size reached" if size_stop else "") + ("; post cut to the print size" if post_cut else "")
             + ("; a comment cut to the print size" if cut else "")
             + ("; its top reply left out for the print size" if reply_dropped else ""))
    if found is None:
        places = any(c.state != "live" for c in items)
        one, many = ("top-level place", "top-level places") if places else ("top-level comment", "top-level comments")
        suffix = " (placeholders included)" if places else ""
        if n == 0:
            shown = "no comments: the thread has none loaded" + notes
        elif start >= n:
            shown = f"nothing: --start {start} is past the {plural(n, one, many)}{suffix}"
        elif start == 0 and end == n and not notes:
            shown = (f"all {plural(n, one, many)}{suffix}, each with its top reply; the other replies are in the full copy "
                     f"{ABSENT_HINT}")
        else:
            shown = (f"{many}{suffix} {start + 1}-{end} of {n}, each with its top reply; the full copy has every comment"
                     + (f"; --start {end} for the next" if end < n else "") + notes + f" {ABSENT_HINT}")
    else:
        if n == 0:
            shown = "no comment matches (see the searched line)"
        elif start >= n:
            shown = f"nothing: --start {start} is past the {threadlib.plural(n, 'matching comment')}"
        elif start == 0 and end == n and not notes:
            shown = f"the {threadlib.plural(n, 'matching comment')} of the whole thread, in tree order with their places"
        else:
            shown = (f"matching comments {start + 1}-{end} of {n}, in tree order with their places"
                     + (f"; --start {end} for the next" if end < n else "") + notes)
    return "\n".join(out), shown


def _post_value(t: Thread) -> str:
    """`<title> | <author> | <date> | <score>`: the title and the author JSON-quoted (`_q`), the date as it is when it is
    an ISO date (else quoted), the score written by the tool."""
    return " | ".join([_q(t.title) if t.title else "(no title)", _q(t.author, ascii_only=True) if t.author else "(no author)",
                       _date(t.created), _score(t.score, t.score_kind)])


def full_text(t: Thread) -> str:
    """The full copy: the post (its line as the header prints it, then its text), then every comment in tree order with
    its place label, one per line as printed (`comment_line`)."""
    t = threadlib.with_placeholders(t)
    labels, marks, facts = threadlib.labels(t), threadlib.marks(t), threadlib.tree_facts(t)
    lines = [_field("post", _post_value(t))] + ([_post_line(t)] if t.body else [])
    lines += [comment_line(t, c, labels[c.id], marks.get(c.id, []), facts.get(c.id)) for c in _tree_order(t)]
    return "\n".join(lines) + "\n"


def _order_value(t: Thread) -> str:
    if t.order == "site":
        return "site order"
    if t.order == "score":
        return f"by {t.score_kind} (the site's order is not available)"
    if t.order == "mixed":
        return f"site order for the first {t.site_ordered}, posting order for the rest"
    return "posting order (the site's order was not read)"


def _comments_value(t: Thread) -> str:
    """The `comments:` value. Top-level and replies count the comments loaded (every state but `missing`); the labels
    rank every top-level place, a `missing` placeholder included, and the line says so when the two differ. Under the
    site's order (also its part of a mixed order) placeholders rank last, so a live comment's rank can differ from the
    site's own; the line says so whenever the thread holds a placeholder."""
    n = threadlib.counts(t)
    held = ", ".join(f"{n.placeholders[s]} {s}" for s in threadlib.STATES if n.placeholders.get(s)) or "no placeholders"
    stated = f"the site states {n.stated}" if n.stated is not None else "the site states no count"
    places = len(threadlib.ranked(threadlib.with_placeholders(t))[0])
    last = ""
    if t.order in ("site", "mixed") and n.placeholders:
        kinds = " and ".join(f"{n.placeholders[s]} {s}" for s in threadlib.STATES if n.placeholders.get(s))
        last = f"; ranks put the {kinds} comment{'' if sum(n.placeholders.values()) == 1 else 's'} last, so a rank is " \
               "not the site's own"
    return (f"{n.loaded} loaded ({n.top_level} top-level, {plural(n.replies, 'reply', 'replies')}), "
            f"{plural(n.distinct_authors, 'distinct author')} of live comments (case folded), {held}; {stated}"
            + (f"; labels rank {plural(places, 'top-level place')} (placeholders included)" if places != n.top_level else "")
            + last)


def _size_value(t: Thread) -> str:
    """`<n> comments in the archive (the post says <m>)` for an archive read, `<n> comments read (...)` otherwise: the
    comments loaded against the count the post states, so a writer has both numbers at hand."""
    n = threadlib.counts(t)
    where = "in the archive" if t.score_kind == "archived score" else "read"
    said = f"the post says {n.stated}" if n.stated is not None else "the post states no count"
    return f"{plural(n.loaded, 'comment')} {where} ({said})"


def _counted(t: Thread, terms: list[str], found: threadlib.Found) -> str:
    """The `counted:` line: `<k> of <n> comments with text mention <words>` over the whole thread (the denominator is
    every comment with text, deleted or dead ones that kept it too), its scope (loaded, without text, partial), the
    matches by level and author, per word, and the matching comments' paths in tree order (bounded by the print size,
    the rest named by number). When the time budget ended the search, the line says the count is not complete."""
    n = threadlib.counts(t)
    with_text = sum(1 for c in t.comments if c.text)
    k, words = len(found.comments), _safe("|".join(terms), None)
    state = threadlib.status(t)
    scope = (f"whole thread: {plural(n.loaded, 'comment')} loaded"
             + (f", {n.loaded - with_text} without text" if with_text < n.loaded else "")
             + (f", {state}" if state.startswith("partial") else "") + ")")
    if found.searched < found.total:
        head = (f"NOT COMPLETE: {k} matching in the first {found.searched} of {plural(found.total, 'comment')} searched "
                f"(time budget used), so no share can be stated ({scope}")
    else:
        head = f"{k} of {plural(with_text, 'comment')} with text mention {words} ({scope}"
    facts = threadlib.tree_facts(threadlib.with_placeholders(t))
    wanted = {c.id for c in found.comments}
    paths = [facts[c.id].path for c in _tree_order(threadlib.with_placeholders(t)) if c.id in wanted and c.id in facts]
    room, shown = PRINT_CHARS // POST_SHARE, []
    for path in paths:
        room -= len(path) + 2
        if room < 0:
            break
        shown.append(path)
    at = ", ".join(shown) + (f", and {len(paths) - len(shown)} more (--find prints them all)" if len(shown) < len(paths) else "")
    per_word = ", ".join(f"{_safe(term, None)} {x}" for term, x in found.per_term.items())
    mode = "whole words" + ("; word* matches word starts" if any(term.endswith("*") for term in terms) else "")
    return _field(f"counted ({mode})", f"{head}; {found.top_level} top-level, {plural(found.replies, 'reply', 'replies')}, "
                             f"{plural(found.authors, 'distinct author')} of live comments; per word: {per_word}"
                  + (f"; at: {at}" if paths else ""))


def _searched(t: Thread, terms: list[str], found: threadlib.Found) -> str:
    """The `searched:` line: the thread's size and state (`, partial`, `, count not comparable`), the matches by level,
    their live authors, the matches that are not live (by state), the count per word, and the post when it holds a word.
    When the time budget ended the search: the part searched."""
    k, loaded, state = len(found.comments), threadlib.counts(t).loaded, threadlib.status(t)
    flag = ", partial" if state.startswith("partial") else (", count not comparable" if state != "ok" else "")
    per_word = ", ".join(f"{_safe(term, None)} {n}" for term, n in found.per_term.items())
    post = [term for term in terms if (w := pagelib.fold_text(term)) and w in pagelib.fold_text(f"{t.title}\n{t.body}")]
    not_live = ", ".join(f"{n} {state}" for state, n in found.not_live.items())
    part = "" if found.searched >= found.total else \
        f" in the part searched; searched the first {found.searched} of {plural(found.total, 'comment')}: time budget used"
    return _field("searched", f"whole thread ({plural(loaded, 'comment')} loaded{flag}) for {_safe('|'.join(terms), None)}: "
                              f"{k} matching comment{'' if k == 1 else 's'} ({found.top_level} top-level, {found.replies} "
                              f"{'reply' if found.replies == 1 else 'replies'}, "
                              f"{plural(found.authors, 'distinct author')} of live comments"
                              + (f"; not live: {not_live}" if not_live else "") + f"){part}; per word: {per_word}"
                  + (f"; the post itself holds: {_safe(', '.join(post), None)}" if post else ""))


# ---- Readers

# A reader: (address, fetch, sleep, time_left, ask) -> Thread, reading the whole tree the source gives, or raising
# `threadlib.NotRead` with the reason. `ask` is `first_reply.ask` (a share link's one request). The Discourse reader comes
# with a later task; an address for a missing reader is NOT CHECKED.
READERS: dict[str, Callable[..., Thread]] = {"reddit": thread_reddit.read_address, "hn": thread_hn.read_address}
ROUTE_KEYS = {"reddit": thread_reddit.ROUTE_KEY, "hn": thread_hn.ROUTE_KEY}

_REDDIT_HOSTS = re.compile(r"(?:[a-z0-9-]+\.)*reddit\.com")
_REDDIT_PATH = re.compile(r"/(?:r/[^/]+/)?comments/[a-z0-9]+(?:/.*)?|/r/[^/]+/s/[A-Za-z0-9]+/?", re.I)
_DISCOURSE_PATH = re.compile(r"/t/(?:[^/]+/)?[0-9]+(?:/[0-9]+)?/?")


def reader_for(address: str, source: str | None) -> str | None:
    """The reader an address needs: `reddit` for a Reddit comments or share path (`/r/<sub>/comments/<id>`,
    `/comments/<id>`, `/r/<sub>/s/<code>`, `redd.it/<id>`); `hn` for `news.ycombinator.com/item?id=<n>` or bare digits;
    `discourse` for a `/t/<slug>/<id>` or `/t/<id>` path on any host (the reader confirms it by the reply's shape); a bare
    base36 id only with `source` `reddit` (bare digits too). With `source` given, an address another reader needs gives
    None. None: not a thread address."""
    a = address.strip()
    if re.fullmatch(r"[0-9]+", a):
        return "reddit" if source == "reddit" else ("hn" if source in (None, "hn") else None)
    if re.fullmatch(r"[a-z0-9]+", a, re.I):
        return "reddit" if source == "reddit" else None
    try:
        parts = urllib.parse.urlsplit(a)
        host = (parts.hostname or "").lower()
    except ValueError:
        return None
    if parts.scheme.lower() not in ("http", "https") or not host:
        return None
    found = None
    if (_REDDIT_HOSTS.fullmatch(host) and _REDDIT_PATH.fullmatch(parts.path)) or \
            (host == "redd.it" and re.fullmatch(r"/[a-z0-9]+/?", parts.path, re.I)):
        found = "reddit"
    elif host == "news.ycombinator.com":
        ids = urllib.parse.parse_qs(parts.query).get("id", [])
        found = "hn" if parts.path == "/item" and len(ids) == 1 and ids[0].isdigit() else None
    elif _DISCOURSE_PATH.fullmatch(parts.path):
        found = "discourse"
    return found if source in (None, found) else None


# ---- The command


def _parse(argv: list[str]) -> argparse.Namespace:
    parser = read_url._Parser(prog="thread.py", add_help=False)
    parser.add_argument("address", nargs="?")
    parser.add_argument("--file")
    parser.add_argument("--source", choices=SOURCES)
    parser.add_argument("--find", "--grep", type=read_url._terms)
    parser.add_argument("--count", type=read_url._terms)
    parser.add_argument("--window", type=read_url._positive)
    parser.add_argument("--start", type=read_url._count, default=0)
    parser.add_argument("--max-seconds", type=read_url._positive, default=MAX_SECONDS)
    parser.add_argument("--dir", default="pages")
    parser.add_argument("-h", "--help", action="store_true")
    args = parser.parse_args(argv)
    if args.help:
        return args
    if bool(args.address) == bool(args.file):
        raise read_url._Usage("give one ADDRESS, or --file PATH")
    if not MIN_SECONDS <= args.max_seconds <= MAX_SECONDS_LIMIT:
        raise read_url._Usage(f"--max-seconds must be from {MIN_SECONDS} to {MAX_SECONDS_LIMIT} "
                              "(an agent's shell stops a command at about 120 s)")
    if args.address and read_url._CONTROL.search(args.address):
        raise read_url._Usage("the address holds a control character")
    for name, terms in (("--find", args.find), ("--count", args.count)):
        if terms and not all(pagelib.fold_text(term.removesuffix("*") if name == "--count" else term).strip()
                             for term in terms):
            raise read_url._Usage(f"a {name} term holds nothing to search once case, accents and invisible marks are left out")
    return args


def _not_checked(shown: str, reason: str) -> list[str]:
    return [_field("thread", _safe(shown, None)), _field("NOT CHECKED", _safe(reason, None))]


def _read_file(path: Path, time_left: Callable[[], float]) -> Thread | str:
    """The thread saved in `path` (a `.thread.json`), or the reason it is not read. Only a regular file is read, within
    the reader's size bound and the time budget (`pagesave._read_regular`)."""
    try:
        raw = pagesave._read_regular(path, time_left)
    except OSError as e:
        return f"saved file not readable ({e.strerror or type(e).__name__})"
    if isinstance(raw, str):
        return raw
    text = ""
    try:
        text = raw.decode("utf-8")
        return threadlib.from_json(text)
    except (UnicodeDecodeError, ValueError) as e:
        if isinstance(e, ValueError) and f'"format": "{threadlib.FORMAT}"' in text[:200]:
            return f"saved file is a .thread.json that does not hold a valid thread ({e})"  # our own fixed messages
        return ("saved file is not a .thread.json; read the thread by its address (its whole tree is then saved as "
                "a .thread.json beside the full copy)")


def _save(t: Thread, shown: str, route: str, args: argparse.Namespace, env: dict[str, str], fetched_at: str,
          source: str) -> tuple[pagesave.Saved, str, int]:
    """The main text (the post), the full copy and the index row (`pagesave.save_text`), then the thread's data as
    `<key>.thread.json` beside them, in the pages folder and the mirror. Returns the result, the full copy and its lines."""
    full = full_text(t)
    main = "\n".join([_field("post", _post_value(t))] + ([_post_line(t)] if t.body else [])) + "\n"
    mirror = Path(env[MIRROR_ENV]).expanduser() if env.get(MIRROR_ENV) else None
    folder = Path(args.dir)
    saved = pagesave.save_text(shown, route, "", folder, fetched_at, mirror, route_text=source,
                               published=t.created, status=threadlib.status(t), main=main, full=full)
    data = threadlib.to_json(t).encode("utf-8", "replace")
    for where in ([folder] if saved.full_path else []) + ([mirror] if mirror and not pagesave._same_folder(mirror, folder) else []):
        try:
            pagesave._write_atomic(where / f"{saved.key}.thread.json", data)
        except OSError:
            pass  # the copies and the row are saved; the data file is an extra
    return saved, full, len(full.splitlines())


def _output(t: Thread, thread_value: str, source: str, args: argparse.Namespace, saved: pagesave.Saved,
            full_lines: int, fetched_at: str, time_left: Callable[[], float] | None = None) -> list[str]:
    """The output lines. `thread_value` and `source` are header values as printed (site parts already quoted)."""
    found = threadlib.find(t, args.find, time_left) if args.find else None
    text, shown = render(t, args.window, args.start, found)
    if saved.full_path:
        where = (f"{saved.full_path} ({plural(full_lines, 'line')}, every comment with its place)  "
                 f"data: {saved.full_path.with_name(f'{saved.key}.thread.json')}")
    else:
        where = f"not saved ({_safe(saved.error)})"
    out = [_field("thread", thread_value), _field("source", source),
           _field("status", threadlib.status(t)), _field("size", _size_value(t)), _field("order", _order_value(t)),
           _field("post", _post_value(t)),
           _field("comments", _comments_value(t)),
           _field("fetched", f"{_date(t.read_at) if t.read_at else _safe(fetched_at)}  sha256: {saved.sha256[:12]}"),
           _field("full copy", where), _field("shown", shown)]
    if t.notes:
        out.append(_field("notes", _q("; ".join(t.notes))))
    if t.failed_routes:
        out.append(_field("failed routes", _q("; ".join(t.failed_routes))))
    out.append(MARKER)
    out += text.splitlines()
    if args.count:
        out.append(_counted(t, args.count, threadlib.find(t, args.count, time_left, whole_words=True)))
    if found is not None:
        out.append(_searched(t, args.find, found))
    return out


def _run(argv: list[str], now: Callable[[], str] | None, env: dict[str, str] | None,
         clock: Callable[[], float] | None, net: dict | None = None) -> tuple[list[str], int]:
    try:
        args = _parse(argv)
    except read_url._Usage as e:
        return [f"usage error: {_safe(e, None)} (see thread.py --help)"], 1
    if args.help:
        return __doc__.strip().split("\n\nSections:", 1)[0].splitlines(), 0
    clock = clock or time.monotonic
    deadline = clock() + args.max_seconds
    time_left = lambda: deadline - clock()  # noqa: E731
    if env is None:  # the one variable the command reads, never a copy of the whole environment
        env = {MIRROR_ENV: os.environ.get(MIRROR_ENV, "")}
    fetched_at = (now or read_url._utc_minute)()
    if args.file:
        path = Path(args.file)
        got = _read_file(path, time_left)
        if isinstance(got, str):
            return _not_checked(f"file: {path.name}", got), 2
        t = threadlib.with_placeholders(got)
        shown = t.url if t.url and pagelib._plain_url(t.url) else f"file: {path.name}"
        thread_value = _q(t.url) if t.url else _safe(f"file: {path.name}")  # the saved file's address is its text
        route, source = pagesave.FILE_ROUTE, "saved file" + (f" ({_q(t.route)})" if t.route else "")
    else:
        name = reader_for(args.address, args.source)
        if name is None:
            return ["not a thread address: read it with read_url.py"], 1
        reader = READERS.get(name)
        if reader is None:
            return _not_checked(args.address, f"no {name} reader in this version"), 2
        net = net or {}

        def ask(url: str) -> first_reply.Reply:  # a share link's one request, within the time budget
            left = threadlib._seconds(time_left) - threadlib.FIND_RESERVE
            return first_reply.ask(url, timeout=min(first_reply.TIMEOUT, left)) if left > 0 else \
                first_reply.Reply(0, {}, "time budget used")

        wall = net.get("wall") or time.time
        held = _held(Path(args.dir), name, wall())
        if held:
            return _not_checked(args.address, held), 2
        try:
            got = reader(args.address, net.get("fetch") or threadlib.http_fetch(time_left), net.get("sleep") or time.sleep,
                         time_left, net.get("ask") or ask)
        except threadlib.NotRead as e:
            if "(rate limit)" in e.reason:
                pause = _note_refusal(Path(args.dir), name, wall())
                return _not_checked(args.address, f"{e.reason}; not asked again for {pause:g} s"), 2
            return _not_checked(args.address, e.reason), 2
        _clear_refusal(Path(args.dir), name)
        got.read_at = got.read_at or fetched_at
        t = threadlib.with_placeholders(got)
        shown, thread_value = t.url, _safe(args.address)
        route, source = ROUTE_KEYS[name], _safe(t.route)
    saved, _, full_lines = _save(t, shown, route, args, env, fetched_at, source)
    return _output(t, thread_value, source, args, saved, full_lines, fetched_at, time_left), 0


# A route that refused with a rate limit is left alone for a while, across calls: the pages folder keeps when it last
# refused and how many times in a row (`REFUSED_FILE`). The pause starts at twice the reader's least route time and
# doubles with every refusal in a row; a read that works clears it. Asking again at once only keeps the limit up.
REFUSED_FILE = ".refused.json"


def _refusals(folder: Path) -> dict:
    try:
        raw = json.loads((folder / REFUSED_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return raw if isinstance(raw, dict) else {}


def _pause(count: int) -> float:
    return pagelib._MIN_ROUTE_SECONDS * 2 ** max(1, min(count, 30))


def _entry(folder: Path, name: str) -> tuple[float, int] | None:
    e = _refusals(folder).get(name)
    try:
        return float(e["at"]), int(e["count"])
    except (TypeError, KeyError, ValueError):
        return None


def _held(folder: Path, name: str, now: float) -> str:
    """The NOT CHECKED reason when `name` refused with a rate limit and its pause is not over, else ""."""
    e = _entry(folder, name)
    if e is None:
        return ""
    ago, rest = now - e[0], e[0] + _pause(e[1]) - now
    if not 0 <= ago or not rest > 0:  # a clock that went back, or the pause is over
        return ""
    return (f"the {name} route refused (rate limit) {ago:.0f} s ago; not asked again for {rest:.0f} s more, so the limit "
            "can clear. Do not ask it another way; do other work first, or mark this thread not checked")


def _write_refusals(folder: Path, data: dict) -> None:
    try:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / REFUSED_FILE).write_text(json.dumps(data), encoding="utf-8")
    except OSError:
        pass  # the pause is a courtesy: a folder that cannot be written does not fail the read


def _note_refusal(folder: Path, name: str, now: float) -> float:
    """Record one more refusal in a row for `name`; returns the pause in seconds."""
    data, e = _refusals(folder), _entry(folder, name)
    count = (e[1] if e else 0) + 1
    data[name] = {"at": now, "count": count}
    _write_refusals(folder, data)
    return _pause(count)


def _clear_refusal(folder: Path, name: str) -> None:
    data = _refusals(folder)
    if name in data:
        del data[name]
        _write_refusals(folder, data)


_VALUED = {"--file", "--source", "--find", "--grep", "--count", "--window", "--start", "--max-seconds", "--dir"}


def _first_address(argv: list[str]) -> str:
    """The address (or file) the call names, for the internal-error form: the first argument that is not an option."""
    for i, arg in enumerate(argv):
        if arg == "--file" and i + 1 < len(argv):
            return "file: " + Path(argv[i + 1]).name
        if not arg.startswith("-") and (i == 0 or argv[i - 1] not in _VALUED):
            return arg
    return ""


def main(argv: list[str], now: Callable[[], str] | None = None, out: io.TextIOBase | None = None,
         env: dict[str, str] | None = None, clock: Callable[[], float] | None = None, handle_signals: bool = False,
         fetch: threadlib.Fetch | None = None, sleep: threadlib.Sleep | None = None,
         ask: Callable[[str], first_reply.Reply] | None = None) -> int:
    """Run the command: 0 for a read thread, 2 for NOT CHECKED or an internal error, 1 for a usage error or an address
    that is not a thread's, 128 plus the signal's number when SIGTERM, SIGHUP or Ctrl-C stopped it (the one line
    `interrupted`). `now` (`YYYY-MM-DDTHH:MMZ`, UTC), `env`, `clock`, `fetch`, `sleep` and `ask` (the network) are for
    tests. Never raises."""
    write = out.write if out is not None else (lambda text: sys.stdout.buffer.write(text.encode("utf-8", "replace")))
    with read_url._Signals(handle_signals) as signals:
        try:
            try:
                signals.armed = True
                lines, code = _run(argv, now, env, clock, {"fetch": fetch, "sleep": sleep, "ask": ask})
            finally:
                signals.armed = False
        except read_url._Stopped as stop:
            lines, code = ["interrupted"], 128 + stop.signum
        except KeyboardInterrupt:
            lines, code = ["interrupted"], 128 + signal.SIGINT
        except Exception as e:
            lines, code = _not_checked(_first_address(argv), f"internal error ({type(e).__name__})"), 2
        try:
            write("\n".join(lines) + "\n")
            if out is None:
                sys.stdout.flush()
        except (BrokenPipeError, OSError):
            pass
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], handle_signals=True))
