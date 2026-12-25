"""tools/places/owners.py: a banner or sign hangs only on what its owner runs."""
import json
from pathlib import Path

from tools.places import owners

BANNER, INN, CLAW, ANY = "Own.esp:000001", "Own.esp:000002", "Own.esp:000003", "Own.esp:000004"


def _art(tmp: Path) -> Path:
    art = tmp / "art"
    art.mkdir()
    (art / "faction-banners.json").write_text(json.dumps({"pieces": [
        {"key": BANNER, "name": "the order's banner", "made_for": "The Order",
         "owner": {"faction": "Order", "words": ["the order"]}}]}))
    (art / "sign-palette.json").write_text(json.dumps({"pieces": [
        {"key": INN, "kind": "argonian-disc", "trade": "inn", "shows": "a lodge's mark", "made_for": "an inn",
         "owner": {"trade": "inn"}},
        {"key": CLAW, "kind": "argonian-hanging", "trade": "", "shows": "a claw", "made_for": "an elders' house",
         "owner": {"words": ["elders"]}},
        {"key": ANY, "kind": "argonian-hanging", "trade": "", "shows": "a chime", "made_for": "anyone"}]}))
    return art


def _place(tmp: Path, refs: list[dict], held_by: str = "the villagers", design: str = "", folk=()) -> tuple:
    pdir = tmp / "places" / "town"
    for sid, name in [("exterior", "Town"), ("Hall", "The Order's Hall"), ("Lodge", "The Lodge"),
                      ("Hut", "Ama's Hut"), ("Post", "The Guard Post")]:
        (pdir / "spaces" / sid).mkdir(parents=True)
        (pdir / "spaces" / sid / "space.json").write_text(json.dumps({"name": name}))
    doors = [{"id": f"town.D{s}", "base": "x", "kind": "door", "pos": p, "door": {"to_space": s}}
             for s, p in [("Hall", [0, 0, 0]), ("Lodge", [5000, 0, 0]), ("Hut", [10000, 0, 0]),
                          ("Post", [20000, 0, 0])]]
    ext = doors + [r for r in refs if r.get("space", "exterior") == "exterior"]
    (pdir / "spaces" / "exterior" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in ext))
    for r in refs:
        if r.get("space", "exterior") != "exterior":
            (pdir / "spaces" / r["space"] / "refs.jsonl").write_text(json.dumps(r) + "\n")
    (pdir / "design.md").write_text(design)
    (pdir / "people.jsonl").write_text("".join(json.dumps(p) + "\n" for p in folk))
    (pdir / "approaches.json").write_text(json.dumps({"ways": [
        {"id": "gate", "name": "the Gate", "threshold": [30000, 0], "route": [[40000, 0], [30000, 0]]}]}))
    db = tmp / "db"
    db.mkdir(exist_ok=True)
    (db / "place.jsonl").write_text(json.dumps({"id": "town", "held_by": held_by}) + "\n")
    return pdir, db


def _faults(tmp, refs, **kw):
    owners.pieces.cache_clear()
    art = _art(tmp)
    pdir, db = _place(tmp, refs, **kw)
    return owners.faults("town", pdir.parent, db=db, art=art, docs=tmp / "nodocs")


def _r(i, key, x, y=0.0, **kw):
    return {"id": f"town.{i}", "base": key, "kind": "clutter", "pos": [x, y, 0], **kw}


def test_faction_banner_on_its_own_hall_passes(tmp_path):
    design = "| The Order's Hall | the order's mother hall |\n"
    assert _faults(tmp_path, [_r("B1", BANNER, 300)], design=design) == []


def test_faction_banner_by_another_door_fails(tmp_path):
    bad = _faults(tmp_path, [_r("B1", BANNER, 10300)])
    assert len(bad) == 1 and "town.B1" in bad[0] and "made for The Order" in bad[0]


def test_a_line_saying_where_banners_hang_is_no_record_of_whose(tmp_path):
    design = "The order's banner hangs at Ama's Hut.\n"
    assert len(_faults(tmp_path, [_r("B1", BANNER, 10300)], design=design)) == 1


def test_ruling_faction_at_way_in_and_civic_post(tmp_path):
    refs = [_r("G1", BANNER, 30500), _r("W1", BANNER, 36000, 300), _r("P1", BANNER, 20300),
            _r("H1", BANNER, 10300)]
    bad = _faults(tmp_path, refs, held_by="The Order, from its hall here")
    assert [b.split()[1] for b in bad] == ["town.H1"]   # a home is no civic building


def test_ruling_faction_is_read_from_the_holder_only(tmp_path):
    assert len(_faults(tmp_path, [_r("G1", BANNER, 30500)], held_by="the villagers")) == 1


def test_trade_sign_needs_the_trade(tmp_path):
    folk = [{"name": "Keeper", "work": {"space": "Lodge"}, "services": [{"kind": "inn-room"}]},
            {"name": "Cook", "work": {"space": "Hut"}, "services": [{"kind": "trader-innkeeper"}]}]
    bad = _faults(tmp_path, [_r("L1", INN, 5300), _r("L2", INN, 10300)], folk=folk)
    assert len(bad) == 1 and "town.L2" in bad[0]        # selling food is no lodging


def test_a_sign_the_kit_left_a_place_for_reaches_across_its_court(tmp_path):
    folk = [{"name": "Keeper", "work": {"space": "Lodge"}, "services": [{"kind": "inn-room"}]}]
    refs = [_r("L1", INN, 6000), _r("L2", INN, 4000, kit={"id": "x", "sign": "d"}), _r("L3", INN, 6500, kit={"id": "y", "sign": "d"})]
    bad = _faults(tmp_path, refs, folk=folk)                          # the lodge's door is at 5000, 10 m is 700
    assert [b.split()[1] for b in bad] == ["town.L1", "town.L3"]


def test_house_kind_sign_and_unowned_pieces(tmp_path):
    design = "| Ama's Hut | where the elders meet |\n"
    refs = [_r("C1", CLAW, 10300), _r("C2", CLAW, 5300), _r("A1", ANY, 99999)]
    bad = _faults(tmp_path, refs, design=design)
    assert len(bad) == 1 and "town.C2" in bad[0]


def test_inside_a_room_reads_that_room(tmp_path):
    design = "| The Order's Hall | the order's mother hall |\n"
    refs = [_r("I1", BANNER, 0, space="Hall"), _r("I2", BANNER, 0, space="Hut")]
    bad = _faults(tmp_path, refs, design=design)
    assert len(bad) == 1 and "town.I2" in bad[0]


def test_every_owner_piece_says_what_it_was_made_for():
    owners.pieces.cache_clear()
    rows = owners.pieces()
    assert rows and all(v.get("made_for") for v in rows.values())
    assert all((o.get("trade") and owners.trade_of(o["trade"]) in owners.TRADES) or o.get("words")
               for o in (v.get("owner") for v in rows.values()) if o)


def test_state_and_hall_influences(tmp_path):
    owners.pieces.cache_clear()
    art = _art(tmp_path)
    pdir, db = _place(tmp_path, [_r("G1", BANNER, 30500), _r("H1", BANNER, 10300)])
    (db / "place_influence.jsonl").write_text(
        json.dumps({"place_id": "town", "faction": "The Order", "role": "state"}) + "\n"
        + json.dumps({"place_id": "town", "faction": "The Order", "role": "hall", "spaces": "Post Hut"}) + "\n")
    assert owners.faults("town", pdir.parent, db=db, art=art, docs=tmp_path / "nodocs") == []


def test_a_camp_is_wholly_its_holders(tmp_path):
    owners.pieces.cache_clear()
    art = _art(tmp_path)
    pdir, db = _place(tmp_path, [_r("B1", BANNER, 10300)], held_by="The Order's wardens")
    (db / "place.jsonl").write_text(json.dumps({"id": "town", "held_by": "The Order's wardens", "place_kind_id": "outpost"}) + "\n")
    assert owners.faults("town", pdir.parent, db=db, art=art, docs=tmp_path / "nodocs") == []


def test_owed_rows_hold_their_findings_and_stale_rows_fail():
    found = ["owners: town.B1 (k, made for X) hangs where ...", "owners: town.B2 (k) has no shown name ..."]
    fails, owed = owners.apply_owed(found, [{"id": "town.B1"}, {"id": "town.B9"}])
    assert owed == found[:1]
    assert found[1] in fails and any("town.B9" in f and "no longer fails" in f for f in fails)


def test_the_lanes_draft_check_runs_the_owners_check_with_its_owed_list(monkeypatch, tmp_path):
    """A cure that makes an owed row stale fails in the lane's own draft check (make land), not only in the built
    check after the change reaches main."""
    from types import SimpleNamespace
    from tools.places import owners
    from tools.places.draft import check, io
    asked = []
    monkeypatch.setattr(owners, "faults", lambda pid, places: ["a sign of nobody's"])
    monkeypatch.setattr(owners, "owed_rows", lambda pdir: ["a row a cure made stale"])
    monkeypatch.setattr(owners, "apply_owed", lambda bad, owed: asked.append((bad, owed)) or (["stale"], []))
    assert check._owners(SimpleNamespace(place_id="p", places=io.PLACES, pdir=tmp_path)) == ["stale"]
    assert asked == [(["a sign of nobody's"], ["a row a cure made stale"])]


def test_a_work_hour_of_the_day_ties_the_trade(tmp_path):
    """Helstrom's Offering House sign (2026-12-12): its trader's post is elsewhere, her afternoon's work hours there."""
    folk = [{"name": "Guide", "work": {"space": "Hall"}, "services": [{"kind": "inn-room"}],
             "routine": [{"start": 14, "hours": 5, "kind": "work", "at": {"space": "Hut"}}]}]
    assert _faults(tmp_path, [_r("H1", INN, 10300)], folk=folk) == []
    folk[0]["routine"][0]["kind"] = "wander"
    (tmp_path / "b").mkdir()
    assert len(_faults(tmp_path / "b", [_r("H1", INN, 10300)], folk=folk)) == 1
