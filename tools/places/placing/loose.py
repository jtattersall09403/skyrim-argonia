"""The stock rows of what a run laid down that is worth taking: a blade on a smith's bench, a bottle on a shelf.

The build takes every significant loose thing out of a place unless its stock source has a row for it (tools/places/stock/
split.py), so a counter would stand full in the studio and bare in the game. A run gives each one it laid its row, owned by
who keeps the room or the stall, and drops the row of each it took up.

    python -m tools.places.placing loose <place> [--write]            what a run laid
    python -m tools.places.placing loose <place> --every [--write]    and every other thing of ours, a hand's among them
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from tools.places.stock import owners

ROOT = Path(__file__).resolve().parents[3]
AT_STALL = 8 / 0.01428      # a thing this near a seller's own spot is his
WHY = "laid out by the furnishing run: "


def owner(place: str, space: str, pos: list, folk: list, homes: dict) -> dict:
    """Who a thing in this room, or by this stall, belongs to."""
    sellers = [p for p in folk if any(s["kind"].startswith("trader-") for s in p.get("services") or [])]
    if space == "exterior":
        near = [(float(np.hypot(w["pos"][0] - pos[0], w["pos"][1] - pos[1])), p["id"]) for p in sellers if (w := p.get("work") or {}).get("pos")]
        d, who = min(near, default=(1e9, None))
        return dict(owner_person=who) if d < AT_STALL else dict(owner_faction=f"{place}.town")
    here = [p for p in sellers if (p.get("work") or {}).get("space") == space] or [p for p in folk if (p.get("work") or {}).get("space") == space]
    if len(here) == 1:
        return dict(owner_person=here[0]["id"])
    return dict(owner_faction=homes.get(space) or f"{place}.town")


def rows(place: str, places: Path = ROOT / "newworld/places", significant=None, every: bool = False) -> list:
    """A row for each significant item standing in the place by a layout of ours; `every`: and by any hand of ours."""
    base = places / place
    folk = [json.loads(x) for x in (base / "people.jsonl").read_text().splitlines() if x.strip()] if (base / "people.jsonl").exists() else []
    folk = owners.housed(folk, places.parent / "story/data/db")   # the build knows the tables' households alone
    homes = {p["home"]: p["household"]["id"] for p in folk if p.get("home") and (p.get("household") or {}).get("id")}
    laid = [(f.parent.name, r) for f in sorted((base / "spaces").glob("*/refs.jsonl")) for r in map(json.loads, filter(str.strip, f.read_text().splitlines()))
            if (r["id"].split(".")[-1].startswith("LAY") and r.get("layout") or every and r.get("layer") == "place" and not r.get("src") and not r.get("removed")) and r.get("kind") != "container" and not r["base"].startswith("ArgoniaOwn")]
    significant = significant or judge({r["base"] for _, r in laid})
    return [dict(id=r["id"], space=s, item=r["base"], count=1, **owner(place, s, r["pos"], folk, homes), why=(WHY if r.get("layout") else "") + str(r.get("why") or "goods"))
            for s, r in laid if significant(r["base"])]


def judge(bases: set):
    from tools.places.stock import split
    from tools.places.stock.records import Records
    first = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"]
    rec = Records.load(first + sorted({b.rsplit(":", 1)[0] for b in bases} - set(first)))
    rules = split.rules()
    return lambda b: bool(it := rec.item(b)) and split.item_class(it, rules)[1]


def level(place: str, write: bool = True, stock: Path = ROOT / "newworld/sources/stock/places", **kw) -> tuple[int, int]:
    """The place's stock source with a row for every such thing and none for what is gone: (added, dropped). A row a hand wrote stays as he wrote it."""
    f = stock / f"{place}.json"
    if not f.exists():
        return 0, 0
    doc = json.loads(f.read_text())
    was = {q["id"]: q for q in doc.get("loose") or []}
    now = {q["id"]: q for q in rows(place, **kw)}
    kept = [q for i, q in was.items() if not str(q.get("why")).startswith(WHY) and (i not in now or now[i]["item"] == q["item"])]
    done = {q["id"] for q in kept}
    doc["loose"] = [*kept, *(q for i, q in now.items() if i not in done)]
    ids = {q["id"] for q in doc["loose"]}
    if write and doc["loose"] != list(was.values()):
        f.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    return len(ids - set(was)), len(set(was) - ids)


def main(argv: list) -> int:
    new, gone = level(argv[0], "--write" in argv, every="--every" in argv)
    print(f"{argv[0]}: {new} things worth taking given their stock row, {gone} rows dropped")
    return 0
