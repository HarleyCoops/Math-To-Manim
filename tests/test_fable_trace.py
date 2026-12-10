"""The trace writer of the Fable pipeline: format, clipping, scrubbing, threads, export."""

from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pytest

from fable import trace as trace_module
from fable.trace import TraceWriter, export_rows, read_events, scrub_text, write_export


@pytest.fixture
def person(tmp_path, monkeypatch):
    """A made-up user: the home folder ``.../maryam`` and the login name ``maryam``."""
    home = tmp_path / "maryam"
    home.mkdir()
    for variable in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(variable, str(home))
    for variable in ("USER", "USERNAME", "LOGNAME"):
        monkeypatch.setenv(variable, "maryam")
    monkeypatch.setattr(trace_module.getpass, "getuser", lambda: "maryam")
    monkeypatch.setattr(trace_module, "_DEFAULT_SCRUBBER", None)
    return home


def writer(tmp_path: Path, run_id: str = "run-1") -> tuple[TraceWriter, Path]:
    run_dir = tmp_path / "run"
    return TraceWriter(run_dir / "trace" / "events.jsonl", run_id=run_id), run_dir


def one(tmp_path: Path, **fields: Any) -> dict[str, Any]:
    """Emit one event with ``fields`` and read it back."""
    trace, run_dir = writer(tmp_path)
    trace.emit("agent", "event", **fields)
    return read_events(run_dir)[-1]


# --------------------------------------------------------------------- #
# format                                                                 #
# --------------------------------------------------------------------- #

def test_a_line_has_the_fixed_keys_first(tmp_path):
    trace, run_dir = writer(tmp_path)
    trace.emit("story-editor", "turn_end", turns=3, cost_usd=0.12, text="done")
    trace.emit("story-editor", "tool", tool="Read", seconds=0.4)
    lines = (run_dir / "trace" / "events.jsonl").read_text(encoding="utf-8").splitlines()
    first = json.loads(lines[0])
    assert list(first)[:5] == ["seq", "ts", "run_id", "agent", "event"]
    assert first["seq"] == 1 and json.loads(lines[1])["seq"] == 2
    assert first["run_id"] == "run-1" and first["agent"] == "story-editor"
    assert first["event"] == "turn_end" and first["turns"] == 3 and first["text"] == "done"
    stamp = datetime.fromisoformat(first["ts"])
    assert stamp.tzinfo is not None and stamp.utcoffset() == timezone.utc.utcoffset(None)


def test_the_run_id_defaults_to_empty_and_folders_are_made(tmp_path):
    path = tmp_path / "a" / "b" / "events.jsonl"
    TraceWriter(path).emit("x", "y")
    assert json.loads(path.read_text(encoding="utf-8"))["run_id"] == ""


def test_a_field_with_a_reserved_name_does_not_replace_the_key(tmp_path):
    event = one(tmp_path, seq=99, ts="never", run_id="other")
    assert event["seq"] == 1 and event["run_id"] == "run-1"
    assert event["_seq"] == 99 and event["_ts"] == "never" and event["_run_id"] == "other"


def test_fields_named_agent_or_event_are_accepted(tmp_path):
    record = {"agent": "math-director", "ok": True, "attempts": 2, "event": "inner"}
    trace, run_dir = writer(tmp_path)
    trace.emit("showrunner", "agent_done", **record)        # must not raise
    event = read_events(run_dir)[0]
    assert event["agent"] == "showrunner" and event["event"] == "agent_done"
    assert event["_agent"] == "math-director" and event["_event"] == "inner"
    assert event["ok"] is True and event["attempts"] == 2
    row = export_rows(run_dir)[0]
    assert row["agent"] == "showrunner"
    assert json.loads(row["payload"])["_agent"] == "math-director"


def test_a_new_writer_continues_the_numbers_of_the_file(tmp_path):
    trace, run_dir = writer(tmp_path)
    for _ in range(3):
        trace.emit("a", "e")
    again = TraceWriter(run_dir / "trace" / "events.jsonl", run_id="run-1")
    again.emit("a", "resumed")
    assert [e["seq"] for e in read_events(run_dir)] == [1, 2, 3, 4]


def test_unicode_is_written_as_it_is(tmp_path):
    trace, run_dir = writer(tmp_path)
    trace.emit("a", "e", text="Alpöge ℕ ∀")
    raw = (run_dir / "trace" / "events.jsonl").read_text(encoding="utf-8")
    assert "Alpöge ℕ ∀" in raw


# --------------------------------------------------------------------- #
# clipping                                                               #
# --------------------------------------------------------------------- #

def test_long_strings_are_clipped_to_4000_characters(tmp_path):
    event = one(tmp_path, text="word " * 3000, nested={"deep": ["y " * 5000]})
    assert event["text"].startswith("word word") and "<15000 chars>" in event["text"]
    assert len(event["text"]) < 4000 + 40
    assert len(event["nested"]["deep"][0]) < 4000 + 40
    assert one(tmp_path, text="short")["text"] == "short"


def test_images_and_encoded_data_are_left_out(tmp_path):
    blob = "iVBORw0KGgoAAAANSUhEUgAAA9" * 400
    event = one(
        tmp_path,
        block={"type": "image", "source": {"type": "base64", "data": blob}},
        content=[{"type": "text", "text": "a frame"}, {"type": "image", "data": blob}],
        uri="data:image/png;base64," + blob,
        inline=f"before {blob} after",
        raw=b"\x89PNG" * 100,
        digits="7" * 3000)
    assert event["block"] == {"type": "image", "data": "<omitted>"}
    assert event["content"][0] == {"type": "text", "text": "a frame"}
    assert event["content"][1] == {"type": "image", "data": "<omitted>"}
    assert event["uri"] == "<image omitted>"
    assert event["inline"] == f"before <{len(blob)} chars of base64 omitted> after"
    assert event["raw"] == "<400 bytes>"
    assert event["digits"] == "7" * 3000      # a long number is data, not an image
    assert blob[:40] not in json.dumps(event)


def test_values_that_json_cannot_hold(tmp_path):
    class Odd:
        def __repr__(self) -> str:
            return "<Odd thing>"

    loop: dict[str, Any] = {}
    loop["self"] = loop
    event = one(tmp_path, path=Path("acts") / "act_01", odd=Odd(), nan=float("nan"),
                inf=float("inf"), big=10 ** 30, items=(1, 2), group={3, 3}, loop=loop,
                none=None, flag=True)
    assert event["path"] in {"acts/act_01", "acts\\act_01"}
    assert event["odd"] == "<Odd thing>"
    assert event["nan"] == "nan" and event["inf"] == "inf"
    assert event["big"] == str(10 ** 30)
    assert event["items"] == [1, 2] and event["group"] == [3]
    assert event["none"] is None and event["flag"] is True
    assert "<nested too deep>" in json.dumps(event["loop"])


def test_emit_never_raises(tmp_path):
    folder = tmp_path / "events.jsonl"
    folder.mkdir()
    trace = TraceWriter(folder, run_id="r")      # a folder: every write fails
    trace.emit("a", "e", text="lost")

    class Explodes:
        def __repr__(self) -> str:
            raise RuntimeError("no repr")

    good, run_dir = writer(tmp_path)
    good.emit("a", "bad", thing=Explodes())      # swallowed
    good.emit("a", "next")
    assert [e["event"] for e in read_events(run_dir)] == ["next"]


# --------------------------------------------------------------------- #
# scrubbing                                                              #
# --------------------------------------------------------------------- #

def test_the_home_folder_becomes_a_tilde(tmp_path, person):
    home = str(person)
    event = one(tmp_path, cwd=f"{home}/Math-To-Manim/runs", workdir=person / "x" / "y.py",
                args={"file_path": f"{home}/film_numbers.py"},
                other="/home/somebody/secret.txt and /Users/ada/Desktop/a.png",
                windows=r"C:\Users\Ada\Documents\film.py", forward="C:/Users/Ada/film.py",
                escaped="C:\\\\Users\\\\Ada\\\\film.py", url="https://github.com/home/readme")
    text = json.dumps(event)
    assert home not in text
    assert event["cwd"] == "~/Math-To-Manim/runs"
    assert event["workdir"].replace("\\", "/") == "~/x/y.py"
    assert event["args"] == {"file_path": "~/film_numbers.py"}
    assert event["other"] == "~/secret.txt and ~/Desktop/a.png"
    assert event["windows"] == r"~\Documents\film.py"
    assert event["forward"] == "~/film.py"
    assert event["escaped"] == "~\\\\film.py"
    assert event["url"] == "https://github.com/home/readme"


def test_the_user_name_is_removed(tmp_path, person):
    event = one(tmp_path, text="made by maryam on MARYAM-PC; maryams and Mirzakhani stay",
                key_with_name={"maryam": 1})
    assert event["text"] == "made by <user> on <user>-PC; maryams and Mirzakhani stay"
    assert event["key_with_name"] == {"<user>": 1}


def test_a_login_name_that_is_a_plain_word_is_kept(tmp_path, monkeypatch):
    for variable in ("USER", "USERNAME", "LOGNAME"):
        monkeypatch.setenv(variable, "root")
    monkeypatch.setattr(trace_module.getpass, "getuser", lambda: "root")
    event = one(tmp_path, text="the square root of 2 and a root of unity")
    assert event["text"] == "the square root of 2 and a root of unity"


def test_email_addresses_are_removed(tmp_path):
    event = one(tmp_path, text="write to ada.lovelace+films@example.co.uk or bob@site.org.",
                latex=r"x \in A @ B")
    assert event["text"] == "write to <email> or <email>."
    assert event["latex"] == r"x \in A @ B"


def _fake(*parts: str) -> str:
    """A fake credential, joined at run time so that secret scanners skip the source."""
    return "".join(parts)


_ALPHA = "AbCdEfGhIjKlMnOpQrStUvWxYz"


@pytest.mark.parametrize("secret", [
    _fake("sk-", "ant-api03-", _ALPHA, "0123456789"),
    _fake("sk-", "proj-", _ALPHA[:24]),
    _fake("hf", "_", _ALPHA, "012345"),
    _fake("gh", "p_", _ALPHA, "0123456789"),
    _fake("github", "_pat_", "11ABCDEFG0abcdefghijkl_mnopqrstuvwxyz"),
    _fake("AK", "IA", "IOSFODNN7", "EXAMPLE"),
    _fake("xo", "xb-", "1234567890-abcdefghij"),
    _fake("ey", "JhbGciOiJIUzI1NiJ9", ".", "ey", "JzdWIiOiIxMjM0NTY3ODkwIn0", ".",
          "fakesignature", "fakesignature0123456789"),
])
def test_known_key_formats_are_removed(tmp_path, secret):
    event = one(tmp_path, text=f"export X={secret} done", nested={"list": [secret]})
    assert secret not in json.dumps(event)
    assert "<secret>" in event["text"] and event["nested"]["list"] == ["<secret>"]


def test_bearer_tokens_are_removed(tmp_path):
    header = _fake("Authorization: ", "Bearer ", "abcdefghijklmnop", "1234.5678")
    event = one(tmp_path, header=header)
    assert event["header"] == "Authorization: Bearer <secret>"


@pytest.mark.parametrize("text, expected", [
    (_fake("API_KEY=", "0123456789abcdef", "0123456789abcdef"), "API_KEY=<secret>"),
    (_fake('"token": "', "QUJDREVGR0hJSktMTU5P", "UFFSU1RVVldYWVoxMjM0NTY=", '"'),
     '"token": "<secret>"'),
    (_fake("the secret is ", "aB3dE6gH9jK2mN5p", "Q8sT1vW4yZ7bC0eF3"), "the secret is <secret>"),
    (_fake("password: ", "0123456789ABCDEF", "0123456789ABCDEF0123"), "password: <secret>"),
])
def test_long_strings_after_key_token_or_secret_are_removed(tmp_path, text, expected):
    assert one(tmp_path, text=text)["text"] == expected


def test_ordinary_text_after_those_words_is_kept(tmp_path):
    kept = [
        "the key idea is that every orbit is a great circle",
        "the key acts/act_03/draft_frames/d01/t_0012.png was read",
        "sha256 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
        "tokens: 15042 in, 311 out",
        "keyboardABCDEFGH1234abcdEFGH1234abcdEFGH1234",
    ]
    for text in kept:
        assert one(tmp_path, text=text)["text"] == text


def test_a_field_named_like_a_secret_is_removed(tmp_path):
    event = one(tmp_path, api_key="0123456789abcdef0123456789abcdef",
                env={"HF_TOKEN": "AbCdEf0123456789AbCdEf0123456789xyz", "MODE": "draft"},
                prompt_sha="0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
                usage={"input_tokens": 1200, "output_tokens": 80}, key="act_03")
    assert event["api_key"] == "<secret>"
    assert event["env"] == {"HF_TOKEN": "<secret>", "MODE": "draft"}
    assert len(event["prompt_sha"]) == 64          # a hash under a plain name stays
    assert event["usage"] == {"input_tokens": 1200, "output_tokens": 80}
    assert event["key"] == "act_03"


def test_secret_values_of_the_environment_are_removed(tmp_path, monkeypatch):
    monkeypatch.setenv("MY_SERVICE_TOKEN", "plain-words-as-a-secret")
    monkeypatch.setenv("FABLE_MODEL", "claude-fable-5-2")
    event = one(tmp_path, text="it printed plain-words-as-a-secret", model="claude-fable-5-2")
    assert event["text"] == "it printed <secret>"
    assert event["model"] == "claude-fable-5-2"


def test_scrub_text_is_the_same_cleaning_for_one_string(person):
    home = str(person)
    assert scrub_text(f"{home}/a.py by maryam <m@x.org>") == "~/a.py by <user> <<email>>"
    assert scrub_text(_fake("hf", "_", _ALPHA)) == "<secret>"


# --------------------------------------------------------------------- #
# threads                                                                #
# --------------------------------------------------------------------- #

def test_many_threads_write_whole_lines_with_unique_numbers(tmp_path):
    trace, run_dir = writer(tmp_path)
    threads_n, each = 16, 150
    start = threading.Barrier(threads_n)

    def work(worker: int) -> None:
        start.wait()
        for index in range(each):
            trace.emit(f"act-writer-{worker}", "tool", tool="render_draft", n=index,
                       text="frame " * 50)

    threads = [threading.Thread(target=work, args=(n,)) for n in range(threads_n)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=60)
    lines = (run_dir / "trace" / "events.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == threads_n * each
    events = [json.loads(line) for line in lines]          # every line is whole JSON
    assert [e["seq"] for e in events] == list(range(1, threads_n * each + 1))
    for worker in range(threads_n):
        mine = [e["n"] for e in events if e["agent"] == f"act-writer-{worker}"]
        assert mine == list(range(each))                   # the order of one thread is kept


def test_two_writers_on_two_runs_do_not_mix(tmp_path):
    first = TraceWriter(tmp_path / "one" / "trace" / "events.jsonl", run_id="one")
    second = TraceWriter(tmp_path / "two" / "trace" / "events.jsonl", run_id="two")

    def work(trace: TraceWriter) -> None:
        for index in range(100):
            trace.emit("a", "e", n=index)

    threads = [threading.Thread(target=work, args=(t,)) for t in (first, second, first, second)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=60)
    for name in ("one", "two"):
        events = read_events(tmp_path / name)
        assert len(events) == 200 and {e["run_id"] for e in events} == {name}
        assert [e["seq"] for e in events] == list(range(1, 201))


# --------------------------------------------------------------------- #
# reading and export                                                     #
# --------------------------------------------------------------------- #

def test_read_events_skips_broken_lines(tmp_path):
    assert read_events(tmp_path / "no-run") == []
    trace, run_dir = writer(tmp_path)
    trace.emit("a", "one")
    path = run_dir / "trace" / "events.jsonl"
    with path.open("a", encoding="utf-8") as handle:
        handle.write('{"seq": 2, "event": "cut off\n\n[1, 2]\n')
    trace.emit("a", "two")
    assert [e["event"] for e in read_events(run_dir)] == ["one", "two"]


def test_export_rows_are_flat(tmp_path):
    trace, run_dir = writer(tmp_path, run_id="film-7")
    trace.emit("act-writer-2", "tool", tool="mcp__fable__render_draft", seconds=41.5,
               args={"x": 1})
    trace.emit("act-writer-2", "turn_end", turns=12, cost_usd=1.25, seconds=300,
               usage={"input_tokens": 5}, text="done", error=None)
    trace.emit("showrunner", "phase", name="story", status="completed")
    rows = export_rows(run_dir)
    assert [list(row) for row in rows] == [list(trace_module.EXPORT_COLUMNS)] * 3
    tool, turn, phase = rows
    assert tool["run_id"] == "film-7" and tool["seq"] == 1 and tool["agent"] == "act-writer-2"
    assert tool["event"] == "tool" and tool["tool"] == "mcp__fable__render_draft"
    assert tool["seconds"] == 41.5 and tool["turns"] is None and tool["cost_usd"] is None
    assert json.loads(tool["payload"]) == {"args": {"x": 1}}
    assert turn["turns"] == 12 and turn["cost_usd"] == 1.25 and turn["seconds"] == 300.0
    assert isinstance(turn["seconds"], float) and turn["tool"] is None
    assert json.loads(turn["payload"]) == {"usage": {"input_tokens": 5}, "text": "done",
                                           "error": None}
    assert phase["tool"] is None and phase["seconds"] is None
    assert json.loads(phase["payload"]) == {"name": "story", "status": "completed"}
    assert all(isinstance(row["payload"], str) and row["ts"] for row in rows)


def test_write_export_writes_jsonl_and_counts(tmp_path):
    trace, run_dir = writer(tmp_path)
    for index in range(5):
        trace.emit("a", "e", n=index, text="Alpöge")
    out = tmp_path / "out" / "traces.jsonl"
    assert write_export(run_dir, out) == 5
    lines = out.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 5
    assert json.loads(lines[4])["seq"] == 5
    assert json.loads(json.loads(lines[0])["payload"]) == {"n": 0, "text": "Alpöge"}
    assert write_export(tmp_path / "empty-run", tmp_path / "none.jsonl") == 0
    assert (tmp_path / "none.jsonl").read_text(encoding="utf-8") == ""


def test_home_pattern_is_fast_on_hostile_input():
    """Many backslashes after a drive letter must not cause slow backtracking (CodeQL py/redos)."""
    import time

    from fable.trace import scrub_text

    for text in ("a:" + "\\" * 5000 + "!", "a:\\users" + "\\" * 5000 + "!"):
        started = time.perf_counter()
        scrub_text(text)
        assert time.perf_counter() - started < 0.5
