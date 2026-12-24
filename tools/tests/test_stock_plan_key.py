"""A place's plan key holds what its plan reads and nothing else: its own rows of the stock tables by their read columns
(stock/plan.py key), what its people source gives its people (identities.build_part), its travel rows. Another place's
rows, another place's unique thing, a reason reworded or a comment in the code never makes a place planned again
(2026-12-24: the proving ground was planned again by a fast update with no file of its own changed)."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from tools.places import build as B
from tools.places import identities, keycarry
from tools.places.stock import plan

ROOT = Path(__file__).resolve().parents[2]
PERSON = {"id": "a.P1", "name": "Asha", "sex": "female", "race": "ArgonianRace", "culture_id": "sarpa", "role": "merchant",
          "trade": "eel seller", "wealth": "W2", "household": {"id": "a.household.H", "role": "head"},
          "notes": [{"aspect": "backstory", "text": "She sells eels.", "cites": ["x"]}], "relations": [], "personality": {}}


def _write(d, t, rows):
    (d / f"{t}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


@pytest.fixture
def nw(tmp_path, monkeypatch):
    """A small world of two places, a and b, with stock, people and tables."""
    root = tmp_path / "newworld"
    db = root / "story/data/db"
    for d in (db, root / "sources/stock/places", root / "sources/people", root / "places/a"):
        d.mkdir(parents=True)
    (root / "places/a/place.json").write_text('{"place_id": "a"}\n')
    monkeypatch.setattr(plan, "DB_DIR", db)
    monkeypatch.setattr(plan, "STOCK_SRC", root / "sources/stock")
    monkeypatch.setattr(B, "DB", db)
    for p in "ab":
        (root / f"sources/stock/places/{p}.json").write_text("{}")
    (root / "sources/people/a.json").write_text(json.dumps({"place_id": "a", "people": [PERSON]}))
    (root / "sources/people/lookups.json").write_text("{}")
    (root / "sources/stock/scale.json").write_text(json.dumps(
        {"split": {"value_min": 50, "value_min_why": "w"}, "worn_withdrawn": {"X:1": "why"}, "budget": {"a": 1}}))
    _write(db, "person", [{"id": "a.P1", "place_id": "a", "trade": "eel seller"}, {"id": "b.P1", "place_id": "b"}])
    _write(db, "person_item", [{"person_id": "a.P1", "item_id": "x", "count": 1, "why": "w"},
                               {"person_id": "b.P1", "item_id": "x", "count": 1}])
    _write(db, "stock_loose", [{"place_id": "a", "id": "r1", "item_id": "x"}, {"place_id": "b", "id": "r1", "item_id": "x"}])
    _write(db, "unique_item", [{"id": "u.b", "item_id": "x", "place_id": "b"}])
    _write(db, "lock_level", [{"id": "Novice", "level": 1}])
    return root


def _rows(root, t):
    return [json.loads(ln) for ln in (root / f"story/data/db/{t}.jsonl").read_text().splitlines()]


def test_what_the_plan_does_not_read_leaves_the_stock_key(nw):
    k, db = plan.key("a"), nw / "story/data/db"
    items = _rows(nw, "person_item")
    _write(db, "person_item", [dict(items[0], why="reworded"), dict(items[1], item_id="y"), {"person_id": "b.P2", "item_id": "y"}])
    _write(db, "stock_loose", [{"place_id": "b", "id": "r1", "item_id": "z"}, {"item_id": "x", "id": "r1", "place_id": "a"}])
    _write(db, "unique_item", [{"id": "u.b", "item_id": "z", "place_id": "b"}, {"id": "u.a", "item_id": "x", "place_id": "a"}])
    _write(db, "person", [{"id": "a.P1", "place_id": "a", "trade": "net mender"}, {"id": "b.P1", "place_id": "b"}])
    (nw / "sources/stock/places/a.json").write_text('{"about": "reworded"}')
    sc = json.loads((nw / "sources/stock/scale.json").read_text())
    sc["budget"], sc["split"]["value_min_why"] = {"a": 2}, "reworded"
    (nw / "sources/stock/scale.json").write_text(json.dumps(sc))
    assert plan.key("a") == k


@pytest.mark.parametrize("table,rows", [
    ("person_item", [{"person_id": "a.P1", "item_id": "y", "count": 1}]),
    ("stock_loose", [{"place_id": "a", "id": "r1", "item_id": "z"}]),
    ("person", [{"id": "a.P1", "place_id": "a", "household_id": "a.household.H"}]),
    ("lock_level", [{"id": "Novice", "level": 5}])])
def test_its_own_row_moves_the_stock_key(nw, table, rows):
    k = plan.key("a")
    _write(nw / "story/data/db", table, rows)
    assert plan.key("a") != k


def test_the_splits_rule_moves_the_stock_key(nw):
    k = plan.key("a")
    (nw / "sources/stock/scale.json").write_text(json.dumps({"split": {"value_min": 60}, "worn_withdrawn": {"X:1": "why"}}))
    assert plan.key("a") != k


def test_the_code_is_in_the_key_by_its_declared_version_alone(nw, monkeypatch):
    """A comment in plan.py reads no file of the key; the plan's code is the version places-plan, whose list holds every
    module of the stock the plan runs, so a change of one with no bump and no `Output: none` is named."""
    read = []
    was = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda self: read.append(str(self)) or was(self))
    was_text = Path.read_text
    monkeypatch.setattr(Path, "read_text", lambda self, *a, **k: read.append(str(self)) or was_text(self, *a, **k))
    plan.key("a")
    assert not [f for f in read if f.endswith(".py")]
    monkeypatch.undo()
    from tools import output_versions as V
    from tools.newworld import codekey
    code = V.table()["places-plan"]["code"]
    direct = codekey.imports_of(ast.parse((ROOT / "tools/places/stock/plan.py").read_text()), "tools.places.stock.plan", False)
    for m in {"tools.places.stock.plan"} | {m for m in direct if m.startswith("tools.places.stock.")}:
        f = m.replace(".", "/") + ".py"
        if (ROOT / f).exists():
            assert f in code, f"{f} runs in a place's plan: list it in places-plan's code (tools/output_versions.json)"
            assert V.unbumped([f], "changed what it makes"), f


def test_the_plan_reads_no_column_its_key_does_not_hold():
    class W:
        def rows(self, table, **where):
            return [NS(person_id="a.P1", item_id="x", count=1, worn=True, why="w")] if table == "person_item" else \
                [NS(id="a.P1", name="Asha", household_id=None, person_wealth_band_id="W2")] if table == "person" else []
    st = plan.Stock(plan.Declared(W()), "a")
    assert st.person_items["a.P1"][0].item_id == "x"
    with pytest.raises(LookupError, match="person_item.why"):
        st.person_items["a.P1"][0].why
    with pytest.raises(LookupError, match="person.name"):
        getattr(st.persons["a.P1"], "name", None)


def _people(nw, **change):
    (nw / "sources/people/a.json").write_text(json.dumps({"place_id": "a", "people": [{**PERSON, **change}]}, indent=1))
    return B.people_part(nw / "places/a")


def test_the_people_source_moves_the_plan_only_by_what_the_plan_takes(nw):
    k = B.people_part(nw / "places/a")
    note = [{"aspect": "backstory", "text": "She sells fine eels.", "cites": ["y"], "tier": "T"}]
    assert _people(nw, notes=note, personality={"x": 1}, status="alive", age_band_why="w") == k
    assert _people(nw, name="Oleen") != k
    assert _people(nw, race="DarkElfRace") != k
    assert _people(nw, role="guard") != k                                                       # voice and build
    assert _people(nw, notes=[dict(note[0], text="A timid seller of eels.")]) != k              # a voice it may be dealt


def test_the_faces_and_voices_come_from_the_people_part_alone():
    """The person rows cut to what identities.build_part names give the same looks and voices as the whole rows."""
    from tools.places import looks, voices
    rows = identities.person_source("helstrom")
    part = {p["id"]: p for p in json.loads(identities.build_part("helstrom"))}
    cut = [{k: v for k, v in r.items() if k in ("id", "race", "sex", "culture_id", "people", "look", "age_band", "household",
                                               "trade", "role", "wealth", "notes", "relations")} for r in rows]
    assert voices.deal("helstrom", cut) == voices.deal("helstrom", rows)
    cfg, parts = looks.load(), looks.load_parts()
    assert looks.place_looks(cfg, parts, cut) == looks.place_looks(cfg, parts, rows)
    assert all(part[r["id"]]["voices"] == voices.allowed(r) and part[r["id"]]["build"] == looks.build_bias(r) for r in rows)


def test_a_routes_reason_leaves_the_travel_part_and_its_fare_moves_it(nw):
    db = nw / "story/data/db"
    _write(db, "place", [{"id": "b", "name": "Bee"}])
    _write(db, "travel_stop", [{"place_id": "a", "travel_mode_id": "boat", "give_seq": 1, "why": "w"}])
    route = {"from_place_id": "a", "to_place_id": "b", "travel_mode_id": "boat", "distance_m": 5, "fare": 15, "why": "w"}
    _write(db, "travel_route", [route])
    k = B.travel_part("a")
    _write(db, "travel_route", [dict(route, why="reworded")])
    assert B.travel_part("a") == k
    _write(db, "travel_route", [dict(route, fare=16)])
    assert B.travel_part("a") != k


def test_a_save_kept_beside_the_rows_is_no_input_of_the_plan(nw):
    pdir = nw / "places/a"
    was = B.built_files(pdir)
    for f in ("agent-edits/agent-1.json", "runner.json", "outdoors/s.json", "talk-seen.jsonl"):
        (pdir / f).parent.mkdir(exist_ok=True)
        (pdir / f).write_text("{}")
    assert B.built_files(pdir) == was
    (pdir / "paths.jsonl").write_text("")
    assert B.built_files(pdir) != was


def test_what_only_the_checks_read_of_the_sources_runs_those_checks_alone(nw):
    pdir, db = nw / "places/a", nw / "story/data/db"
    was = B.checked_files(pdir)
    assert set(B.source_rows(pdir)) == {"@people-source", "@stock-source"} <= set(B.CHECK_READS)
    _write(db, "unique_item", [{"id": "u.b", "item_id": "z", "place_id": "b"}])
    assert B.checked_files(pdir) == was                                                         # another place's
    _write(db, "unique_item", [{"id": "u.a", "item_id": "z", "place_id": "a"}])
    now = B.checked_files(pdir)
    assert {f for f in now if now[f] != was.get(f)} == {"@stock-source"}


def test_a_plan_of_the_key_before_is_carried_only_by_proof(nw, monkeypatch):
    """A plan whose raw-byte key a commit's files give stands when its own rows are as they were there, whatever else
    moved in the shared files; with a row of its own changed since, it is stale."""
    repo = nw.parent
    code = repo / "tools/places/stock"
    code.mkdir(parents=True)
    for n in ("plan", "split", "records"):
        (code / f"{n}.py").write_text("x = 1\n")

    def git(*a):
        subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)

    def head():
        return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    git("init", "-q")
    git("add", ".")
    git("commit", "-qm", "one")
    monkeypatch.setattr(keycarry, "ROOT", repo)
    monkeypatch.setattr(B, "code_key", lambda: "places-plan-v9")
    monkeypatch.setattr(B, "travel_routes", lambda pid: {})
    pdir, shard = nw / "places/a", repo / "shard"
    shard.mkdir()
    old = keycarry.stock_key(head(), "a")
    raw = {"stock": old, "travel": keycarry.travel("a"),
           "people": hashlib.sha256((nw / "sources/people/a.json").read_bytes()).hexdigest()}
    held = B.place_key(pdir, "w", parts=raw)
    (shard / "keyparts.json").write_text(json.dumps({"stock": old, "code": "places-plan-v9", "world": "w"}))
    (code / "plan.py").write_text("x = 1   # a comment\n")
    _write(nw / "story/data/db", "unique_item", [{"id": "u.b", "item_id": "z", "place_id": "b"}])
    git("add", ".")
    git("commit", "-qm", "two")
    assert keycarry.stock_key(head(), "a") != old
    assert B.key_stands(held, pdir, "w", shard=shard) == B.place_key(pdir, "w")
    _write(nw / "story/data/db", "stock_loose", [{"place_id": "a", "id": "r1", "item_id": "own row moved"}])
    assert B.key_stands(held, pdir, "w", shard=shard) is None
