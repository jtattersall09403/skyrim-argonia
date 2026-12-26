"""Where a proving-ground station's spots come from: posts.json's named entries, and the check of the rows the place
holds against posts.json as it now stands (tools/questform/provingground/stations.py). No world load."""
import json
from pathlib import Path

import pytest

from tools.questform.provingground import stations as S
from tools.questform.provingground import tally as tl

REPO = Path(__file__).resolve().parents[2]
ZONE = "quest.pg.pg20/zone.pg20.post24"
SALT = "quest.pg.pg22/thing.pg22.salt"              # 200 west of post 25's things: its own ground's height
KEEPER = "quest.pg.pg22/person.pg22.keeper"         # at post 25's own `at`


@pytest.fixture
def place(tmp_path, monkeypatch):
    d = tmp_path / "newworld/places" / S.PLACE
    d.mkdir(parents=True)
    src = REPO / "newworld/places" / S.PLACE
    for name in ("quests.jsonl", "posts.json", "formids.json"):
        (d / name).write_bytes((src / name).read_bytes())
    monkeypatch.setattr(tl, "REPO", tmp_path)
    from tools.questform import compile as qc
    monkeypatch.setattr(S, "_spot_of", lambda q, r: qc.spot_at(q, r, S.PLACE, tmp_path / "newworld/places"))
    S.NEEDS.clear()
    return d


def rows(d):
    return [json.loads(ln) for ln in (d / "quests.jsonl").read_text().splitlines() if ln.strip()]


def save(d, rs):
    (d / "quests.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rs))


def posts_of(d):
    return json.loads((d / "posts.json").read_text())


def zone_at():
    st = next(s for s in S.STATIONS if s["id"] == "pg20")
    f = S.build(st)[0]
    return next(r for r in f.form["refs"] if r["id"] == "zone.pg20.post24").get("at")


def test_a_trigger_box_takes_the_named_ground_not_arithmetic_on_a_post(place):
    save(place, [r for r in rows(place) if r["id"] != ZONE])
    posts = posts_of(place)
    at = zone_at()
    assert (at["x"], at["y"], at["z"]) == tuple(posts["trigger_ground"]["at"][k] for k in "xyz")
    assert at["x"] != posts["posts"]["23"]["things"]["x"] + 400
    posts["trigger_ground"]["at"]["x"] += 50           # the box follows posts.json
    (place / "posts.json").write_text(json.dumps(posts))
    assert zone_at()["x"] == posts["trigger_ground"]["at"]["x"]   # posts.json's own number, whatever the origin


def test_a_ground_posts_json_lacks_is_a_need_naming_it(place):
    save(place, [r for r in rows(place) if r["id"] != ZONE])
    posts = posts_of(place)
    del posts["trigger_ground"]
    (place / "posts.json").write_text(json.dumps(posts))
    assert zone_at() is None
    assert "posts.json has no `trigger_ground` ground" in S.NEEDS


def test_two_rows_with_one_id_fail_the_check(place):
    rs = rows(place)
    save(place, rs + [next(r for r in rs if r["id"] == ZONE)])
    assert any(f"two rows have the id {ZONE}" in b for b in S.spot_faults())


def test_a_drafted_row_with_a_stale_height_fails_and_a_hand_moved_one_does_not(place):
    rs = rows(place)
    keeper = next(r for r in rs if r["id"] == KEEPER)
    posts = posts_of(place)
    keeper["pos"] = [keeper["pos"][0], keeper["pos"][1], posts["posts"]["25"]["at"]["z"]]   # level with posts.json
    save(place, rs)
    assert not [b for b in S.spot_faults() if "pg22.keeper" in b]
    keeper["pos"][2] = 0                                # written from an older posts.json
    save(place, rs)
    bad = [b for b in S.spot_faults() if "pg22.keeper" in b]
    assert bad and "hand-owned" in bad[0] and "re-seats" in bad[0]
    keeper["pos"][0] += 300                             # moved by hand in x, y: the place agent's own, left alone
    save(place, rs)
    assert not [b for b in S.spot_faults() if "pg22.keeper" in b]


def test_a_spot_off_its_posts_entry_keeps_its_own_grounds_height(place):
    """The salt stands 200 west of post 25's things, on ground 7.5 units higher: the entry's height is not its."""
    rs = rows(place)
    salt = next(r for r in rs if r["id"] == SALT)
    assert abs(salt["pos"][2] - posts_of(place)["posts"]["25"]["things"]["z"]) > 2
    assert not [b for b in S.spot_faults() if "pg22.salt" in b]


def test_a_hall_spot_is_posts_jsons_every_time(place):
    posts = posts_of(place)
    posts["posts"]["18"] = {"at": {"cell": "00000A:ArgoniaNWPlaces.esp", "interior": True, "x": 1.0, "y": 2.0,
                                   "z": 3.0, "rz": 0.0}}
    (place / "posts.json").write_text(json.dumps(posts))
    assert not [b for b in S.spot_faults() if "hall spot" in b]     # no row: the form takes posts.json's spot
    save(place, rows(place) + [{"id": "quest.pg.pg20/person.pg20.hall", "quest": "quest.pg.pg20",
                                "ref": "person.pg20.hall", "space": "hall", "pos": [9.0, 9.0, 9.0], "rot": [0, 0, 0]}])
    bad = S.spot_faults()
    assert any("hall spot person.pg20.hall is not posts.json's" in b for b in bad)


def _arrival_form(zone_x):
    f = {"refs": [{"id": "person.k", "at": {"x": 0.0, "y": 0.0, "interior": False}},
                  {"id": "zone.z", "at": {"x": zone_x, "y": 0.0, "interior": False}}],
         "triggers": [{"kind": "arrive", "ref": "zone.z", "prerequisite": 10, "sets": 20}],
         "lines": [{"speaker": "person.k", "results": [{"do": "set_stage", "stage": 10}]}]}
    return type("F", (), {"sid": "pgx", "form": f})()


def test_an_arrival_box_holding_the_speaker_who_opens_it_is_a_fault():
    # 400 east of the speaker: the 1,200-unit box holds him and the player talking to him, who then never enters it
    assert S.arrival_faults([_arrival_form(400.0)])
    assert not S.arrival_faults([_arrival_form(900.0)])
    assert not S.arrival_faults()    # every station as built


def test_a_shape_no_station_holds_is_said_and_never_a_fault(monkeypatch):
    # 2026-12-26: 65 such lines turned the deploy check red, when the quest walk is the proof of a shape
    from tools.questform.provingground import stations as S
    monkeypatch.setattr(S.tl, "tally", lambda: {"shapes": {"result.x:thing@inside": 1}, "adjacencies": {}})
    monkeypatch.setattr(S, "coverage", lambda: {"trigger.y": ["pg01"]})
    for f in ("site_faults", "base_faults", "id_faults", "existing_faults", "spot_faults", "arrival_faults"):
        monkeypatch.setattr(S, f, lambda: [])
    monkeypatch.setattr(S, "STATIONS", [])
    for seeding in ("", "1"):
        monkeypatch.setenv("PG_SEEDING", seeding)
        assert S.faults() == []
    assert S.gaps() == ["no station covers result.x:thing@inside", "pg01 covers trigger.y, which no quest uses or plans"]
