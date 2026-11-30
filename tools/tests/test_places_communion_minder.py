"""A Hist's communion goes to the minder magic.json names, by name, whatever their role (Helstrom's to Taleeka-Ma,
the spell-trader; Jal-Veesa's to Weeltul), on the places' real rows; the trade match only when the minder is not a
person of the place, said aloud."""
import json
from pathlib import Path

import pytest

from tools.places import identities
from tools.places.draft import people

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "newworld/story/data/db/place_give.jsonl"


def _real(place_id):
    folk = [json.loads(x) for x in (ROOT / f"newworld/places/{place_id}/people.jsonl").read_text().splitlines() if x.strip()]
    gives = [g for g in map(json.loads, DB.read_text().splitlines()) if g["place_id"] == place_id
             and g["give_kind_id"] == "communion"]
    for p in folk:          # as before any communion was given
        p["services"] = [s for s in p.get("services") or [] if s.get("kind") != "communion"]
    return folk, gives, identities.read(place_id)


@pytest.mark.parametrize("place_id,name", [("helstrom", "Taleeka-Ma"), ("jal-veesa", "Weeltul")])
def test_the_communion_goes_to_the_named_minder(place_id, name):
    folk, gives, who = _real(place_id)
    if not gives or not who:
        pytest.skip(f"{place_id} has no communion give or no people source")
    got = people.give_to_residents(folk, gives, who)
    p = next(p for p in folk if p["id"] in got and any(s.get("kind") == "communion" for s in p["services"]))
    assert (who.get(p["id"]) or {}).get("name", p.get("name")) == name


def test_a_communion_held_by_the_wrong_person_moves_to_the_named_minder():
    folk, gives, who = _real("helstrom")
    if not gives or not who:
        pytest.skip("helstrom has no communion give or no people source")
    wrong = next(p for p in folk if p.get("role") == "resident")
    wrong["services"].append({"seq": gives[0]["seq"], "kind": "communion", "detail": gives[0].get("detail")})
    people.give_to_residents(folk, gives, who)
    holders = [p for p in folk if any(s.get("kind") == "communion" for s in p["services"])]
    assert len(holders) == 1 and (who.get(holders[0]["id"]) or {}).get("name", holders[0].get("name")) == "Taleeka-Ma"


def test_a_minder_not_of_the_place_falls_back_to_the_trade_match(capsys, tmp_path):
    folk = [{"id": "x.p0", "role": "resident", "name": "Hatheel", "services": []}]
    gives = [{"place_id": "nowhere", "seq": 1, "give_kind_id": "communion", "detail": "the Hist's communion", "count": 1}]
    magic = tmp_path / "magic.json"
    magic.write_text(json.dumps({"communion": [{"place_id": "nowhere", "minder": "Nobody-Here"}]}))
    orig = people.MAGIC
    people.MAGIC = magic
    try:
        people.minder.__defaults__ = (magic,)
        assert people.give_to_residents(folk, gives, {}) == ["x.p0"]
    finally:
        people.minder.__defaults__ = (orig,)
        people.MAGIC = orig
    assert "Nobody-Here" in capsys.readouterr().out
