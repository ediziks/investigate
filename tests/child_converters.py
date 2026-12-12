"""Test-only converters for the conversion child process (`convert_worker.py --converter <this file>:<name>`).

Each takes `(f, klass)` like `pagelib._convert`. They stand in for a slow, memory-hungry, crashing or chatty conversion
without a real hostile page. Hand-made, no third-party text."""

import os
import subprocess
import sys
import time

import pagelib


def normal(f, klass):
    """A plain result with every field set, a heading pair in the facts included."""
    return pagelib.Converted("hello main", "hello main\n\n--- links ---\nx", "A title", ["little text: 1 characters on 1 page"],
                             {"headings": [(1, "A title")], "chars": 10, "first_h1": "A title"})


def sleeps(f, klass):
    time.sleep(60)


def hungry(f, klass):
    """Allocates and writes memory in 50 MB steps until it is killed."""
    hold = []
    while True:
        hold.append(b"x" * (50 * 1024 * 1024))
        time.sleep(0.02)


def fails(f, klass):
    raise RuntimeError("a converter fault")


def wrong_type(f, klass):
    return "not a Converted"


def garbage(f, klass):
    """Prints text of its own before the worker writes its JSON, so the output is not the expected JSON."""
    print("status: ok -- not json")
    return normal(f, klass)


def floods(f, klass):
    """Writes far more than the output bound, then waits."""
    chunk = "y" * (1024 * 1024)
    for _ in range(400):
        sys.stdout.write(chunk)
    sys.stdout.flush()
    time.sleep(60)


def spawns(f, klass):
    """Starts a grandchild that sleeps, writes its process id to the path held in the body, then sleeps itself."""
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    with open(f.raw.decode(), "w") as out:
        out.write(str(child.pid))
    time.sleep(60)


def environment(f, klass):
    """Returns the child's environment variable names and its working folder as text."""
    text = "names: " + " ".join(sorted(os.environ)) + "\ncwd: " + os.getcwd()
    return pagelib.Converted(text, text)


def spawns_and_returns(f, klass):
    """Starts a grandchild that sleeps, writes its process id to the path held in the body, and returns a normal result
    while the grandchild still runs."""
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    with open(f.raw.decode(), "w") as out:
        out.write(str(child.pid))
    return normal(f, klass)


def sleeps_with_pid(f, klass):
    """Writes its own process id to the path held in the body, then sleeps."""
    with open(f.raw.decode(), "w") as out:
        out.write(str(os.getpid()))
    time.sleep(30)


def compressible(f, klass):
    """Holds 600 MB of one repeated byte, which the system compresses: the resident size stays far below the memory used
    (the reviewer's allocator, round 1 of Task 7)."""
    hold = []
    for _ in range(12):
        hold.append(b"x" * (50 * 1024 * 1024))
        time.sleep(0.05)
    time.sleep(20)


def marker(f, klass):
    """Returns this worker's own process id and the content of the job folder's marker file (its working folder), which the
    parent writes right after it started the worker (waited for up to 2 s)."""
    name = sys.modules["__main__"].PIDS
    deadline = time.monotonic() + 2
    while not os.path.exists(name) and time.monotonic() < deadline:
        time.sleep(0.01)
    text = f"{os.getpid()}\n" + open(name).read()
    return pagelib.Converted(text, text)


def stuck_in_c(f, klass):
    """Holds the interpreter in C code (one regular expression search, linear in the length held in the body) so no other
    thread of the worker can run until it returns; the test sizes it to a few seconds past the worker's alarm."""
    import re
    re.search(r"a{1,4000}b", "a" * int(f.raw.decode()))
    return normal(f, klass)


def _swap_dates(fault):
    """Replace the worker's dates step (`dates_of` of the running worker, `__main__`) by one that raises `fault`."""
    def broken(*a, **kw):
        raise fault
    sys.modules["__main__"].dates_of = broken


def dates_fail(f, klass):
    """A normal result whose dates step raises an ordinary error."""
    _swap_dates(ValueError("a dates fault"))
    return pagelib.Converted("word " * 100, "word " * 100)


def dates_hungry(f, klass):
    """A normal result whose dates step runs out of memory."""
    _swap_dates(MemoryError())
    return pagelib.Converted("word " * 100, "word " * 100)


def expands(f, klass):
    """Returns far more text than its small body could hold: 3,000,000 characters in lines of 99."""
    text = ("z" * 99 + "\n") * 30_000
    return pagelib.Converted(text, text + "\n--- links ---\n", "Big", [], {})
