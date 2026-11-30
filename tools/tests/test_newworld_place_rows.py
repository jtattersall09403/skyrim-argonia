"""A place moved off its map mark by its research record's `at` keeps the mark's id and stands at its `at` alone."""
import json
from pathlib import Path

from tools.newworld import build_db, frame as f

KEY = json.loads((Path(__file__).resolve().parents[2] / "newworld/sources/key.json").read_text())


def _wreck(cx, cy):
    l, t, _, _ = f.cell_px_box(cx, cy)
    return {"glyph": "icon", "icon": "Shipwreck", "label": None, "px": l + 20, "py": t + 20, "cell": [cx, cy]}


def test_a_moved_mark_keeps_its_id_and_stands_at_its_at():
    syms = [_wreck(-30, -91), _wreck(10, -100)]
    pid = "shipwreck-{}-{}".format(*f.source_map_cell(*f.px_to_cell(syms[0]["px"], syms[0]["py"]))).replace("--", "-m")
    at = {"px": 592.0, "py": 1610.0, "cell_x": -27, "cell_y": -89, "world_x": -214630.4, "world_y": -722944.0,
          "symbol_id": "icon.shipwreck", "place_kind_id": "shipwreck"}
    rows = build_db.place_rows(syms, {pid: {"id": pid, "at": at}}, KEY)
    mine = [r for r in rows if r["id"] == pid]
    assert len(mine) == 1
    assert mine[0]["world"] == (-214630.4, -722944.0) and mine[0]["cell"] == (-27, -89)
    assert len(rows) == 2


def test_a_mark_with_no_at_stands_on_the_map():
    syms = [_wreck(-30, -91)]
    rows = build_db.place_rows(syms, {}, KEY)
    assert len(rows) == 1 and rows[0]["world"] == f.px_to_world(syms[0]["px"], syms[0]["py"])
