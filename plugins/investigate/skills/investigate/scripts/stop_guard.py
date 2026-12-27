"""Stop hook of the investigate skill: an UNATTENDED run must not end without an answer.

Claude Code runs this when Claude is about to stop and passes the Stop hook input as JSON on stdin. It blocks the stop
(once) only when nobody is there to see a later result or answer a question, and the run would end without an answer:
a background task is still running, the last message is empty or very short, it waits for something to finish, it
asks the user to choose, or it carries no link at all (an answer has its sources). A sourced answer may end on the
skill's closing offer.

Unattended means: the environment variable INVESTIGATE_UNATTENDED=1, or a session transcript written by a headless run
(`claude -p`, whose transcript lines carry "entrypoint":"sdk-cli"). INVESTIGATE_UNATTENDED=0 means attended. When it
is not known, the stop is allowed: an interactive user is never blocked. Any error also allows the stop.

INVESTIGATE_STOP_GUARD_LOG=<file> appends one line per run (for tests)."""

import json
import os
import re
import sys
import time

SHORT = 200  # characters; an investigate answer with its sources is far longer
TAIL = 400   # characters of the message end searched for waiting phrases, so an answer *about* monitors is not caught

WAITING = re.compile(
    r"will (tell|notify|alert|ping|let) (me|you)|let (me|you) know when|once (it|the \w+) (finishes|completes|is done|is ready|has finished)"
    r"|when (it|the \w+) (finishes|completes|is done|has finished)|when the download|i.ll (check back|report back|come back|follow up)"
    r"|i will (check back|report back|come back|follow up)|the monitor (will|should)|(waiting|wait) for (it|the \w+) to (finish|complete)"
    r"|in the background\W*$"
    # Turkish
    r"|bitince|bittiğinde|tamamlanınca|tamamlandığında|haber vereceğim|haber verecek|bildirecek|geri döneceğim"
    r"|kontrol edeceğim|sonra bakacağım|bekliyorum|indirme (bitince|tamamlanınca)",
    re.IGNORECASE)

# The reply waits for the user to choose before it answers. An offer after the answer ("Want me to go through
# those?") is not in this list.
CHOICE = re.compile(
    r"tell me which|let me know which|which (one |option |of (these|them) )?(do|would) you (want|prefer|like)"
    r"|reply with|if you (don.t|do not) reply|pick (one|an option)"
    r"|hangisini (istersin|istersiniz|tercih)|seçiminizi|birini seç",
    re.IGNORECASE)
LINK = re.compile(r"https?://", re.IGNORECASE)

REASON = (
    "This run is unattended: nobody is there to see a later result or to answer a question, and the run ends when you "
    "stop. Finish the answer now with what you have. If a task still runs in the background, wait for it in the "
    "foreground now or drop it; do not hand off to a monitor or promise to report back. Do not end on a question: pick "
    "the most likely reading and say which one you picked. Give the full answer in the skill's format, and list what "
    "you could not check.")


def log(line):
    path = os.environ.get("INVESTIGATE_STOP_GUARD_LOG")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%dT%H:%M:%S ") + line + "\n")


def transcript_entrypoint(path):
    """The first "entrypoint" value in the transcript, or None."""
    if not isinstance(path, str) or not path:
        return None
    with open(os.path.expanduser(path), encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"entrypoint"' not in line:
                continue
            try:
                ep = json.loads(line).get("entrypoint")
            except (ValueError, AttributeError):
                continue
            if isinstance(ep, str):
                return ep
    return None


def unattended(data):
    env = os.environ.get("INVESTIGATE_UNATTENDED", "").strip()
    if env == "1":
        return True
    if env == "0":
        return False
    try:
        return transcript_entrypoint(data.get("transcript_path")) == "sdk-cli"
    except OSError:
        return False


def why_block(data):
    tasks = data.get("background_tasks")
    if isinstance(tasks, list) and tasks:
        return "background task"
    msg = data.get("last_assistant_message")
    msg = msg.strip() if isinstance(msg, str) else ""
    if len(msg) < SHORT:
        return "no answer"
    tail = msg[-TAIL:]
    last = tail.split("\n\n")[-1]
    if WAITING.search(last):
        return "waiting"
    if CHOICE.search(tail):
        return "choice"
    if not LINK.search(msg):
        # an investigate answer carries its sources; a reply with no link at all is a question, a plan or a refusal
        return "no sources"
    return None  # a sourced answer may end on the skill's closing offer ("Want the details on X?")


def main():
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    data = json.loads(raw) if raw.strip() else None
    if not isinstance(data, dict):
        return
    if data.get("stop_hook_active"):  # already continued once: never loop
        log("allow: stop_hook_active")
        return
    if not unattended(data):
        log("allow: not unattended")
        return
    why = why_block(data)
    if why is None:
        log("allow: answer present")
        return
    log("block: " + why)
    sys.stdout.write(json.dumps({"decision": "block", "reason": REASON}) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:  # never break a session: any error allows the stop
        pass
    sys.exit(0)
