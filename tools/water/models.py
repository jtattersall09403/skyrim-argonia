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
        if not (WATER.search(d) or any("water" in b for b in u["bases"])):
            continue
        out.append({"model": path.removeprefix("meshes\\"), "placed": u["placed"], "places": len(u["spaces"]), "indoors": u["indoors"],
                    "bases": sorted(u["bases"], key=lambda b: -b["placed"]), **anatomy(d)})
    return sorted(out, key=lambda r: -r["placed"])


def main() -> None:
    from tools.places.assets.resolve import default
    r = rows(World(), default().read)
    (DOC / "water-models.jsonl").write_text("".join(json.dumps(x) + "\n" for x in r))
    print(len(r), "models;", sum(bool(x["bad"]) for x in r), "with a block not read")


if __name__ == "__main__":
    main()
