"""What a furnishing run lays down and is worth taking has its stock row, or the build takes it out of the game."""
import json
import re
from pathlib import Path

import pytest

from tools.places.placing import loose

PLACING = Path(loose.__file__).parent


def test_each_thing_worth_taking_has_a_row_owned_by_who_keeps_the_room(tmp_path):
    base = tmp_path / "places/p"
    ref = dict(kind="static", pos=[0, 0, 0], layout="Shop", why="on show")
    rows = {"Shop": [dict(ref, id="p.LAY1PLACE", base="A.esp:000001"), dict(ref, id="p.LAY2PLACE", base="A.esp:000002"), dict(ref, id="p.LAY3PLACE", base="A.esp:000001", kind="container")],
            "exterior": [dict(ref, id="p.LAY4PLACE", base="A.esp:000001", pos=[100, 0, 0]), dict(ref, id="p.LAY5PLACE", base="A.esp:000001", pos=[9000, 0, 0]),
                         dict(ref, id="p.KIT1", base="A.esp:000001")]}
    for s, q in rows.items():
        (base / "spaces" / s).mkdir(parents=True)
        (base / "spaces" / s / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in q))
    folk = [dict(id="smith", name="S", home="Home", household=dict(id="p.household.Home"), work=dict(space="Shop"), services=[dict(kind="trader-blacksmith")]),
            dict(id="fish", name="F", work=dict(space="exterior", pos=[0, 0, 0]), services=[dict(kind="trader-innkeeper")])]
    (base / "people.jsonl").write_text("".join(json.dumps(r) + "\n" for r in folk))
    stock = tmp_path / "stock"
    stock.mkdir()
    (stock / "p.json").write_text(json.dumps(dict(loose=[dict(id="hand", why="his own"), dict(id="LAY9PLACE", why=loose.WHY + "gone")])))
    dear = dict(places=tmp_path / "places", significant=lambda b: b == "A.esp:000001")
    assert loose.level("p", stock=stock, **dear) == (3, 1)
    got = {r["id"]: r for r in json.loads((stock / "p.json").read_text())["loose"]}
    assert set(got) == {"hand", "p.LAY1PLACE", "p.LAY4PLACE", "p.LAY5PLACE"}
    assert got["p.LAY1PLACE"]["owner_person"] == "smith" and got["p.LAY4PLACE"]["owner_person"] == "fish" and got["p.LAY5PLACE"]["owner_faction"] == "p.town"
    assert loose.level("p", stock=stock, **dear) == (0, 0)
    f = base / "spaces/Shop/refs.jsonl"          # what a hand laid is a row too, by `every`; a carried place's own piece is not
    f.write_text(f.read_text() + "".join(json.dumps(dict(ref, layout=None, layer="place", base="A.esp:000001", **k)) + "\n" for k in (dict(id="p.LOOK1"), dict(id="p.X", src="A.esp:9"))))
    assert loose.level("p", stock=stock, every=True, **dear) == (1, 0)
    assert loose.level("p", stock=stock, **dear) == (0, 0)


def test_no_list_lays_an_enchanted_thing_a_skill_book_or_one_worth_more_than_a_counter_shows():
    from tools.places.placing.gives import DEAR
    from tools.places.stock.records import Records
    bases = {b for f in ("goods.json", "palettes.json", "trades.json", "story.json") for b in re.findall(r'"([^":]+\.es[pml]:[0-9A-Fa-f]{6})"', (PLACING / f).read_text())}
    first = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"]
    try:
        rec = Records.load(first + sorted({b.rsplit(":", 1)[0] for b in bases} - {*first, "ArgoniaOwn.esp"}))
    except (OSError, SystemExit):
        pytest.skip("no plugins here")
    items = {b: it for b in bases if (it := rec.item(b))}
    if not items:
        pytest.skip("no plugins here")
    bad = {(it["edid"], it["value"]) for it in items.values() if it.get("ench") or (it.get("value") or 0) > DEAR or (it.get("teaches") or {}).get("skill", -1) not in (None, -1)}
    assert not bad
