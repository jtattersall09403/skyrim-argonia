"""The lane check's place step: rows changed since the merge base, the rules they reach, findings attributed."""
import json
import subprocess
from pathlib import Path

import pytest

from tools.places import lanecheck as L


@pytest.fixture(autouse=True)
def _scratch_state(tmp_path, monkeypatch):
    """A test never writes the live ledgers the tick reads."""
    monkeypatch.setattr(L, "STATE", tmp_path / "state")


def _repo(tmp: Path) -> Path:
    r = tmp / "repo"
    pdir = r / "newworld/places/p"
    (pdir / "spaces/exterior").mkdir(parents=True)
    (pdir / "place.json").write_text("{}")
    (pdir / "spaces/exterior/refs.jsonl").write_text('{"id": "a", "z": 1}\n{"id": "b", "z": 2}\n')
    (pdir / "timelog.jsonl").write_text("")
    g = lambda *a: subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True)  # noqa: E731
    g("init", "-q", "-b", "main")
    g("-c", "user.email=t@t", "-c", "user.name=t", "add", ".")
    g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base")
    g("branch", "base")
    return r


def test_rules_reached():
    assert L.rules_reached(["spaces/exterior/refs.jsonl"]) == {"seat", "lights", "signs", "ways", "doors"}
    assert L.rules_reached(["promises.jsonl"]) == {"promises"}
    assert L.rules_reached(["place.json"]) == set(L.ALL)


def test_changed_rows_and_quiet_files(tmp_path):
    r = _repo(tmp_path)
    pdir = r / "newworld/places/p"
    (pdir / "spaces/exterior/refs.jsonl").write_text('{"id": "a", "z": 1}\n{"id": "b", "z": 9}\n{"id": "c"}\n')
    (pdir / "timelog.jsonl").write_text('{"t": 1}\n')
    mb = L.merge_base("base", r)
    files = L.changed_files("p", mb, r)
    assert files == ["spaces/exterior/refs.jsonl"]   # a time log reaches no rule
    assert L.changed_ids("p", mb, files, r) == {"b", "c"}


def test_attribution_by_merge_base(tmp_path, capsys, monkeypatch):
    """A finding the merge base already has is main's: printed apart, ledgered, never blocking; a new one blocks."""
    r = _repo(tmp_path)
    monkeypatch.setattr(L, "STATE", tmp_path / "state")
    pdir = r / "newworld/places/p"
    (pdir / "spaces/exterior/refs.jsonl").write_text('{"id": "a", "z": 1}\n{"id": "b", "z": 9}\n')

    def scoped(pid, rules, places=None, spaces=None, rows=None):
        rows = [json.loads(x) for x in ((places or r / "newworld/places") / pid / "spaces/exterior/refs.jsonl")
                .read_text().splitlines()]
        out = ["a not seated: z 1.0, its rule gives 7.5"] if "seat" in rules else []   # on main already
        return out + [f"{x['id']} floats 9" for x in rows if x.get("z") == 9 and "seat" in rules and "b" == x["id"]]

    assert L.run("p", "base", r, scoped) == 1
    out = capsys.readouterr().out
    assert "FAIL b floats 9" in out and "main's: a not seated" in out
    led = [json.loads(x) for x in (tmp_path / "state" / L.MAINS).read_text().splitlines()]
    assert [x["finding"] for x in led] == ["a not seated: z 1.0, its rule gives 7.5"]
    assert L.mains_owed(tmp_path / "state")[0].startswith("p: 1 finding")
    # the lane mends its own: main's alone never blocks
    (pdir / "spaces/exterior/refs.jsonl").write_text('{"id": "a", "z": 1}\n{"id": "b", "z": 3}\n')
    assert L.run("p", "base", r, scoped) == 0


def test_norm_keeps_ids():
    assert L.norm("LOOK061 at 12.5") != L.norm("LOOK062 at 12.5")
    assert L.norm("x z 995.6") == L.norm("x z 996.1")


def test_place_json_bookkeeping_reaches_nothing(tmp_path):
    r = _repo(tmp_path)
    (r / "newworld/places/p/place.json").write_text('{"agent_saves_applied": ["s1"]}')
    assert L.changed_files("p", L.merge_base("base", r), r) == []
    (r / "newworld/places/p/place.json").write_text('{"draft": {"plan": 1}}')
    assert L.changed_files("p", L.merge_base("base", r), r) == ["place.json"]


def test_door_spaces(tmp_path):
    r = _repo(tmp_path)
    ext = r / "newworld/places/p/spaces/exterior/refs.jsonl"
    ext.write_text(ext.read_text() + '{"id": "d", "door": {"to_space": "Room1"}}\n')
    mb = L.merge_base("base", r)
    assert L.door_spaces("p", mb, L.changed_files("p", mb, r), r) == {"exterior", "Room1"}
    ext.write_text(ext.read_text() + '{"id": "post", "kind": "static"}\n')
    assert L.door_spaces("p", mb, L.changed_files("p", mb, r), r) == {"exterior", "Room1"}
