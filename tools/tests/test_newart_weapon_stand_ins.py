"""Every made signature weapon keeps a way back: its stand-in is a row of the item ladder, and the tribe's kit it serves
exists, so switching back is naming the stand-in again (newworld/sources/art/weapon-stand-ins.json)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_every_stand_in_is_on_the_ladder_and_its_kit_exists():
    s = json.loads((ROOT / "newworld/sources/art/weapon-stand-ins.json").read_text())
    items = {r["id"]: r for r in json.loads((ROOT / "newworld/sources/stock/items.json").read_text())["items"]}
    kits_raw = json.loads((ROOT / "newworld/sources/stock/kits.json").read_text())
    kits = json.dumps(kits_raw)
    for w in s["weapons"]:
        assert w["stand_in"] in items, f"{w['id']}: stand-in {w['stand_in']} is not a row of the item ladder"
        assert items[w["stand_in"]]["edid"] == w["stand_in_edid"], f"{w['id']}: the ladder names {items[w['stand_in']]['edid']}"
        assert f'"{w["kit"]}"' in kits, f"{w['id']}: no kit {w['kit']} in kits.json"
