"""The reader's Windows paths, tested on any system by switching `read_url.WINDOWS` and removing the Unix-only names
Windows lacks (signal.SIGHUP, signal.SIGALRM, os.getuid, os.O_NOFOLLOW, os.getpgrp). The real Windows run is CI's."""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import types
from pathlib import Path

import pytest

import convert_worker
import read_url


def test_the_stop_signals_are_only_the_ones_this_system_has():
    assert all(isinstance(s, signal.Signals) for s in read_url._Signals.SIGNALS)
    assert signal.SIGINT in read_url._Signals.SIGNALS and signal.SIGTERM in read_url._Signals.SIGNALS


def test_the_worker_gets_its_own_group_on_each_system(monkeypatch):
    monkeypatch.setattr(read_url, "WINDOWS", False)
    assert read_url._popen_group() == {"start_new_session": True}
    monkeypatch.setattr(read_url, "WINDOWS", True)
    assert set(read_url._popen_group()) == {"creationflags"} and read_url._popen_group()["creationflags"] & 0x200


def test_the_worker_gets_the_windows_folder_on_windows_only(monkeypatch):
    """Found in CI 2026-12-27: without SYSTEMROOT, Python 3.9 on Windows ended at once and every page read said `crash`."""
    monkeypatch.setenv("PATH", "programs")
    monkeypatch.setenv("SYSTEMROOT", "C:/Windows")
    monkeypatch.setenv("SOME_TOKEN", "not for the worker")
    monkeypatch.setattr(read_url, "WINDOWS", False)
    assert read_url._child_env() == {"PATH": "programs"}
    monkeypatch.setattr(read_url, "WINDOWS", True)
    assert read_url._child_env() == {"PATH": "programs", "SYSTEMROOT": "C:/Windows"}


def test_on_windows_the_whole_tree_is_killed_then_the_worker(monkeypatch):
    monkeypatch.setattr(read_url, "WINDOWS", True)
    calls, killed = [], []
    proc = types.SimpleNamespace(pid=4242, kill=lambda: killed.append(True))
    read_url._kill_tree(proc, run=lambda args, **kw: calls.append(args))
    assert calls == [["taskkill", "/T", "/F", "/PID", "4242"]] and killed == [True]


def test_on_windows_a_failing_taskkill_still_kills_the_worker(monkeypatch):
    monkeypatch.setattr(read_url, "WINDOWS", True)
    killed = []

    def broken(args, **kw):
        raise FileNotFoundError("taskkill")

    read_url._kill_tree(types.SimpleNamespace(pid=7, kill=lambda: killed.append(True)), run=broken)
    assert killed == [True]


def test_without_kernel32_no_process_counts_as_gone_on_windows(monkeypatch):
    """os.kill(pid, 0) would end a process on Windows, so it is never used there; without kernel32 nothing is swept."""
    monkeypatch.setattr(read_url, "WINDOWS", True)
    monkeypatch.setattr(read_url, "_KERNEL32", None)
    monkeypatch.setattr(read_url.os, "kill", lambda *a: pytest.fail("os.kill must not be called on Windows"))
    assert read_url._process_gone(999999) is False


def test_without_kernel32_memory_is_not_read_on_windows(monkeypatch):
    monkeypatch.setattr(read_url, "WINDOWS", True)
    monkeypatch.setattr(read_url, "_KERNEL32", None)
    monkeypatch.setattr(read_url, "_group_rss", lambda pgid: pytest.fail("ps is not used on Windows"))
    assert read_url._group_memory(1234) is None


def test_the_marker_is_read_without_the_unix_open_flags(monkeypatch, tmp_path):
    marker = tmp_path / convert_worker.PIDS
    marker.write_text("123 456\n", encoding="ascii")
    for name in ("O_NOFOLLOW", "O_NONBLOCK"):
        monkeypatch.delattr(read_url.os, name, raising=False)
    assert read_url._marker_pids(marker) == (123, 456)


def test_the_sweep_runs_without_getuid(monkeypatch, tmp_path):
    job = tmp_path / "read_url-abcdefgh"
    job.mkdir()
    (job / convert_worker.PIDS).write_text("2 3\n", encoding="ascii")
    monkeypatch.delattr(read_url.os, "getuid", raising=False)
    monkeypatch.setattr(read_url, "_process_gone", lambda pid: True)
    read_url.sweep_stale(tmp_path)
    assert not job.exists()


def test_the_worker_watch_starts_without_an_alarm(monkeypatch, tmp_path):
    monkeypatch.delattr(convert_worker.signal, "SIGALRM", raising=False)
    monkeypatch.setattr(convert_worker.signal, "alarm", lambda s: pytest.fail("no alarm on Windows"), raising=False)
    started = []
    monkeypatch.setattr(convert_worker.threading, "Thread", lambda **kw: types.SimpleNamespace(start=lambda: started.append(kw["name"])))
    convert_worker._watch(tmp_path, 5, os.getpid())
    assert started == ["convert-worker-watch"]


def test_the_worker_ends_without_process_groups(monkeypatch, tmp_path):
    monkeypatch.delattr(convert_worker.os, "getpgrp", raising=False)
    exits = []
    monkeypatch.setattr(convert_worker.os, "_exit", lambda code: exits.append(code))
    convert_worker._stop_all(tmp_path, orphaned=False)
    assert exits == [1]


def test_command_output_is_utf8_even_on_a_narrow_console(monkeypatch):
    import io
    raw = io.BytesIO()
    narrow = io.TextIOWrapper(raw, encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", narrow)
    monkeypatch.setattr(sys, "stderr", io.TextIOWrapper(io.BytesIO(), encoding="cp1252"))
    read_url.utf8_stdio()
    print("Türkçe ş ğ 中文", file=sys.stdout)
    sys.stdout.flush()
    assert raw.getvalue().decode("utf-8").strip() == "Türkçe ş ğ 中文"


@pytest.mark.skipif(sys.platform != "win32", reason="the real Windows calls run in CI's Windows job")
def test_on_windows_a_running_process_is_alive_and_an_ended_one_gone():
    proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        assert read_url._process_gone(proc.pid) is False
        assert read_url._windows_memory(proc.pid) and read_url._windows_memory(proc.pid) > 0
    finally:
        proc.kill()
        proc.wait()
    assert read_url._process_gone(proc.pid) is True


def test_the_child_converter_converts_and_stops_a_runaway_on_this_system(tmp_path):
    """The real child process on whatever system runs the tests (Windows in CI): a page converts, and a converter that
    never ends is stopped at the time limit with nothing left running."""
    import pagelib
    page = pagelib.Fetched("https://example.org/a", 200, {"content-type": "text/html"},
                           b"<html><head><title>T</title></head><body><p>" + b"Hello world. " * 40 + b"</p></body></html>",
                           "direct", "")
    got = read_url.ChildConverter(seconds=30, tmp_root=tmp_path)(page, "html")
    assert got is not None and "Hello world" in got.main
    import child_converters
    (tmp_path / "tmp").mkdir()
    slow = child_converters.child_converter("sleeps", tmp_path / "workers", seconds=1.5, tmp_root=tmp_path / "tmp")
    with pytest.raises(pagelib.ConversionStopped, match="time limit"):
        slow(page, "html")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["tmp", "workers"] and list((tmp_path / "tmp").iterdir()) == []


def test_a_marker_written_with_windows_line_endings_is_read(tmp_path):
    marker = tmp_path / convert_worker.PIDS
    marker.write_bytes(b"123 456\r\n")
    assert read_url._marker_pids(marker) == (123, 456)


def test_a_saved_file_is_read_without_the_unix_open_flags(monkeypatch, tmp_path):
    import pagesave
    page = tmp_path / "page.html"
    page.write_bytes(b"<html><title>T</title><p>hello</p></html>")
    for name in ("O_NONBLOCK", "O_NOCTTY"):
        monkeypatch.delattr(pagesave.os, name, raising=False)
    assert pagesave._read_regular(page, None) == page.read_bytes()
