"""The lane check's place step: rows changed since the merge base, the rules they reach, findings attributed."""
import json
import os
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
    assert L.rules_reached(["spaces/exterior/refs.jsonl"]) == {"seat", "lights", "signs", "ways", "doors", "blocks", "kits", "links", "stock"}
    assert L.rules_reached(["kit_blocks.json"]) == {"blocks"}
    assert L.rules_reached(["promises.jsonl"]) == {"promises"}
    assert L.rules_reached(["outdoors.json"]) == set()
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


def test_a_rule_newer_than_the_place_owes_its_findings_as_a_levelling(tmp_path):
    r = tmp_path / "r"
    (r / "newworld/places/p").mkdir(parents=True)
    (r / "tools/places").mkdir(parents=True)

    def g(*a, **k):
        subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True, env={**os.environ, **k})
    g("init", "-q")
    (r / "newworld/places/p/place.json").write_text("{}")
    g("add", "."); g("-c", "user.name=a", "-c", "user.email=a@a", "commit", "-qm", "place",
                    GIT_COMMITTER_DATE="2026-01-01T00:00:00", GIT_AUTHOR_DATE="2026-01-01T00:00:00")
    assert L.owner_of("ways", "p", "HEAD", r)[1] == "place"
    (r / "tools/places/ways.py").write_text("#")
    g("add", "."); g("-c", "user.name=a", "-c", "user.email=a@a", "commit", "-qm", "new rule",
                    GIT_COMMITTER_DATE="2026-01-02T00:00:00", GIT_AUTHOR_DATE="2026-01-02T00:00:00")
    c, kind = L.owner_of("ways", "p", "HEAD", r)
    assert kind == "levelling" and "new rule" in c
    L.record_mains("p", ["x"], c, tmp_path / "s", kind=kind)
    assert "a levelling" in L.mains_owed(tmp_path / "s")[0]


def test_a_finding_of_mains_the_lane_check_no_longer_finds_is_cured(tmp_path):
    st = tmp_path / "s"
    L.record_mains("p", ["way p.W: p.X stands in the walk", "sign p.S: hangs in the air"], "c1", st, rule="ways")
    # ways judged again over the changed row p.W, which it no longer finds; the sign's rule did not run
    assert L.cure_mains("p", {"ways"}, {"p.W"}, [], st) == 1
    owed = L.mains_owed(st)
    assert len(owed) == 1 and "1 finding" in owed[0]
    # found again later: recorded again
    assert L.record_mains("p", ["way p.W: p.X stands in the walk"], "c2", st, rule="ways") == 1


def test_a_whole_place_rule_cures_what_it_no_longer_finds(tmp_path):
    """The promises rule reads every promise: Nenria's looter stayed owed for hours after his bones lay in the hall."""
    st = tmp_path / "state"
    st.mkdir()
    L.record_mains("p", ["promise a8 (a dead looter): open: no row holds a body"], "c1", st, rule="promises")
    L.record_mains("p", ["way p.W: p.X stands in the walk"], "c1", st, rule="ways")
    assert L.cure_mains("p", {"promises", "ways"}, set(), [], st) == 1   # the walk's row was not judged again
    assert "p.X" in L.mains_owed(st)[0]


def test_seat_stamp_reaches_nothing(tmp_path):
    """seat's ground sha in place.json is bookkeeping: it never sends a land change to every rule (Gideon, 1,792 s)."""
    r = _repo(tmp_path)
    (r / "newworld/places/p/place.json").write_text('{"ground": {"sha": "x"}, "agent_saves_applied": ["s"]}')
    assert L.changed_files("p", L.merge_base("base", r), r) == []


def test_land_change_reaches_only_refs_on_moved_vertices(tmp_path):
    r = _repo(tmp_path)
    pdir = r / "newworld/places/p"
    (pdir / "spaces/exterior/refs.jsonl").write_text(
        '{"id": "near", "pos": [256, 256, 0]}\n{"id": "far", "pos": [40000, 40000, 0]}\n')
    (pdir / "land.jsonl").write_text('{"cell": [0, 0], "verts": [[2, 2, -8.0], [5, 5, 1.0]]}\n')
    g = lambda *a: subprocess.run(["git", "-C", str(r), "-c", "user.email=t@t", "-c", "user.name=t", *a],  # noqa: E731
                                  check=True, capture_output=True)
    g("add", ".")
    g("commit", "-qm", "land")
    g("branch", "-f", "base")
    mb = L.merge_base("base", r)
    assert L.land_refs("p", mb, r) == set()   # nothing moved
    # one vertex's height truly differs; the same summed height written as two rows moves nothing
    (pdir / "land.jsonl").write_text('{"cell": [0, 0], "verts": [[2, 2, -4.0], [5, 5, 1.0]]}\n'
                                     '{"cell": [0, 0], "verts": [[2, 2, -4.0]]}\n'
                                     '{"cell": [0, 0], "verts": [[3, 3, 6.0]]}\n')
    assert L.land_refs("p", mb, r) == {"near"}
    assert L.kw("seat", None, {"near"}) == {"rows": {"near"}}


def test_a_change_of_the_stock_source_alone_reaches_the_stock_rules_and_no_other(tmp_path, capsys):
    """Goods live outside the place's folder: a wrong ware reached main because no lane check looked there."""
    r = _repo(tmp_path)
    src = r / "newworld/sources/stock/places/p.json"
    src.parent.mkdir(parents=True)
    src.write_text('{"traders": []}')
    mb = L.merge_base("base", r)
    assert L.changed_files("p", mb, r) == [L.STOCK] and L.rules_reached([L.STOCK]) == {"stock"}
    assert L.rules_reached(["stock_owed.jsonl"]) == {"stock"}

    def scoped(pid, rules, places=None, spaces=None, rows=None):
        assert rules == {"stock"}
        return ["stock ceiling: trader p.a: old"] + ([] if places else ["stock never: trader p.a: new"])
    assert L.run("p", "base", r, scoped) == 1
    out = capsys.readouterr().out
    assert "FAIL stock never: trader p.a: new" in out and "main's: stock ceiling" in out and "FAIL stock ceiling" not in out


def test_a_street_whose_row_changed_is_held_to_the_bar(tmp_path, monkeypatch):
    calls = []

    def fake(cmd, **k):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 1, "BARE quayside 1   street 80 m2  dressed 1.0%\n     quayside 2  street 90 m2\n", "")
    monkeypatch.setattr(L.subprocess, "run", fake)
    assert L.bare_streets("p", "abc", ["people.jsonl"], tmp_path) == [] and not calls
    assert L.bare_streets("p", "abc", ["outdoors.json"], tmp_path) == ["BARE quayside 1 street 80 m2 dressed 1.0%"]
    assert calls[0][-2:] == ["--changed", "abc"]


def test_a_room_not_changed_since_is_not_judged_again_and_each_is_judged_alone(tmp_path, monkeypatch):
    """2026-12-25: a cure in Gideon alone judged eight places again, 40 minutes; a 22 s check held 3 GB of the places before it."""
    from tools.places import lanecheck as LC
    from tools.places.draft import check as dcheck
    from tools.places.draft import rowcache
    monkeypatch.setattr(LC, "START", "fork")          # the stand-ins below reach a copy of this process alone
    monkeypatch.setattr(rowcache, "_volatile", lambda p: "said" in p or "/rows" in p)     # a test's files lie under /tmp
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    monkeypatch.delenv("ARGONIA_DRAFT_NOCACHE", raising=False)
    monkeypatch.delenv("ARGONIA_ROWCACHE_VERIFY", raising=False)
    for n in "AB":
        (tmp_path / n).write_text("one")
    said = tmp_path / "said"

    def scoped(pid, names, spaces=None, places=None):
        room = next(iter(spaces))
        with said.open("a") as f:
            f.write(room)
        return [f"{room} {(tmp_path / room).read_text()}"]
    monkeypatch.setattr(dcheck, "scoped", scoped)
    assert LC.alone("p", {"rooms"}, spaces={"A", "B"}) == ["A one", "B one"] == LC.alone("p", {"rooms"}, spaces={"A", "B"})
    assert said.read_text() == "AB"
    (tmp_path / "B").write_text("three")
    assert LC.alone("p", {"rooms"}, spaces={"A", "B"}) == ["A one", "B three"] and said.read_text() == "ABB"
    LC.alone("p", {"rooms"}, spaces={"A"}, places=tmp_path)
    assert said.read_text() == "ABBA"                                        # another tree's is never kept
