"""The world database's record of the terrain build and its water bodies (the db-water stage): its two tables written
alone over the database as the db stage left it, from tools/newworld/terrain.py's and water_kinds.py's outputs. It
loads nothing of build_db's sources (stock, people, research), so none of them makes the stage stale; build_db
calls the same terrain_and_water for a whole build."""
from __future__ import annotations

import json

from tools.argonia_world import db
from tools.newworld import frame as f
from tools.newworld.made import made


def terrain_and_water(w: db.World) -> None:
    """The terrain build's record and the water bodies (tools/newworld/terrain.py's outputs), with the owner's
    overrides of a body's kind, name and flow (newworld/sources/water_overrides.json) on top."""
    b = json.loads(made("terrain/build.json").read_text())
    w.insert("terrain_build", **{k: b[k] for k in ("id", "water_level_units", "sample_units", "width", "height",
                                                  "origin_world_x", "origin_world_y", "files", "sha256", "about")})
    # this machine's own water, classified (tools/newworld/water_kinds.py: kinds, flow, owner edits applied) or, before
    # that step has run, the terrain build's bodies; the small copy only where it has neither
    wb = f.OUT / "water_bodies.json"
    if (f.OUT / "water_classified.json").exists() or not wb.exists():
        for r in json.loads(made("water_classified.json").read_text()):
            w.insert("water_body", id=r["id"], water_kind_id=r["water_kind_id"], name=r.get("name"),
                     area_m2=r["area_m2"], label_px=r["label_px"], label_py=r["label_py"], flows=bool(r["flows"]),
                     flow_toward_deg=r.get("flow_deg"), speed=r.get("speed"), downstream_id=r.get("downstream_id"),
                     width_m=r.get("width_m"), region_id=r.get("region_id"), flow_note=r.get("flow_note"),
                     set_by=r["set_by"], why=r["why"])
        return
    ov_path = f.ROOT / "sources" / "water_overrides.json"
    ov = json.loads(ov_path.read_text()) if ov_path.exists() else {}
    for r in json.loads(wb.read_text()):
        o = ov.get(r["id"], {})
        w.insert("water_body", id=r["id"], water_kind_id=o.get("water_kind_id", r["water_kind_id"]),
                 name=o.get("name"), area_m2=r["area_m2"], label_px=r["label_px"], label_py=r["label_py"],
                 flows=bool(o.get("flows", r["flows"])), flow_toward_deg=o.get("flow_toward_deg", r.get("flow_deg")),
                 flow_note=r.get("flow_note"), set_by="owner" if o else "derived", why=r["why"])


WATER_TABLES = ("terrain_build", "water_body")


def water_only() -> list[str]:
    """The terrain build's record and the water bodies alone, over the database as it stands (the db-water stage):
    every other table is left as the db stage wrote it, so nothing but the terrain's and water's outputs feeds it."""
    w = db.open(f.ROOT, cache=False)
    for t in WATER_TABLES:
        w._begin()
        w.con.execute(f'DELETE FROM "{t}"')
        w.dirty.add(t)
    terrain_and_water(w)
    return w.save(WATER_TABLES)


if __name__ == "__main__":
    from tools.places.heavy_lock import heavy_lock
    with heavy_lock("water_db"):
        print("water tables written:", water_only())
