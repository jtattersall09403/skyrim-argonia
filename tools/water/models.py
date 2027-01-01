"""Every water model the game's plugins place, taken apart (anatomy.py): docs/research/skyrim/water-models.jsonl.

    python -m tools.water.models       a model is water's when its bytes hold a water texture or the water shader and a base of
                                       ACTI, MSTT or STAT places it, or its base has a water type of its own; one row a model."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

from tools.water.anatomy import anatomy
from tools.water.tables import World

DOC = Path(__file__).resolve().parents[2] / "docs" / "research" / "skyrim"
WATER = re.compile(rb"BSWaterShaderProperty|textures\\[ -~]*?(?:fxwater|whitewater|fluid|watertile|water_|waterdrop|fxsplash|lavabubble|fxvolwater|foamtile)"
                   rb"[ -~]*?\.dds", re.I)
BY_NAME = re.compile(r"effects\\(ambient\\)?fx\w*(waterfall|mist|splash|drip|rapid|creek|ripple|steam)|dripanim|watergate|\\lod\\.*water", re.I)
SKIP = re.compile(r"\\(signage|apocrypha\\respec|animated\\apos|runeplatform)")


def used(W: World) -> dict[str, dict]:
    m: dict[str, dict] = defaultdict(lambda: {"bases": [], "placed": 0, "spaces": set(), "indoors": 0})
    for b in W.bases.values():
        if b["model"] and b["sig"] in ("ACTI", "MSTT", "STAT", "FURN"):
            o = W.of(b["id"])
            q = m["meshes\\" + b["model"].replace("/", "\\").removeprefix("\\").removeprefix("meshes\\")]
            q["bases"].append({k: b.get(k) for k in ("id", "edid", "sig", "water", "sound", "script") if b.get(k)} | {"placed": len(o)})
            q["placed"] += len(o)
            q["spaces"] |= {W.space(i) for i in o}
            q["indoors"] += sum(W.indoors(i) for i in o)
    return m


def rows(W: World, read) -> list[dict]:
    out = []
    for path, u in sorted(used(W).items()):
        if SKIP.search(path) or not (d := read(path)):
            continue
        if not (WATER.search(d) or any("water" in b for b in u["bases"]) or u["placed"] and BY_NAME.search(path)):
            continue
        out.append({"model": path.removeprefix("meshes\\"), "placed": u["placed"], "places": len(u["spaces"]), "indoors": u["indoors"],
                    "bases": sorted(u["bases"], key=lambda b: -b["placed"]), **anatomy(d)})
    return sorted(out, key=lambda r: -r["placed"])


def slim(r: dict) -> dict:
    """A row as it is written: nothing false or empty, a track as its numbers, so the list stays small enough to publish."""
    def bare(d):
        return {k: v for k, v in d.items() if v not in (None, False, [], {}, "") and k not in ("corner_colour_mean", "corners", "extra", "light_share", "clamp", "range", "corner_alpha")}

    def track(t):
        return bare({k: v for k, v in t.items() if k not in ("keys", "flags", "frequency", "start") or k == "keys" and len(v) > 2
                     or k == "frequency" and v != 1 or k == "flags" and v != 72 or k == "start" and v})
    return {**bare(r), "sheets": [bare({**s, "tracks": [track(t) for t in s.get("tracks", [])]}) for s in r["sheets"]],
            "particles": [bare(p) for p in r["particles"]]}


def the_games(R=None):
    """A reader of the game's own archives alone: a mod's loose copy of a water model wins over them in our game."""
    from tools.places.assets.resolve import _decompress, default
    arcs = [a for n, a in (R or default()).archives() if n.startswith("Skyrim - ")]

    def read(path: str) -> bytes | None:
        k = path.replace("\\", "/")
        return next((_decompress(a, k) for a in arcs if k in a.files), None)
    return read


def named(a: dict) -> set[str]:
    """Every texture a model asks for."""
    t = {x for s in a["sheets"] for x in (s.get("texture"), s.get("palette"), *s.get("textures", []))}
    return {x for x in t | {p.get(k) for p in a["particles"] for k in ("texture", "palette")} if x}


def ours(R, path: str, a: dict) -> dict | None:
    """What our own game draws instead, where a mod's copy wins: whose it is and what differs."""
    w = R.where(path) or ""
    if w.startswith("bsa:Skyrim - ") or not w:
        return None
    b = anatomy(R.read(path))

    def quick(q):
        return {s["name"]: max((m["units_per_second"] for m in s.get("moves", {}).values()), default=0) for s in q["sheets"] if not s["hidden"]}
    x, y = quick(a), quick(b)
    return {"from": w, "triangles": [a["triangles"], b["triangles"]], "draws": [a["draws"], b["draws"]],
            "speeds": {k: [x.get(k), y.get(k)] for k in {*x, *y} if x.get(k) != y.get(k)},
            "textures_nobody_ships": sorted(t for t in named(b) if not R.where("textures\\" + t + ".dds"))}


def main() -> None:
    from tools.places.assets.resolve import default
    R = default()
    r = rows(World(), the_games(R))
    for x in r:
        if (o := ours(R, "meshes\\" + x["model"], x)):
            x["ours"] = o
    (DOC / "water-models.jsonl").write_text("".join(json.dumps(slim(x), separators=(",", ":")) + "\n" for x in r))
    print(len(r), "models;", sum(bool(x["bad"]) for x in r), "with a block not read")


if __name__ == "__main__":
    main()
