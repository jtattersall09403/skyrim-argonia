"""A place's standing rulings: the rows, the machine rule by material, the look verbs' lines, the coverage audit."""
import json
from pathlib import Path

from tools.places import rulings

ARCH = {"id": "helstrom.SOUTHGATEARCH", "base": "HTBM:3CFF71", "kind": "rock", "space": "exterior",
        "model": "here there be monsters - curse of cipactli/architecture/villages/argonian/stonewallarch01.nif",
        "edid": "CIPHTBMVillageStoneArch"}
TEX = {ARCH["model"]: ["textures/architecture/farmhouse/stonewall01.dds", "textures/architecture/farmhouse/stonewall01_n.dds"],
       "argonia/xanmeer/exterior/wallpillar01.nif": ["textures/argonia/xanmeer/stoneblock01.dds"],
       "rocks/boulder.nif": ["textures/landscape/rocks01.dds"],
       "mud/hut.nif": ["textures/landscape/plants/sheomud01.dds"]}


def tex(model, key=None):
    return [t for t in TEX.get(model, []) if not rulings.MAPS.search(t)] if model in TEX else None


STONE = {"id": "no-stone", "words": "No stone but the Xanmeer.", "source": "#118 item 41", "touches": ["arch"],
         "rule": {"ban": {"material": "built-stone", "kinds": ["building", "static", "rock"]}, "except": ["xanmeer"],
                  "space": "exterior"}}


def piece(model, kind="building", pid="p", space="exterior"):
    return {"id": pid, "base": pid, "model": model, "edid": "", "kind": kind, "space": space}


def test_the_arch_breaks_the_stone_rule_by_its_textures():
    bad = rulings.faults([STONE], [ARCH], tex)
    assert len(bad) == 1 and "SOUTHGATEARCH" in bad[0] and "no-stone" in bad[0]


def test_xanmeer_natural_rock_mud_and_interiors_pass():
    pieces = [piece("argonia/xanmeer/exterior/wallpillar01.nif", pid="x"), piece("rocks/boulder.nif", "rock", "r"),
              piece("mud/hut.nif", pid="m"), dict(ARCH, space="hall")]
    assert rulings.faults([STONE], pieces, tex) == []


def test_name_decides_only_without_textures():
    assert rulings.materials("x/stonewall02.nif", tex=lambda m, k: None) == {"built-stone"}
    assert rulings.materials("x/stonewall02.nif", tex=lambda m, k: ["textures/wood/plank.dds"]) == set()


def test_require_finds_a_missing_thing():
    req = {"id": "xan", "words": "", "source": "#80", "rule": {"require": {"words": ["xanmeer"]}, "space": "exterior"}}
    assert rulings.faults([req], [piece("mud/hut.nif")], tex)
    assert not rulings.faults([req], [piece("argonia/xanmeer/exterior/wallpillar01.nif")], tex)


def test_touching_puts_a_broken_rule_first():
    gate = {"id": "gate", "words": "gates in walls", "source": "x", "touches": ["arch"]}
    got = rulings.touching([gate, STONE], ARCH, tex)
    assert [r["id"] for r in got] == ["no-stone", "gate"] and got[0]["breaks"]


def write(p: Path, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_check_place_reads_the_place_files(tmp_path):
    write(tmp_path / "helstrom" / "rulings.jsonl", [STONE])
    write(tmp_path / "rulings.jsonl", [{"id": "s", "words": "w", "source": "x"}])
    rows = rulings.load("helstrom", tmp_path)
    assert [r["place"] for r in rows] == ["helstrom", "*"]
    assert rulings.check_place("helstrom", tmp_path, [ARCH], tex)


def test_audit_flags_an_uncited_item_and_section(tmp_path, monkeypatch):
    monkeypatch.setattr(rulings, "place_names", lambda places: {"helstrom": ["helstrom", "Helstrom"]})
    write(tmp_path / "helstrom" / "rulings.jsonl", [dict(STONE, source="#118 item 41")])
    items = tmp_path / "items.jsonl"
    write(items, [{"kind": "item", "issue": 118, "k": 41, "date": "2026-12-03", "state": "done", "item": "Helstrom: no stone"},
                  {"kind": "item", "issue": 118, "k": 42, "date": "2026-12-03", "state": "done", "item": "Helstrom: the dock"},
                  {"kind": "item", "issue": 118, "k": 44, "date": "2026-12-03", "state": "done", "one_off": True,
                   "item": "Helstrom: a boat clips another"},
                  {"kind": "item", "issue": 118, "k": 43, "date": "2026-12-03", "state": "doing", "item": "Helstrom: signs"}])
    md = tmp_path / "r.md"
    md.write_text("## 2026-12-03: gates\n\nOn Helstrom's gate.\n\n## 2026-12-04: other\n\nnothing of a place\n")
    bad = rulings.audit(tmp_path, items, md, since="2026-12-03")
    assert len(bad) == 2 and any("item 42" in b for b in bad) and any("2026-12-03" in b for b in bad)


def test_the_built_check_fails_the_arch():
    from tools.places import check
    ctx = {"place_dir": "/nowhere/helstrom", "rulings": [STONE], "textures": tex,
           "plan": {"refs": [{"fk": 1, "id": ARCH["id"], "base": ARCH["base"], "kind": "building", "space": "exterior"}]},
           "dump": {"refs": [{"fk": 1, "model": ARCH["model"], "base_edid": ARCH["edid"]}], "actors": [], "npcs": []}}
    got = check.CHECKS["rulings"](ctx)
    assert len(got) == 1 and "SOUTHGATEARCH" in got[0]


def test_the_seeded_files_parse_and_the_audit_passes():
    for p in [rulings.SHARED, *rulings.PLACES.glob("*/rulings.jsonl")]:
        for r in rulings.read(p):
            assert r["id"] and r["words"] and r["source"]
    assert rulings.audit() == []


def test_a_built_copy_of_ours_is_judged_by_our_key_and_its_swaps():
    from tools.places import own_bases
    k = own_bases.key_of_copy("ArgoniaMudDwelling_Helstrom")
    assert k == own_bases.MUD_DWELLING
    assert own_bases.key_of_copy("01arghousebig") is None


def _glaze_place(tmp_path, owed=None):
    (tmp_path / "p" / "spaces" / "Hall").mkdir(parents=True)
    (tmp_path / "p" / "spaces" / "Hall" / "refs.jsonl").write_text("")
    (tmp_path / "p" / "spaces" / "exterior").mkdir()
    rule = {"id": "no-plain", "words": "w", "source": "s", "touches": [], "rule": {"open_glaze": {"max_patch_m2": 1.5}}}
    (tmp_path / "rulings.jsonl").write_text(json.dumps(rule) + "\n")
    if owed is not None:
        (tmp_path / "p" / rulings.GLAZE_OWED).write_text(json.dumps({"space": "Hall", "open_m2": owed}) + "\n")
    return tmp_path


def test_a_room_with_an_unfaced_glazed_wall_fails_and_a_faced_one_passes(tmp_path):
    places = _glaze_place(tmp_path)
    wall = [{"faces": "-y", "at": 0, "x": [0, 500], "z": [0, 300], "m2": 15.0}]
    edges = [{"faces": "-y", "at": 0, "x": [0, 50], "z": [0, 30], "m2": 1.1}] * 5
    bad = rulings.check_place("p", places, pieces=[], open_of=lambda p, s: wall)
    assert len(bad) == 1 and "room Hall" in bad[0] and "15.0 m2" in bad[0]
    assert rulings.check_place("p", places, pieces=[], open_of=lambda p, s: edges) == []


def test_an_owed_room_passes_however_much_glaze_it_shows(tmp_path):
    places = _glaze_place(tmp_path, owed=15.0)
    wall = [{"faces": "-y", "at": 0, "x": [0, 500], "z": [0, 300], "m2": 15.0}]
    worse = wall + [{"faces": "+x", "at": 0, "y": [0, 500], "z": [0, 300], "m2": 9.0}]
    assert rulings.check_place("p", places, pieces=[], open_of=lambda p, s: wall) == []
    assert rulings.check_place("p", places, pieces=[], open_of=lambda p, s: worse) == []
    assert rulings.check_place("p", places, pieces=[], open_of=lambda p, s: []) == []


def test_open_glaze_round_a_door_fails_however_small_unless_owed(tmp_path):
    places = _glaze_place(tmp_path)
    surround = [{"faces": "-y", "at": 0, "x": [60, 100], "z": [0, 180], "m2": 0.7, "door": "d1"}]
    bad = rulings.check_place("p", places, pieces=[], open_of=lambda p, s: surround)
    assert len(bad) == 1 and "round door d1" in bad[0]
    owed = _glaze_place(tmp_path / "o", owed=0.7)
    assert rulings.check_place("p", owed, pieces=[], open_of=lambda p, s: surround) == []


def test_audit_refuses_a_rule_that_is_no_object(tmp_path):
    """A row's `rule` as words broke every place's draft check (rule.get on a str) while the audit passed."""
    import json

    from tools.places import rulings
    (tmp_path / "rulings.jsonl").write_text(json.dumps({"id": "x", "words": "w", "source": "owner", "rule": "a check"}) + "\n")
    got = rulings.audit(tmp_path, tmp_path / "none.jsonl", tmp_path / "none.md")
    assert any("x: its rule is str" in g for g in got)


def test_the_places_a_quest_sends_the_player_to_keep_their_names():
    """The owner, 2026-12-24: main quest destinations and the factions' chief places are not reauthored or renamed."""
    root = Path(__file__).resolve().parents[2]
    kept = {i: n for r in rulings.read(root / "newworld/places/rulings.jsonl") if (r.get("rule") or {}).get("reauthor") == "no"
            for i, n in r["rule"]["kept"].items()}
    names = {r["id"]: r["name"] for f in (root / "newworld/sources/research/places").glob("*.json")
             for r in json.loads(f.read_text())["records"]}
    assert len(kept) > 40
    assert {i: names.get(i) for i in kept} == kept
