"""The runner check judges only the design's call and what it says follows (place-design, Who runs it)."""
import json

import pytest

from tools.newworld.build_db import place_influences
from tools.places import runner


def _w(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))


@pytest.fixture
def world(tmp_path):
    db, places, people, talk = (tmp_path / x for x in ("db", "places", "people", "talk"))
    _w(db / "place.jsonl", [{"id": "town", "name": "Reedtown", "place_kind_id": "town"}])
    _w(db / "place_influence.jsonl", [
        {"place_id": "town", "ord": 0, "faction": "The Reedtown elders", "role": "governs"},
        {"place_id": "town", "ord": 1, "faction": "The Xeech-Leel", "role": "state"}])
    _w(db / "place_note.jsonl", [{"place_id": "town", "aspect_id": "present", "text": "An envoy of the Xeech-Leel is missing."}])
    (places / "town" / "spaces" / "Hall").mkdir(parents=True)
    people.mkdir()
    (people / "town.json").write_text(json.dumps({"people": [
        {"id": "a", "name": "Aleel", "role": "resident", "factions": [{"faction": "The Xeech-Leel", "rank": 2}]},
        {"id": "g", "name": "Guard", "role": "guard"}]}))
    (talk / "town").mkdir(parents=True)
    (talk / "town" / "_guard.tsv").write_text("talk.work\tWe answer to the elders.\n")
    (talk / "town" / "a.tsv").write_text("talk.place\tThe Xeech-Leel sit far from here.\n")
    return dict(places=places, db=db, people_dir=people, talk=talk)


def _call(world, **kw):
    d = {"call": "several", "how_strongly": "light", "why": "the elders govern and the Xeech-Leel fly the banner", **kw}
    (world["places"] / "town" / "runner.json").write_text(json.dumps(d))


def test_no_call_is_a_fault(world):
    assert "not recorded" in runner.faults("town", **world)[0][0]


def test_nobody_with_nothing_shown_passes(world):
    _call(world, call="nobody", how_strongly="none", why="nobody runs this place; its people decide among themselves")
    assert runner.faults("town", **world)[0] == []


def test_each_show_is_checked(world):
    _call(world, shows=[{"way": "members", "faction": "The Xeech-Leel", "count": 1},
                        {"way": "guards", "faction": "The Reedtown elders"},
                        {"way": "talk", "faction": "The Xeech-Leel", "speakers": 1},
                        {"way": "hall", "faction": "The Xeech-Leel", "spaces": ["Hall"]},
                        {"way": "hooks", "faction": "The Xeech-Leel"},
                        {"way": "banner", "faction": "The Xeech-Leel"}])
    assert runner.faults("town", **world)[0] == []


def test_a_short_show_fails_and_says_where(world):
    _call(world, shows=[{"way": "members", "faction": "The Xeech-Leel", "count": 3},
                        {"way": "talk", "faction": "The Reedtown elders", "speakers": 1},
                        {"way": "hall", "faction": "The Xeech-Leel", "spaces": ["Cellar"]},
                        {"way": "members", "faction": "The Eelskins", "count": 1}])
    bad = " | ".join(runner.faults("town", **world)[0])
    assert "place-people" in bad and "talk-write" in bad and "Cellar" in bad and "place-research" in bad


def test_influences_are_validated():
    assert place_influences("p", {"influences": [{"faction": "none", "role": "governs", "what": "nobody",
                                                  "source": "lore"}]})[0]["faction"] == "none"
    with pytest.raises(ValueError):
        place_influences("p", {"influences": [{"faction": "none", "role": "state", "what": "x", "source": "y"}]})
    with pytest.raises(ValueError):
        place_influences("p", {"influences": [{"faction": "The Eelskins", "role": "hall", "what": "x", "source": "y"}]})


def test_state_entries_and_people(tmp_path):
    from tools.newworld.build_db import place_state
    from tools.places import state
    rows, people = place_state("town", {"the_state": {
        "xeech-leel": {"text": "None here, because the elders govern.", "source": "lore §1"},
        "toh-reel-ka": {"text": "A handler under a cover.", "source": "lore §2.5",
                        "people": [{"name": "Aleel", "job": "handler", "trade": "net-mender", "household": "h1"}]}}})
    db = tmp_path / "db"
    _w(db / "place.jsonl", [{"id": "town", "name": "Reedtown", "place_kind_id": "town"}])
    _w(db / "place_danger.jsonl", [{"place_id": "town", "disposition_id": "friendly"}])
    _w(db / "place_state.jsonl", rows)
    _w(db / "place_state_person.jsonl", people)
    pdir = tmp_path / "people"
    pdir.mkdir()
    (pdir / "town.json").write_text(json.dumps({"people": [
        {"name": "Aleel", "trade": "net-mender", "household": {"id": "h1"}}]}))
    assert state.faults("town", db=db, people_dir=pdir) == []
    (pdir / "town.json").write_text(json.dumps({"people": [{"name": "Aleel", "trade": "fisher"}]}))
    assert "trade" in state.faults("town", db=db, people_dir=pdir)[0]
    _w(db / "place_state.jsonl", rows[:1])
    assert any("no `the_state` entry for toh-reel-ka" in f for f in state.faults("town", db=db, people_dir=pdir))
    with pytest.raises(ValueError):
        place_state("town", {"the_state": {"the-legion": {"text": "x", "source": "y"}}})
