"""The travel network's routes at each end, derived from the place records and the drafted people (owner, 2026-12-11:
a backlog of one-ended routes kept so the travel service is added while building the second end)."""
import json
from pathlib import Path

from tools.places import routes as R


def _w(p: Path, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))


def _world(tmp_path, b_serves: bool):
    db, places = tmp_path / "db", tmp_path / "places"
    _w(db / "place.jsonl", [{"id": "a", "name": "Ahi"}, {"id": "b", "name": "Bel"}])
    _w(db / "travel_route.jsonl", [{"from_place_id": "a", "to_place_id": "b", "travel_mode_id": "boat"},
                                   {"from_place_id": "b", "to_place_id": "a", "travel_mode_id": "boat"}])
    _w(places / "a" / "people.jsonl", [{"id": "a.p1", "services": [{"kind": "boat-stop", "destinations": ["b"]}]}])
    if b_serves:
        _w(places / "b" / "people.jsonl", [{"id": "b.p1", "services": [{"kind": "boat-stop", "destinations": ["a"]}]}])
    return db, places


def test_the_second_end_owes_the_route_and_the_first_waits_on_it(tmp_path):
    db, places = _world(tmp_path, b_serves=False)
    b = R.place_routes("b", db, places)
    assert [x["other"] for x in b["owed"]] == ["a"] and "pointing back" in b["owed"][0]["why"]
    a = R.place_routes("a", db, places)
    assert a["owed"] == [] and "waits on Bel" in a["waiting"][0]["why"]
    assert [(r["from"], r["to"]) for r in R.one_ended(db, places)] == [("a", "b")]


def test_drafting_the_far_operator_pays_the_route_at_both_ends(tmp_path):
    db, places = _world(tmp_path, b_serves=True)
    assert R.place_routes("b", db, places)["owed"] == [] and R.place_routes("a", db, places)["waiting"] == []
    assert R.one_ended(db, places) == []


def test_the_first_ends_build_key_reads_the_far_operator():
    """The first end goes stale when the second end's operator is drafted: its build key holds travel_part, which reads
    return_operator at each route's far end."""
    src = (Path(__file__).resolve().parents[2] / "tools/places/build.py").read_text()
    i = src.index("def travel_part(")
    assert "return_operator(" in src[i:i + 600] and "h.update(travel_part(pdir.name)" in src


def test_a_travels_tie_and_an_operators_stop_that_disagree_are_listed(tmp_path):
    db, places = _world(tmp_path, b_serves=True)
    ties = tmp_path / "ties.jsonl"
    _w(ties, [{"id": "a.pilot.c", "kind": "travels", "home": "a", "other": "c", "who": "a pilot", "people": ["a.p1"],
               "tie": "She poles a raft to C. The travel table has no boat route to C."}])
    got = R.disagreements(db, places, ties)
    assert any("a.pilot.c" in d and "lists b" in d for d in got)
