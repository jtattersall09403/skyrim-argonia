"""A kit's fires in the game: each row of `fires` (the kit repository's docs/fire-kit.md) becomes Skyrim's own flame on
the kit's fixture, with Skyrim's own light for that fire. The kit never models a flame.

    python -m tools.places.kit_fires <place> [--draft <the kit's draft folder>] [--rooms A,B] [--write]

`kit_intake refs`, `room` and `rooms` run it for what they take in; by hand it lays a place's fires again. --draft lays
the outside's (`fires.json`, world units); each room's come from its room.json (metres).

KINDS, measured in Skyrim.esm on 2026-12-23 (693,333 placed things): the flame laid most often on that kind of fixture;
`bed`, how wide its coals are at scale 1, in units, so the scale is the kit's bed over it; `scale`, the least and most
Skyrim lays it at in nineteen of twenty; the lights bound to that fire most often, plain, casting shadows and out of
doors; `up`, the light's height over the flame;
`high`, the flame's height at scale 1, which the draft check needs clear above it. The flame's record carries its own sound and no hazard, so neither is
placed. A pit too small for the hearth's logs takes the cook fire's flame. A lantern and a shut oven have no flame, a torch is Skyrim's whole one. A kind or a size this table lacks stops the
intake."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from tools.places.kit_lights import STREET as LAMP
from tools.places.kit_lights import spread
from tools.places.kit_intake import ROOT, UNITS, room_dir

CANDLE, TORCH, STREET = "Skyrim.esm:03611F", "Skyrim.esm:088243", "Skyrim.esm:0C9F38"
STREET_LAMP = LAMP["base"]
FIRESIDE = {"plain": TORCH, "shadow": "Skyrim.esm:088242", "out": STREET}     # DefaultTorch01NS, DefaultTorch01, LightTorchOutdoors
KINDS = {
    # FXfireWithEmbersLogs01 (201 placed): logs, coals and a camp fire's crackle. FarmInteriorFireLight01 by 66 of 87 lit
    # home fireplaces; LightCampFire01 by 96 of 100 lit camp fires
    "hearth": {"flame": "Skyrim.esm:04318B", "bed": 96, "high": 67, "scale": (.62, 1.71), "up": 46,
               "plain": "Skyrim.esm:0CD065", "shadow": "Skyrim.esm:059B71", "out": "Skyrim.esm:0AF8BA"},
    "brazier": {"flame": "Skyrim.esm:033DA4", "bed": 76, "high": 66, "scale": (.54, 1.45), "up": 55, **FIRESIDE},     # FXfireWithEmbersHeavy (1,217)
    "cook": {"flame": "Skyrim.esm:033DA9", "bed": 76, "high": 27, "scale": (.51, 1.64), "up": 42, **FIRESIDE},        # FXfireWithEmbersLight (1,106)
    "forge": {"flame": "Skyrim.esm:033DA4", "bed": 76, "high": 66, "scale": (.54, 1.45), "up": 63,                    # LightForgeFire01
              "plain": "Skyrim.esm:0B15EE", "shadow": "Skyrim.esm:0B15EE", "out": "Skyrim.esm:0B15EE"},
    "coals": {"flame": "Skyrim.esm:03BD2E", "bed": 76, "scale": (.51, 1.72), "up": 42, **FIRESIDE},       # FXfireWithEmbersOut (437)
    # TESTCandleFlame01: the one candle flame Skyrim places by itself; its candles carry the same one inside their model
    "candle": {"flame": "Skyrim.esm:0B9FAD", "up": 10, "plain": CANDLE, "shadow": CANDLE, "out": "Skyrim.esm:088238"},
    "lantern": {"up": 0, "plain": CANDLE, "shadow": CANDLE, "out": STREET_LAMP},                  # SLightCandleStreet01
    "torch": {"flame": "Skyrim.esm:101592", "up": 2, "ahead": 70,                                         # TorchPermanantOn
              "plain": "Skyrim.esm:0BCC9D", "shadow": "Skyrim.esm:0BCC9D", "out": "Skyrim.esm:0BCC9D"},
    "shut": {},                                                       # an oven or stove nobody can see into: nothing laid
    "smoke": {"flame": "Skyrim.esm:0B09ED"},                                                              # FXSmokeChimney02
}
TALL = 124                      # how high the cook fire's and the brazier's flame stands at its own size (their models' bounds)
LOGS_OF_ITS_OWN = "brazier"     # a hearth whose kit modelled its logs takes the flame that brings none


def rows(fires: list[dict], place: str, space: str) -> list[dict]:
    """The flame and the light of each fire, as rows of ours. The outside's `at` is in world units, a room's in metres."""
    from tools.places.draft.io import mint
    from tools.places.kit_lights import STREET
    outside = space == "exterior"
    unit, bad, out = 1.0 if outside else UNITS, [], []
    for f in fires:
        who, k = f"{space}: fire {f.get('id')}", KINDS.get(f.get("kind"))
        if k is None:
            bad.append(f"{who}: no flame of Skyrim's is known for the kind {f.get('kind')!r} ({', '.join(KINDS)})")
            continue
        if f["kind"] == "hearth" and f.get("own_logs"):
            k = {**k, **{x: KINDS[LOGS_OF_ITS_OWN][x] for x in ("flame", "bed", "high", "scale")}}
        if f["kind"] == "cook" and "oven" in str(f.get("fixture") or "").lower():    # under a dome the flame would stand through it
            k = {**k, "flame": KINDS["coals"]["flame"]}
        size = 1.0
        if f["kind"] == "hearth" and 0 < float(f.get("width") or 0) * UNITS / k["bed"] < k["scale"][0] - .01:   # too small a pit for logs
            k = KINDS["cook"]
        if "bed" in k:
            size = float(f.get("width") or 0) * UNITS / k["bed"]
            lo, hi = k["scale"]
            if not lo - .01 <= size <= hi + .01:
                bad.append(f"{who}: a bed {f.get('width')} m wide needs the flame at {size:.2f}; Skyrim lays it at {lo} to {hi}")
                continue
        if f.get("over") and k.get("flame") in (KINDS["cook"]["flame"], KINDS["brazier"]["flame"]) and TALL * size > float(f["over"]) * UNITS:
            k = {**k, "flame": KINDS["coals"]["flame"]}      # a pan or a pot hangs lower than the flame is tall: coals under it
        if "ahead" in k and not f.get("out"):
            bad.append(f"{who}: a torch says which way is out from its wall")
            continue
        if "plain" in k and not f.get("light") and not f.get("why"):
            bad.append(f"{who}: has no light and says no reason")
            continue
        at = [float(v) * unit for v in f["at"]]
        turn = math.atan2(*map(float, f["out"])) if "ahead" in k else 0.0      # its back is at -y, turning clockwise

        def row(part: str, base: str, kind: str, pos: list[float], scale: float = 1.0) -> dict:
            return {"id": mint(place, "kit-fire", space, str(f["id"]), part), "edid": None, "base": base, "kind": kind,
                    "pos": [round(v, 2) for v in pos], "rot": [0, 0, round(turn, 5) if part == "flame" else 0],
                    "scale": round(scale, 3), "layer": "place", "flags": [], "seat": {"mode": "free"},
                    "kit": {"fire": f["id"], "burns": f["kind"]},
                    **({"emittance": STREET["emittance"]} if kind == "light" and base == STREET["base"] else {})}   # brighter by night
        if "flame" in k:
            out.append(row("flame", k["flame"], "other", at, size))
        if "plain" in k and f.get("light"):
            ahead = k.get("ahead", 0)
            p = ([float(v) * unit for v in f["light_at"]] if f.get("light_at") else
                 [at[0] + ahead * math.sin(turn), at[1] + ahead * math.cos(turn), at[2] + k["up"] * max(size, .3)])
            out.append(row("light", k["out" if outside else "shadow" if f.get("shadow") else "plain"], "light", p))
    if bad:
        raise SystemExit("\n".join(bad))
    return out


def outside(draft: Path, place: str, prefixes: list[str] | None = None, exclude: list[str] | None = None) -> list[dict]:
    """The outdoor fires of a kit's draft; those with a `section` only where the place's sections take it."""
    from tools.places.kit_intake import in_sections
    f = draft / "fires.json"
    got = json.loads(f.read_text()) if f.exists() else []
    out = rows([x for x in got if not (prefixes and x.get("section")) or in_sections(x["section"], prefixes, exclude or [])],
               place, "exterior")
    lamps = [r for r in out if r["base"] == STREET_LAMP]             # lanterns side by side share one light
    lit = {r["id"] for r in spread(lamps)}
    return [r for r in out if r["base"] != STREET_LAMP or r["id"] in lit]


def main(argv: list[str] | None = None) -> int:
    from tools.places.hands import write_rows
    a = argparse.ArgumentParser(prog="python -m tools.places.kit_fires", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("place")
    a.add_argument("--draft", type=Path)
    a.add_argument("--rooms")
    a.add_argument("--write", action="store_true")
    q = a.parse_args(argv)
    total = 0
    for d in sorted((ROOT / "newworld" / "places" / q.place / "spaces").iterdir()):
        if d.name == "exterior":
            if not q.draft:
                continue
            new = outside(q.draft, q.place)
        else:
            room = room_dir(q.place, d.name) if not q.rooms or d.name in q.rooms.split(",") else None
            if room is None:
                continue
            new = rows(json.loads((room / "room.json").read_text()).get("fires") or [], q.place, d.name)
        there = [json.loads(line) for line in (d / "refs.jsonl").read_text().splitlines() if line.strip()]
        rest = [r for r in there if not (r.get("kit") or {}).get("fire")]
        total += len(new)
        print(f"{d.name:28} flames {sum(r['kind'] != 'light' for r in new):3}  lights {sum(r['kind'] == 'light' for r in new):3}")
        if q.write:
            write_rows(d / "refs.jsonl", rest + new)
    print(f"{total} rows" + ("" if q.write else " (nothing written)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
