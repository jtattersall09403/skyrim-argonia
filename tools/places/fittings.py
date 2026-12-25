"""`python -m tools.places fittings <place> [<space>...] [--unlit]`: every light fitting of a place as the build composes
it (a copied room's carried refs included), one JSON line each: id, space, base, edid, pos, `lit_form` (its base is not
an unlit or burnt-out form, by light_pairs.CLASSES) and `light` (the id of a placed light within lights.BIND of it, or
null). A fitting is what the lights stage binds a light to (lights.is_fixture) and that burns: a window, a stair
flight, a roof's firebreak wall or a lighter (a barge) matches the fixture words but holds no flame (NOT_BURNING; the
city kit's `<material>light` pieces are window bays, its `Light...Lattice` and `Light...Slot` pieces panes in a wall, its
`...Flight` stairs, measured in the kit's source; stacked firewood, a bush, a spell tome and light armour are none). `--unlit` prints only those lacking
either; the last line is the tally. Exit 1 while any fitting lacks either (the place-light check).
"""
from __future__ import annotations

import argparse
import json
import math
import re

from tools.places import life, light_pairs
from tools.places.draft import lights

NOT_BURNING = re.compile(r"window|lancet|flight|lighter|firebreak|(?:ochre|plaster|brick|ashlar|stone|timber)light|wardlights"
                         r"|firewood|bush|spelltome|funerarymask|light(?:helmet|gauntlets|cuirass|boots)|hidegauntlets|light\w*(?:lattice|slot)\d",
                         re.I)


def rows(P: dict, spaces: set[str] | None = None) -> list[dict]:
    refs = [r for r in life._live(P["refs"]) if not spaces or r["space"] in spaces]
    B = P["bases"]
    lit = [r for r in refs if r.get("kind") == "light" or str((B.get(r["base"]) or {}).get("type") or "") in ("LIGH", "Light")]
    out = []
    for r in refs:
        b = B.get(r["base"]) or {}
        if r in lit or not lights.is_fixture(r, B) or NOT_BURNING.search(f"{b.get('edid') or ''} {b.get('model') or ''}"):
            continue
        near = min(((math.dist(r["pos"], q["pos"]), q["id"]) for q in lit if q["space"] == r["space"]), default=None)
        out.append({"id": r["id"], "space": r["space"], "base": r["base"], "edid": b.get("edid"), "pos": r["pos"],
                    "lit_form": light_pairs.kind_of(b.get("edid") or "", b.get("model") or "") != "unlit",
                    "light": near[1] if near and near[0] <= lights.BIND else None})
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="tools.places fittings")
    ap.add_argument("place")
    ap.add_argument("space", nargs="*")
    ap.add_argument("--unlit", action="store_true")
    a = ap.parse_args(argv)
    got = rows(life.load(a.place), set(a.space) or None)
    bad = [f for f in got if not (f["lit_form"] and f["light"])]
    for f in bad if a.unlit else got:
        print(json.dumps(f))
    print(json.dumps({"fittings": len(got), "unlit_form": sum(not f["lit_form"] for f in got),
                      "no_light": sum(not f["light"] for f in got)}))
    return 1 if bad else 0
