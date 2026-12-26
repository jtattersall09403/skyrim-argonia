"""`python -m tools.places finish <place>` (tools/places/finish.py): what is kept, where a stopped chain goes on, and the one
admission, on small stand-in steps; and what the real steps are and stand on, on made-up place files."""
import contextlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from tools.places import finish as F

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def bench(tmp_path, monkeypatch):
    """Three heavy steps and a light last one, each reading a file of its own and noting its runs; `one` is read by two."""
    monkeypatch.setenv("DEPLOY_KEY_DIR", str(tmp_path / "keys"))
    for n in ("one", "two", "three"):
        (tmp_path / n).write_text("a")

    class Bench:
        home, rooms = tmp_path / "home", []

        def step(self, name, reads, heavy=True, do=""):
            cmd = [sys.executable, "-c", f"import os, sys\nopen({str(tmp_path / 'ran')!r}, 'a').write("
                   f"{name!r} + ':' + os.environ.get('ARGONIA_HEAVY_HELD', '-') + ' ')\n{do}"]
            return F.Step(name, cmd, lambda: {f"file {r}": (tmp_path / r).read_text() for r in reads}, heavy)

        def steps(self, **do):
            return [self.step("first", ["one"], do=do.get("first", "")), self.step("second", ["one", "two"], do=do.get("second", "")),
                    self.step("third", ["three"], do=do.get("third", "")), self.step("last", ["three"], heavy=False, do=do.get("last", ""))]

        @contextlib.contextmanager
        def admit(self, names):
            self.rooms.append(["in", *names])
            try:
                yield
            finally:
                self.rooms.append("out")

        def run(self, steps=None, **kw):
            (tmp_path / "ran").write_text("")
            rc = F.chain("farm", steps or self.steps(), self.home, self.admit, **kw)
            return rc, [x.split(":")[0] for x in (tmp_path / "ran").read_text().split()]
    b = Bench()
    b.dir = tmp_path
    return b


def test_a_second_call_runs_nothing_and_asks_for_no_room(bench, capsys):
    assert bench.run() == (0, ["first", "second", "third", "last"])
    bench.rooms.clear()
    capsys.readouterr()
    assert bench.run() == (0, [])
    assert bench.rooms == []
    out = capsys.readouterr().out
    assert out.count("nothing it reads has changed") == 8 and "every step asked for has passed" in out


def test_only_the_steps_that_read_a_changed_thing_run_again(bench, capsys):
    bench.run()
    (bench.dir / "two").write_text("b")
    assert bench.run() == (0, ["second"])
    assert "1 changed: file two" in capsys.readouterr().out
    (bench.dir / "one").write_text("b")
    assert bench.run() == (0, ["first", "second"])


def test_a_failed_step_stops_the_chain_and_the_next_call_goes_on_from_it(bench, capsys):
    bad = bench.steps(second="print('the wall is through the bench'); sys.exit(3)")
    assert bench.run(bad) == (3, ["first", "second"])
    out = capsys.readouterr().out
    assert "second failed (exit 3)" in out and "  the wall is through the bench" in out
    table = out[out.rindex("finish farm\n"):]
    assert [ln.split()[:2] for ln in table.splitlines()[2:6]] == [["first", "ran"], ["second", "FAILED"], ["third", "not"], ["last", "not"]]
    assert bench.rooms[-1] == "out"                 # the room is given back
    assert bench.run() == (0, ["second", "third", "last"])


def test_a_step_that_fails_when_asked_again_by_name_has_no_pass_left(bench):
    bench.run()
    assert bench.run(bench.steps(second="sys.exit(1)"), only="second") == (1, ["second"])
    assert bench.run() == (0, ["second"])


def test_room_is_asked_once_for_the_heavy_steps_and_given_back_before_the_light_last_one(bench):
    seen = bench.dir / "ran"
    bench.run()
    assert seen.read_text().split() == ["first:1", "second:1", "third:1", "last:-"]
    assert bench.rooms == [["in", "first", "second", "third"], "out"]
    bench.rooms.clear()
    (bench.dir / "three").write_text("b")
    bench.run()                                      # a resumed chain says it is the third step alone
    assert bench.rooms == [["in", "third"], "out"]


def test_from_runs_the_step_named_then_goes_on_and_only_runs_it_alone(bench, capsys):
    bench.run()
    assert bench.run(only="second") == (0, ["second"])
    (bench.dir / "three").write_text("b")
    assert bench.run(start="second") == (0, ["second", "third", "last"])
    assert bench.run(start="second") == (0, ["second"])       # what follows is kept as ever
    assert "the others were not looked at" in capsys.readouterr().out


def test_a_file_changed_by_hand_while_its_step_runs_is_not_taken_as_judged(bench, capsys):
    edit = f"open({str(bench.dir / 'two')!r}, 'w').write('b')"
    assert bench.run(bench.steps(second=edit))[0] == 1
    out = capsys.readouterr().out
    assert "changed while it ran: file two" in out and "not finished: files changed under second" in out
    assert bench.run() == (0, ["second"])


def test_what_a_step_itself_writes_is_part_of_its_key(bench):
    """The build's plugin: written by the step, so the key is taken after it; gone or another's, the step runs again."""
    made = bench.dir / "made"
    s = F.Step("build", [sys.executable, "-c", f"open({str(made)!r}, 'w').write('esp')"],
               lambda: {"the plugin written": made.read_text() if made.exists() else "missing"})
    assert F.chain("farm", [s], bench.home, bench.admit) == 0
    made_at = made.stat().st_mtime_ns
    assert F.chain("farm", [s], bench.home, bench.admit) == 0 and made.stat().st_mtime_ns == made_at
    made.unlink()
    assert F.chain("farm", [s], bench.home, bench.admit) == 0 and made.exists()


def test_a_step_whose_reads_cannot_be_told_runs_every_time(bench, capsys):
    def lost():
        raise ValueError("no model here")
    s = F.Step("draft", bench.step("draft", []).cmd, lost)
    assert bench.run([s]) == (0, ["draft"]) and bench.run([s]) == (0, ["draft"])
    assert "no model here" in capsys.readouterr().out


def test_a_step_not_asked_for_is_said_and_holds_nothing_up(bench, capsys):
    steps = [F.Step("furnish", None, lambda: {}), *bench.steps()]
    assert bench.run(steps)[0] == 0
    assert "furnish  not asked for" in capsys.readouterr().out


STOPPED = """
import contextlib, sys
from pathlib import Path
from tools.places import finish as F
import signal
signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
d = Path(sys.argv[1])
@contextlib.contextmanager
def admit(names):
    try:
        yield
    finally:
        (d / "given-back").write_text("")
slow = f"import os, time; open({str(d / 'pid')!r}, 'w').write(str(os.getpid())); time.sleep(60)"
F.chain("farm", [F.Step("first", [sys.executable, "-c", ""], lambda: {"a": "1"}),
                 F.Step("second", [sys.executable, "-c", slow], lambda: {"b": "1"})], d / "home", admit)
"""


def test_a_run_stopped_in_the_middle_keeps_what_had_passed_and_leaves_nothing_running(bench):
    p = subprocess.Popen([sys.executable, "-c", STOPPED, str(bench.dir)], cwd=ROOT, stdout=subprocess.DEVNULL)
    pid = bench.dir / "pid"
    for _ in range(300):
        if pid.exists() and pid.read_text():
            break
        time.sleep(0.05)
    p.send_signal(signal.SIGTERM)
    assert p.wait(20) == 143
    with pytest.raises(ProcessLookupError):
        os.kill(int(pid.read_text()), 0)
    assert (bench.dir / "given-back").exists()
    assert (bench.home / "first.json").exists() and not (bench.home / "second.json").exists()


def test_the_admission_is_the_machines_own_and_its_kind_says_the_steps(monkeypatch):
    from tools.places import heavy_lock as H
    kinds = []
    monkeypatch.setattr(H, "heavy_lock", lambda kind: kinds.append(kind) or contextlib.nullcontext())
    with F.admission("farm", ["build", "check"]):
        pass
    assert kinds == ["places finish farm only=build,check"] and H._only(kinds[0]) == {"build", "check"}


def test_one_finish_of_a_place_at_a_time(tmp_path):
    with F.alone(tmp_path), pytest.raises(SystemExit, match="another finish"):
        with F.alone(tmp_path):
            pass


# ---- the real steps -------------------------------------------------------------------------------------------------

class Asked:
    place_id, rooms_from, rooms, write, stills = "farm", None, None, None, []


def test_the_steps_are_the_commands_a_hand_would_run_in_the_skills_order(tmp_path, monkeypatch):
    from tools.places import built
    a = Asked()
    steps = F.steps_of(a)
    assert tuple(s.name for s in steps) == F.STEPS
    said = {s.name: s.cmd and " ".join(s.cmd[2:]) for s in steps}
    assert said == {"furnish": None, "tables": "tools.newworld.refresh", "draft": "tools.places draft check farm",
                    "edit": "tools.places build farm", "check": "tools.places verify farm", "stills": None}
    monkeypatch.setattr(built, "record", lambda *_: {"parts": {}})          # once made, its changes are edits of what is built
    assert next(s.cmd for s in F.steps_of(a) if s.name == "edit")[3:] == ["built", "edit", "farm", "--changed", "--why", "finished"]
    (tmp_path / "Hall").mkdir()
    (tmp_path / "Hall/furnish.json").write_text("{}")
    a.rooms_from, a.write, a.stills = str(tmp_path), "the hall furnished", ["Hall:door", "at:barrel"]
    said = {s.name: s.cmd for s in F.steps_of(a)}
    assert said["furnish"][2:] == ["tools.places", "furnish", "farm", "--from", str(tmp_path), "--write", "the hall furnished"]
    assert said["stills"][3:7] == ["look", "farm", "stills", "Hall:door"] and "--sheet" in said["stills"]


@pytest.fixture
def tree(tmp_path, monkeypatch):
    """A made-up tree of one place, its neighbour and the shared sources."""
    monkeypatch.setenv("DEPLOY_KEY_DIR", str(tmp_path / "keys"))
    nw = tmp_path / "newworld"
    for f, text in {"places/farm/place.json": "{}", "places/farm/refs.jsonl": "1", "places/farm/timelog.jsonl": "1", "places/farm/STATE.md": "1",
                    "places/farm/formids.json": "{}", "places/rulings.jsonl": "", "sources/people/farm.json": "{}", "sources/people/fort.json": "{}",
                    "story/quests/main/MN01.yaml": "at: farm", "story/quests/main/MN02.yaml": "at: fort",
                    "story/data/db/place_gives.jsonl": '{"place_id": "farm", "seq": 1}\n{"place_id": "fort", "seq": 1}\n'}.items():
        (nw / f).parent.mkdir(parents=True, exist_ok=True)
        (nw / f).write_text(text)
    return nw


@pytest.mark.parametrize("rel, counts", [("refs.jsonl", True), ("spaces/exterior/refs.jsonl", True), ("timelog.jsonl", False),
                                         ("STATE.md", False), ("formids.json", False)])
def test_a_places_files_count_but_its_notes_and_the_ids_the_build_gives(tree, rel, counts):
    was = F.place_files("farm", tree / "places")
    f = tree / "places/farm" / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("2")
    assert (F.place_files("farm", tree / "places") != was) is counts


@pytest.mark.parametrize("rel, text, counts", [
    ("sources/people/farm.json", "[]", True), ("sources/people/fort.json", "[]", False),
    ("story/quests/main/MN01.yaml", "at: farm, by night", True), ("story/quests/main/MN02.yaml", "at: fort, by night", False),
    ("places/rulings.jsonl", "{}", True),
    ("story/data/db/place_gives.jsonl", '{"place_id": "farm", "seq": 1}\n{"place_id": "fort", "seq": 2}\n', False),
    ("story/data/db/place_gives.jsonl", '{"place_id": "farm", "seq": 2}\n{"place_id": "fort", "seq": 1}\n', True)])
def test_a_shared_source_counts_by_what_it_says_of_the_place(tree, rel, text, counts):
    was = F.named("farm", tree.parent)
    (tree / rel).write_text(text)
    assert (F.named("farm", tree.parent) != was) is counts


def test_the_real_steps_say_what_they_stand_on(tmp_path, monkeypatch):
    """Over a real place's files, with no game file here: the parts are told, and a moved piece moves each step that reads it."""
    monkeypatch.setenv("DEPLOY_KEY_DIR", str(tmp_path / "keys"))
    from tools.places import build as B
    from tools.places.draft import walkclear
    monkeypatch.setattr(walkclear, "paving", lambda pdir: [])           # read from the kits' models, which no clone holds
    monkeypatch.setattr(F, "code", lambda module, home=None: module)      # its own test is below
    monkeypatch.setattr(B, "WORLD_ESM", tmp_path / "world.esm")
    places = tmp_path / "newworld/places"
    shutil.copytree(B.PLACES / "farm-m6-m64", places / "farm-m6-m64")
    monkeypatch.setattr(B, "PLACES", places)
    all_of = {"draft": F.draft_reads, "edit": F.edit_reads, "check": F.check_reads}
    was = {n: f("farm-m6-m64") for n, f in all_of.items()}
    assert was["edit"]["what is built"] == was["check"]["what is built"] and was["check"]["the built check"] == "does not stand"
    refs = places / "farm-m6-m64/spaces/exterior/refs.jsonl"
    refs.write_text(refs.read_text().replace('"scale"', '"scale" ', 1) + "\n")
    for n, f in all_of.items():
        assert any("spaces/exterior/refs.jsonl" in k for k in F.moved(was[n], f("farm-m6-m64"))), n


def test_the_code_a_step_runs_counts_by_its_syntax_and_is_worked_out_once(tmp_path, monkeypatch):
    from tools.newworld import codekey
    asked = []
    monkeypatch.setattr(F, "ROOT", tmp_path)
    monkeypatch.setattr(codekey, "closure", lambda m: asked.append(m) or [tmp_path / "tools/a.py"])
    monkeypatch.setattr(codekey, "files_digest", lambda fs: codekey.code_digest(fs[0].read_bytes(), "a.py").hex())
    (tmp_path / "tools").mkdir()
    a = tmp_path / "tools/a.py"
    a.write_text("x = 1\n")
    one = F.code("a", tmp_path / "home")
    assert F.code("a", tmp_path / "home") == one and asked == ["a"]
    a.write_text("x = 1   # said better\n")
    assert F.code("a", tmp_path / "home") == one
    a.write_text("x = 2\n")
    assert F.code("a", tmp_path / "home") != one


def test_the_reads_are_asked_of_a_process_of_their_own(tmp_path, monkeypatch):
    monkeypatch.setenv("DEPLOY_KEY_DIR", str(tmp_path / "keys"))
    got = F.asked_apart(["farm-m6-m64"], "check")
    assert got["file place.json"] and "versions" in got
    with pytest.raises(RuntimeError):
        F.asked_apart(["no-such-place"], "check")


@pytest.mark.parametrize("argv", [["farm-m6-m64", "--only", "stills"], ["farm-m6-m64", "--from", "furnish"], ["farm-m6-m64", "--write", "x"],
                                  ["no-such-place"], ["farm-m6-m64", "--from", "draft", "--only", "check"]])
def test_a_call_that_cannot_be_meant_is_refused_before_anything_runs(argv):
    with pytest.raises(SystemExit) as e:
        F.main(argv)
    assert e.value.code == 2


def test_the_time_log_holds_the_steps_and_not_the_chain(tmp_path, monkeypatch):
    from tools.places import timelog
    monkeypatch.setenv("ARGONIA_PLACES_DIR", str(tmp_path))
    (tmp_path / "farm").mkdir()
    (tmp_path / "farm/timelog.jsonl").write_text(json.dumps({"t": "pass", "edge": "start", "at": 1, "id": "p", "tree": timelog.tree()}) + "\n")
    for argv in (["finish", "farm"], ["check", "farm"]):
        timelog.record(argv, {"start": time.time(), "depth": 0, "queue": 0.0}, 0)
    assert [r["verb"] for r in timelog.load("farm") if r["t"] == "cmd"] == ["check"]
