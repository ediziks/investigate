"""Conversion in a child process (amendment 6): a conversion that runs too long, takes too much memory, crashes or writes
something that is not the expected JSON gives no `Converted`; the chain judges that reply as a failed conversion with the
reason `not fetched: conversion stopped (...)`. The parent survives, no child is left running, no temp file is left.
Test-only converters (tests/child_converters.py) stand in for hostile pages; one test runs the real worker on a saved page."""
from __future__ import annotations

import io
import os
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

if not hasattr(signal, "SIGHUP"):  # Windows: no process groups, SIGHUP or SIGALRM; its paths are in test_windows_compat
    pytest.skip("Unix process groups and signals", allow_module_level=True)

import child_converters
import pagelib
import read_url
from conftest import page
from test_chain import ARTICLE, body_route, failing, never

HELPERS = Path(__file__).with_name("child_converters.py")
URL = "https://example.org/x"


def child(name, tmp_path, **limits):
    """A child converter that runs the test converter `name`, its temp folders under `tmp_path / "tmp"`."""
    (tmp_path / "tmp").mkdir(exist_ok=True)
    return child_converters.child_converter(name, tmp_path / "workers", tmp_root=tmp_path / "tmp", **limits)


def html(raw=ARTICLE, url=URL, headers=None):
    return pagelib.Fetched(url, 200, headers or {"content-type": "text/html"}, raw, "direct")


def alive(pid: int) -> bool:
    """True when `ps` still lists the process (a zombie counts as gone: it runs no code)."""
    out = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    return bool(out) and not out.startswith("Z")


def gone(pid: int, seconds: float = 3.0) -> bool:
    """True when the process `pid` is gone (or a zombie) within `seconds`."""
    deadline = time.monotonic() + seconds
    while alive(pid) and time.monotonic() < deadline:
        time.sleep(0.05)
    return not alive(pid)


def kill_group(pid: int) -> None:
    """Clean up after a test: kill the process group `pid` (a worker this test started) when it still exists."""
    try:
        os.killpg(pid, signal.SIGKILL)
    except OSError:
        pass


def no_temp_left(tmp_path):
    assert list((tmp_path / "tmp").iterdir()) == []


def stopped(convert, f=None, klass="html"):
    with pytest.raises(pagelib.ConversionStopped) as e:
        convert(f or html(), klass)
    return e.value.why


def test_a_normal_child_result_comes_back_whole(tmp_path):
    got = child("normal", tmp_path)(html(), "html")
    assert got == pagelib.Converted("hello main", "hello main\n\n--- links ---\nx", "A title", ["little text: 1 characters on 1 page"],
                                    {"headings": [(1, "A title")], "chars": 10, "first_h1": "A title"})
    no_temp_left(tmp_path)


def test_a_slow_conversion_is_stopped_at_the_time_limit(tmp_path):
    start = time.monotonic()
    assert stopped(child("sleeps", tmp_path, seconds=0.5)) == "time limit"
    assert time.monotonic() - start < 3
    no_temp_left(tmp_path)


def test_a_memory_hungry_conversion_is_stopped_at_the_memory_limit(tmp_path):
    assert stopped(child("hungry", tmp_path, seconds=20, max_rss=200 * 1024 * 1024)) == "memory limit"
    no_temp_left(tmp_path)


@pytest.mark.parametrize("name", ["fails", "wrong_type", "garbage"])
def test_a_crash_or_output_that_is_not_the_expected_json_is_a_crash(tmp_path, name):
    assert stopped(child(name, tmp_path)) == "crash"
    no_temp_left(tmp_path)


def test_output_past_the_bound_stops_the_child(tmp_path):
    start = time.monotonic()
    assert stopped(child("floods", tmp_path, seconds=20, max_output=10 * 1024 * 1024)) == "output limit"
    assert time.monotonic() - start < 10
    no_temp_left(tmp_path)


def test_a_killed_child_takes_its_own_children_with_it(tmp_path):
    pid_file = tmp_path / "grandchild.pid"
    assert stopped(child("spawns", tmp_path, seconds=1.5), html(str(pid_file).encode())) == "time limit"
    grandchild = int(pid_file.read_text(encoding="utf-8"))
    deadline = time.monotonic() + 3
    while alive(grandchild) and time.monotonic() < deadline:
        time.sleep(0.05)
    assert not alive(grandchild)
    no_temp_left(tmp_path)


def test_a_grandchild_does_not_outlive_a_normal_run(tmp_path):
    pid_file = tmp_path / "grandchild.pid"
    got = child("spawns_and_returns", tmp_path)(html(str(pid_file).encode()), "html")
    assert got.main == "hello main"
    assert gone(int(pid_file.read_text(encoding="utf-8")))
    no_temp_left(tmp_path)


def test_memory_the_system_compresses_is_counted(tmp_path):
    start = time.monotonic()
    assert stopped(child("compressible", tmp_path, seconds=20, max_rss=480 * 1024 * 1024)) == "memory limit"
    assert time.monotonic() - start < 8
    no_temp_left(tmp_path)


def test_the_group_memory_is_measured_and_never_raises():
    assert read_url._group_memory(os.getpgrp()) is None or read_url._group_memory(os.getpgrp()) > 0
    assert read_url._group_memory(-12345) in (None, 0)


def test_the_child_result_read_by_the_parent_is_bounded_by_the_converters_output():
    import pageconv
    assert 2 * pageconv._MAX_OUTPUT_CHARS <= read_url.CHILD_MAX_OUTPUT <= 2 * pageconv._MAX_OUTPUT_CHARS + 16 * 1024 * 1024


def job_folder(tmp_path, seconds, name="read_url-test", raw=ARTICLE):
    """A job folder as the parent writes it, for a worker started by the test itself."""
    import json
    import convert_worker
    folder = tmp_path / name
    folder.mkdir()
    (folder / convert_worker.JOB).write_text(json.dumps(convert_worker.job(html(raw), "html", seconds=seconds)))
    (folder / convert_worker.BODY).write_bytes(raw)
    return folder


def run_worker(folder, converter, wait):
    """Run the worker on `folder` with the test converter `converter` (its own session, as the parent starts it); its exit
    code (minus the signal number that ended it) and the seconds it ran. The group is killed afterwards in any case."""
    start = time.monotonic()
    test_worker = child_converters.worker(converter, folder.parent / "workers")
    proc = subprocess.Popen([sys.executable, "-I", str(test_worker), str(folder)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        code = proc.wait(timeout=wait)
    finally:
        kill_group(proc.pid)
        proc.wait()
    return code, time.monotonic() - start


def test_the_worker_stops_itself_past_its_own_deadline(tmp_path):
    """The watch thread alone: a converter that sleeps in Python lets the thread run, which ends the worker at the deadline
    (0.5 s plus the 3 s grace: SIGKILL to its group, or its exit 1 when that comes first), before the alarm (5 s) would end
    it with SIGALRM."""
    folder = job_folder(tmp_path, seconds=0.5)
    code, took = run_worker(folder, "sleeps", 10)
    assert code in (-signal.SIGKILL, 1) and 3.4 < took < 4.8, (code, took)
    assert (folder / "body").exists()  # the parent is alive and removes the folder itself: the worker leaves it alone


def regex_length(seconds: float) -> int:
    """The length of the text that keeps `child_converters.stuck_in_c` busy for about `seconds` on this machine (measured
    here on a short text: the search is linear in the length)."""
    import re
    n = 20_000
    while True:
        start = time.perf_counter()
        re.search(r"a{1,4000}b", "a" * n)
        took = time.perf_counter() - start
        if took > 0.05 or n > 50_000_000:
            return min(int(n * seconds / max(took, 1e-6)), 400_000_000)
        n *= 4


def test_the_alarm_ends_a_worker_stuck_in_c_code(tmp_path):
    """The alarm alone: the converter holds the interpreter in one regular expression search (about 9 s, bounded), so the
    watch thread cannot run; the alarm ends the process at 5 s (0.5 s plus the 3 s grace, rounded up, plus 1)."""
    folder = job_folder(tmp_path, seconds=0.5, raw=str(regex_length(9.0)).encode())
    code, took = run_worker(folder, "stuck_in_c", 25)
    assert code == -signal.SIGALRM and 4.5 < took < 8, (code, took)


def stale_folder(root: Path, name: str = "read_url-ab12cd_9", worker: int | None = None, parent: int | None = None) -> Path:
    """A job folder as an earlier command left it after its worker and its parent were gone: the marker names two
    processes that no longer exist (each a child this test started and reaped) unless `worker` or `parent` is given."""
    import convert_worker
    root.mkdir(exist_ok=True)
    folder = root / name
    folder.mkdir()
    (folder / convert_worker.BODY).write_bytes(b"the page body")
    dead = [0, 0]
    if worker is None or parent is None:
        procs = [subprocess.Popen([sys.executable, "-c", "pass"]) for _ in range(2)]
        for proc in procs:
            proc.wait()
        dead = [proc.pid for proc in procs]
    (folder / convert_worker.PIDS).write_text(f"{worker or dead[0]} {parent or dead[1]}\n", encoding="utf-8")
    return folder


def test_a_stale_job_folder_is_removed(tmp_path):
    folder = stale_folder(tmp_path / "tmp")
    read_url.sweep_stale(tmp_path / "tmp")
    assert not folder.exists()


def test_a_job_folder_with_a_living_worker_or_parent_is_kept(tmp_path):
    sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)"])
    try:
        live_worker = stale_folder(tmp_path / "tmp", "read_url-aaaaaaaa", worker=sleeper.pid)
        live_parent = stale_folder(tmp_path / "tmp", "read_url-bbbbbbbb", parent=os.getpid())
        read_url.sweep_stale(tmp_path / "tmp")
        assert live_worker.exists() and live_parent.exists()
    finally:
        sleeper.kill()
        sleeper.wait()


def test_a_folder_the_sweep_cannot_identify_as_its_own_is_kept(tmp_path, monkeypatch):
    import convert_worker
    removed = []
    real_rmtree = read_url.shutil.rmtree
    monkeypatch.setattr(read_url.shutil, "rmtree", lambda path, **kw: removed.append(path) or real_rmtree(path, **kw))
    root = tmp_path / "tmp"
    kept = [stale_folder(root, name) for name in ("read_url-short", "read_url-ABCDEFGH", "other-ab12cd34", "read_url-ab12cd34x")]
    no_marker = root / "read_url-nomarker"
    no_marker.mkdir()
    garbage = stale_folder(root, "read_url-garbage1")
    (garbage / convert_worker.PIDS).write_text("not pids", encoding="utf-8")
    linked = stale_folder(root, "read_url-linked12")
    (linked / convert_worker.PIDS).unlink()
    (linked / convert_worker.PIDS).symlink_to(stale_folder(tmp_path, "read_url-target12") / convert_worker.PIDS)
    outside = stale_folder(tmp_path, "read_url-outside1")
    (root / "read_url-symlink1").symlink_to(outside)
    (root / "read_url-afile123").write_text("1 1\n", encoding="utf-8")
    read_url.sweep_stale(root)
    assert no_marker.is_dir()
    for folder in kept + [garbage, linked, outside]:
        assert (folder / convert_worker.BODY).exists(), folder
    assert (root / "read_url-symlink1").is_symlink() and (root / "read_url-afile123").is_file()
    assert (tmp_path / "read_url-target12" / convert_worker.BODY).exists()
    assert removed == []  # not even tried: a link is never handed to the removal, which would refuse it


def test_the_sweep_never_raises(tmp_path, monkeypatch):
    read_url.sweep_stale(tmp_path / "missing")
    folder = stale_folder(tmp_path / "tmp")
    monkeypatch.setattr(read_url.shutil, "rmtree", lambda *a, **kw: (_ for _ in ()).throw(OSError("busy")))
    read_url.sweep_stale(tmp_path / "tmp")
    assert folder.exists()


def test_the_parent_writes_the_marker_with_the_worker_and_its_own_process_id(tmp_path):
    got = child("marker", tmp_path)(html(), "html")
    worker, pids = got.main.split("\n", 1)
    assert pids == f"{worker} {os.getpid()}\n"
    no_temp_left(tmp_path)


def test_the_command_run_as_a_program_sweeps_its_temp_folder(tmp_path):
    stale = stale_folder(tmp_path / "tmp")
    from conftest import made
    env = {"PATH": os.environ.get("PATH", ""), "TMPDIR": str(tmp_path / "tmp")}
    proc = subprocess.run([sys.executable, str(Path(read_url.__file__)), "--file", str(made("saved_page.mhtml")), "--dir",
                           str(tmp_path / "pages")], capture_output=True, text=True, timeout=60, env=env)
    assert proc.returncode == 0 and proc.stderr == "" and proc.stdout.startswith("url: ")
    assert not stale.exists() and list((tmp_path / "tmp").iterdir()) == []


STARTER = """
import subprocess, sys, time
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import convert_worker, json, pagelib
folder = Path(sys.argv[2])
folder.mkdir()
f = pagelib.Fetched("https://example.org/x", 200, {"content-type": "text/html"}, b"<p>x</p>", "direct")
(folder / convert_worker.JOB).write_text(json.dumps(convert_worker.job(f, "html", seconds=20)))
(folder / convert_worker.BODY).write_bytes(f.raw)
p = subprocess.Popen([sys.executable, "-I", sys.argv[3], str(folder)], stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)
print(p.pid, flush=True)
time.sleep(1)
"""


def test_the_worker_stops_when_its_parent_is_gone(tmp_path):
    folder = tmp_path / "read_url-test"
    scripts = Path(read_url.__file__).parent
    test_worker = child_converters.worker("sleeps", tmp_path / "workers")
    out = subprocess.run([sys.executable, "-c", STARTER, str(scripts), str(folder), str(test_worker)],
                         capture_output=True, text=True, timeout=10).stdout
    worker = int(out)
    try:
        assert gone(worker, 5)
        assert not folder.exists()  # the worker removes its own job folder, the page's body with it
    finally:
        kill_group(worker)


DRIVER = """
import sys
from pathlib import Path
sys.path[:0] = [sys.argv[1], sys.argv[2]]
import child_converters, pagelib, read_url
pid_file, tmp_root = sys.argv[3], sys.argv[4]
def direct(url, timeout=None):
    return pagelib.Fetched(url, 200, {"content-type": "text/html"}, pid_file.encode(), "direct")
convert = child_converters.child_converter("sleeps_with_pid", Path(tmp_root).parent / "workers", tmp_root=Path(tmp_root))
sys.exit(read_url.main(["https://example.org/x", "--dir", tmp_root + "/pages"], routes={"direct": direct}, convert=convert,
                       env={}, handle_signals=True))
"""


@pytest.mark.parametrize("signum,code", [(signal.SIGTERM, 143), (signal.SIGHUP, 129), (signal.SIGINT, 130)])
def test_a_signal_to_the_command_leaves_no_worker_and_no_temp_folder(tmp_path, signum, code):
    pid_file, tmp_root = tmp_path / "worker.pid", tmp_path / "tmp"
    tmp_root.mkdir()
    scripts = Path(read_url.__file__).parent
    # The driver may inherit the signal ignored (pytest run under nohup or from a background shell), and the command keeps
    # an ignored signal ignored on purpose (`test_an_ignored_signal_stays_ignored`): reset it so the test sends a live one.
    driver = f"import signal; signal.signal({int(signum)}, signal.SIG_DFL)\n" + DRIVER
    proc = subprocess.Popen([sys.executable, "-c", driver, str(scripts), str(HELPERS.parent), str(pid_file), str(tmp_root)],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    worker = None
    try:
        deadline = time.monotonic() + 10
        while not (pid_file.exists() and pid_file.read_text(encoding="utf-8")) and time.monotonic() < deadline and proc.poll() is None:
            time.sleep(0.05)
        worker = int(pid_file.read_text(encoding="utf-8"))
        proc.send_signal(signum)
        out, err = proc.communicate(timeout=10)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.communicate()
        if worker:
            kill_group(worker)
    assert (proc.returncode, out, err) == (code, "interrupted\n", "")
    assert gone(worker) and list(tmp_root.iterdir()) == []


def test_an_ignored_signal_stays_ignored(tmp_path):
    """Under `nohup` SIGHUP is ignored before the command starts: the command leaves it ignored (and every signal ignored
    before), and restores the handlers on exit."""
    before = signal.signal(signal.SIGHUP, signal.SIG_IGN)
    try:
        with read_url._Signals(True):
            assert signal.getsignal(signal.SIGHUP) is signal.SIG_IGN
            assert signal.getsignal(signal.SIGTERM) not in (signal.SIG_IGN, signal.SIG_DFL)
        assert signal.getsignal(signal.SIGHUP) is signal.SIG_IGN
    finally:
        signal.signal(signal.SIGHUP, before)


def test_a_command_started_under_nohup_ignores_sighup_and_still_stops_on_sigterm(tmp_path):
    pid_file, tmp_root = tmp_path / "worker.pid", tmp_path / "tmp"
    tmp_root.mkdir()
    scripts = Path(read_url.__file__).parent
    ignoring = "import signal; signal.signal(signal.SIGHUP, signal.SIG_IGN)\n" + DRIVER
    proc = subprocess.Popen([sys.executable, "-c", ignoring, str(scripts), str(HELPERS.parent), str(pid_file), str(tmp_root)],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    worker = None
    try:
        deadline = time.monotonic() + 10
        while not (pid_file.exists() and pid_file.read_text(encoding="utf-8")) and time.monotonic() < deadline and proc.poll() is None:
            time.sleep(0.05)
        worker = int(pid_file.read_text(encoding="utf-8"))
        proc.send_signal(signal.SIGHUP)
        time.sleep(0.5)
        assert proc.poll() is None and alive(worker)  # SIGHUP changed nothing
        proc.send_signal(signal.SIGTERM)
        out, err = proc.communicate(timeout=10)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.communicate()
        if worker:
            kill_group(worker)
    assert (proc.returncode, out, err) == (143, "interrupted\n", "")
    assert gone(worker) and list(tmp_root.iterdir()) == []


def test_an_error_in_the_dates_step_keeps_the_page(tmp_path):
    convert = child("dates_fail", tmp_path)
    got = convert(html(), "html")
    assert got.main.startswith("word word") and convert.dates_for(got) == []
    no_temp_left(tmp_path)


def test_a_dates_step_out_of_memory_is_still_a_memory_limit(tmp_path):
    assert stopped(child("dates_hungry", tmp_path)) == "memory limit"
    no_temp_left(tmp_path)


def test_the_shipped_worker_loads_no_converter_it_is_told_about(tmp_path):
    """No `--converter FILE:FUNCTION` (or any other) way to make the shipped worker run code from a file it is given: an
    extra argument is a bad call (exit 2) before the job is read, and the command offers no such option either."""
    import inspect

    import convert_worker
    folder = job_folder(tmp_path, seconds=None)
    planted = tmp_path / "planted.py"
    planted.write_text("raise SystemExit(99)\n", encoding="utf-8")
    assert convert_worker.main([str(folder), "--converter", f"{planted}:x"]) == 2
    assert "converter" not in inspect.signature(read_url.ChildConverter).parameters
    worker_text = Path(convert_worker.__file__).read_text(encoding="utf-8")
    assert "spec_from_file_location" not in worker_text and "exec_module" not in worker_text


def test_the_worker_catches_a_dates_fault_in_process(tmp_path, monkeypatch, capsys):
    import convert_worker
    folder = job_folder(tmp_path, seconds=None)
    monkeypatch.setattr(convert_worker, "dates_of", lambda *a: [][1])
    assert convert_worker.main([str(folder)]) == 0
    got = convert_worker.from_json(capsys.readouterr().out.encode())
    assert got is not None and got[1] == [] and got[0].main


def test_signal_handlers_are_restored_and_a_thread_may_run_the_command(tmp_path):
    routes = {"direct": lambda url, timeout=None: pagelib.Fetched(url, 200, {"content-type": "text/html"}, ARTICLE, "direct")}
    before = signal.getsignal(signal.SIGTERM), signal.getsignal(signal.SIGHUP), signal.getsignal(signal.SIGINT)
    argv = [URL, "--dir", str(tmp_path / "pages")]
    assert read_url.main(argv, routes=routes, env={}, convert=pagelib._convert, out=io.StringIO(), handle_signals=True) == 0
    assert (signal.getsignal(signal.SIGTERM), signal.getsignal(signal.SIGHUP), signal.getsignal(signal.SIGINT)) == before
    codes = []
    t = threading.Thread(target=lambda: codes.append(read_url.main(argv, routes=routes, env={}, convert=pagelib._convert,
                                                                     out=io.StringIO(), handle_signals=True)))
    t.start()
    t.join(30)
    assert codes == [0]


def test_no_child_is_left_running_after_a_stop(tmp_path):
    convert = child("sleeps", tmp_path, seconds=0.3)
    stopped(convert)
    assert convert.last_pid and not alive(convert.last_pid)


def test_the_conversion_limit_is_cut_to_the_time_left(tmp_path):
    start = time.monotonic()
    assert stopped(child("sleeps", tmp_path, seconds=30, time_left=lambda: 0.4)) == "time limit"
    assert time.monotonic() - start < 3
    assert stopped(child("normal", tmp_path, time_left=lambda: 0.0)) == "time limit"  # no time left: no child at all


def test_the_child_gets_a_minimal_environment_and_a_fresh_folder(tmp_path):
    got = child("environment", tmp_path)(html(), "html")
    names = got.main.splitlines()[0].removeprefix("names: ").split()
    assert set(names) <= {"PATH", "LC_CTYPE", "__CF_USER_TEXT_ENCODING"}, names  # macOS adds the last two itself
    cwd = Path(got.main.splitlines()[1].removeprefix("cwd: "))
    assert cwd.resolve().parent == (tmp_path / "tmp").resolve()


def test_nothing_to_convert_starts_no_child(tmp_path):
    convert = child("sleeps", tmp_path)
    assert convert(pagelib.Fetched(URL, 0, {}, b"", "direct", "timeout"), "html") is None
    assert convert(pagelib.Fetched(URL, 200, {}, b"\x00\x01", "direct"), "binary") is None
    assert convert.last_pid is None


@pytest.mark.parametrize("name", ["govuk_rates.html", "irs_rp_pdf.pdf", "eia_xlsx.xlsx"])
def test_the_real_worker_gives_what_the_in_process_converter_gives(tmp_path, name):
    raw = page(name).read_bytes()
    f = pagelib.Fetched("https://www.example.org/" + name, 200, {}, raw, "direct")
    klass = pagelib.page_class(f)
    (tmp_path / "tmp").mkdir()
    got = read_url.ChildConverter(tmp_root=tmp_path / "tmp")(f, klass)
    want = pagelib._convert(f, klass)
    assert (got.main, got.full, got.title, got.notes) == (want.main, want.full, want.title, want.notes)
    assert got.facts == want.facts
    no_temp_left(tmp_path)


# ---- the chain with a stopped conversion


@pytest.mark.parametrize("name,why", [("sleeps", "time limit"), ("fails", "crash")])
def test_a_stopped_conversion_fails_the_route_and_the_chain_goes_on(tmp_path, name, why):
    routes = {"direct": body_route(ARTICLE), "parallel": failing("parallel"), "jina": body_route(ARTICLE, label="jina"),
              "exa": never("exa"), "archive": never("archive")}
    # only the runaway needs a short limit; the crashing child must have time to start, also on a busy machine
    convert = child(name, tmp_path, seconds=0.5 if name == "sleeps" else 30)
    got = pagelib.read(URL, routes, convert=lambda f, klass: convert(f, klass) if f.route == "direct" else pagelib._convert(f, klass))
    assert got.tried[0] == ("direct", f"not fetched: conversion stopped ({why})") and got.route == "jina"
    assert routes["parallel"].calls


def test_a_stopped_conversion_of_a_refusing_reply_still_refuses(tmp_path):
    routes = {"direct": body_route(ARTICLE, status=403), "parallel": never("parallel"), "jina": never("jina"), "exa": never("exa"),
              "archive": failing("archive", "no capture")}
    got = pagelib.read(URL, routes, convert=child("sleeps", tmp_path, seconds=0.3))
    assert got.route == "none" and [t[0] for t in got.tried] == ["direct", "archive"]


def test_the_default_converter_is_the_in_process_one_looked_up_at_call_time(monkeypatch):
    seen = []
    monkeypatch.setattr(pagelib, "_convert", lambda f, klass: seen.append(klass) or pagelib.Converted("w " * 100, "w " * 100))
    pagelib.read(URL, {"direct": body_route(ARTICLE)})
    assert seen == ["html"]


def test_read_keeps_the_accepted_reply():
    got = pagelib.read(URL, {"direct": body_route(ARTICLE)})
    assert isinstance(got.fetched, pagelib.Fetched) and got.fetched.raw == ARTICLE


# I5: the converted text is bounded by an expansion ratio of the body's size


def test_i5_the_output_bound_grows_with_the_body_and_has_a_floor():
    assert pagelib.output_bound(0) == pagelib.output_bound(1000) == pagelib._OUTPUT_FLOOR
    big = 10 * 1024 * 1024
    assert pagelib.output_bound(big) == pagelib._EXPANSION * big > pagelib._OUTPUT_FLOOR


def test_i5_a_text_past_the_bound_is_cut_with_a_note_that_makes_the_copy_incomplete():
    small = pagelib.Converted("a\nb", "a\nb\nc", "T", ["little text: 3 characters on 1 page"], {"chars": 3})
    assert pagelib.bounded(small, 10) == small  # under the floor: never cut
    text = "line of text\n" * 400_000  # 5.2 million characters
    got = pagelib.bounded(pagelib.Converted(text, text, "T", [], {"chars": 1}), 1000)
    bound = pagelib.output_bound(1000)
    assert len(got.main) <= bound and len(got.full) <= bound and got.main and text.startswith(got.main)
    assert got.notes == [f"text cut short: {bound} characters kept of {len(text)}"]
    assert got.notes[0].startswith(read_url._INCOMPLETE_NOTES)


def test_i5_the_child_cuts_a_text_its_body_cannot_hold(tmp_path):
    got = child("expands", tmp_path)(html(), "html")
    bound = pagelib.output_bound(len(ARTICLE))
    assert len(got.main) <= bound and len(got.full) <= bound and any(n.startswith("text cut short: ") for n in got.notes)
    no_temp_left(tmp_path)


def test_i5_a_small_page_that_expands_to_millions_ends_bounded(tmp_path):
    """The review's `bomb.py`: 110 rows of one 790-character cell with colspan=1000 (about 91 KB) made 79 million
    characters, a 671 MB parent and 160 MB on disk."""
    rows = "".join(f"<tr><td colspan=1000>{'y' * 790}</td></tr>" for _ in range(110))
    bomb = f"<html><body><p>{'intro words ' * 50}</p><table>{rows}</table></body></html>".encode()
    out = io.StringIO()
    code = read_url.main([URL, "--dir", str(tmp_path / "pages"), "--find", "absent-term"], routes={"direct": lambda url, timeout=None: html(bomb, url)},
                         out=out, env={})
    text = out.getvalue()
    size = int(text.split("\nsize: ", 1)[1].split(" ", 1)[0])
    assert code == 0 and size <= pagelib.output_bound(len(bomb)), size
    assert "text cut short: " in text and text.rstrip().endswith(read_url.INCOMPLETE)
    saved = sum(p.stat().st_size for p in (tmp_path / "pages").rglob("*") if p.is_file())
    assert saved < 3 * pagelib.output_bound(len(bomb)), saved


def test_the_worker_loads_and_skips_its_memory_cap_where_the_system_has_no_resource_module():
    """Windows has no `resource` module: the worker still loads there and only skips capping its own memory."""
    code = ("import sys\n"
            "sys.modules['resource'] = None\n"  # `import resource` now fails as on Windows
            "import convert_worker\n"
            "convert_worker._cap_memory(1 << 30)\n"
            "print('ok')\n")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                         env={**os.environ, "PYTHONPATH": str(Path(read_url.__file__).parent)})
    assert out.returncode == 0 and out.stdout == "ok\n", out.stderr
