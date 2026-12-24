"""A kit's plants in the game: each row of `plants` (the kit repository's docs/plant-kit.md) becomes a held plant in the
kit's pot, bed or ground. The kit models no plant that grows from earth; its climbers are its own (lite/climber.py there).

    python -m tools.places.kit_plants <place> [--draft <the kit's draft folder>] [--rooms A,B] [--write]

`kit_intake refs`, `room` and `rooms` run it for what they take in; by hand it plants a place again. --draft plants
the outside's (`plants.json`, world units); each room's come from its room.json (metres).

KINDS: the held plants of each kind, one chosen for each row by its id, so a rebuild keeps it. Each was looked at and
measured from its own triangles on 2026-12-23, in metres at scale 1: `tall` from its origin to its top, `across` twice the
radius that holds nine in ten of its points, `scale` the least and most it is laid at, `pot` where its foot is narrow enough
for one, `low` how far its foot stands over its origin. The two from Black Marsh.esm are there because no bush in flower was
found in the other mods. A kind or a size this table lacks stops the intake."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from tools.places.kit_intake import ROOT, UNITS, room_dir

KOTM = "King of the Murkmire.esp:"
KINDS = {
    "fern": [{"base": "Skyrim.esm:0B73B8", "tall": 1.0, "across": 1.6, "scale": (.45, 1.3), "pot": True},          # TreeSwordFern01, 256 triangles
             {"base": "Skyrim.esm:0B73BC", "tall": .77, "across": 1.58, "scale": (.6, 1.5), "pot": True},           # 03, 330
             {"base": "Skyrim.esm:0B73BE", "tall": .97, "across": 1.5, "scale": (.47, 1.34), "pot": True}],         # 04, 328
    "leafy": [{"base": KOTM + "03A57B", "tall": 1.21, "across": 1.54, "scale": (.53, 1.4), "pot": True},            # tropicalplant01, 1,152
              {"base": KOTM + "03A57C", "tall": 1.68, "across": 1.46, "scale": (.5, 1.31), "pot": True}],           # tropicalplant02, 778
    "shrub": [{"base": KOTM + "03A57D", "tall": 1.25, "across": 1.06, "scale": (.52, 1.4), "pot": True},            # tropicalshrub04, 472
              {"base": KOTM + "03A583", "tall": 1.63, "across": 1.44, "scale": (.6, 1.35)},                         # bush01, 384
              {"base": KOTM + "03A582", "tall": 1.23, "across": 1.12, "scale": (.6, 1.4)}],                         # bush04, 500
    "flowering": [{"base": "Black Marsh.esm:17BD1B", "tall": 1.19, "across": 1.68, "scale": (.54, 1.36), "pot": True},      # tropicalshrub01, 508
                  {"base": "Black Marsh.esm:1961A5", "tall": 2.64, "across": 3.52, "scale": (.6, 1.29)}],           # bigshrub2(colorful), 420
    "palm": [{"base": KOTM + "03A57A", "tall": 1.84, "across": .76, "scale": (.54, 1.42), "pot": True},             # palmplant, 320
             {"base": KOTM + "3A3F9D", "tall": 1.89, "across": 1.6, "scale": (.6, 1.38)}],                          # palmokeseedling01, 708
    "banana": [{"base": KOTM + "7FD0F4", "tall": 13.67, "across": 6.16, "scale": (.3, .74)},                        # bananapalm01, 312
               {"base": KOTM + "7FD0F5", "tall": 15.65, "across": 7.7, "scale": (.26, .64)}],                       # bananapalm02, 336
    "slim": [{"base": KOTM + "7FD0FA", "tall": 11.44, "across": 5.36, "scale": (.31, .97)}],                        # gkbjungletreenew14v3, 1,505: the narrowest
    "tree": [{"base": KOTM + "7FD0F9", "tall": 7.91, "across": 4.88, "scale": (.45, 1.2)},                          # gkbjungletreenew12v3, 1,179
             {"base": KOTM + "7FD0FA", "tall": 11.44, "across": 5.36, "scale": (.35, 1.14)},                        # gkbjungletreenew14v3, 1,505
             {"base": KOTM + "7FD0F8", "tall": 11.5, "across": 7.1, "scale": (.35, 1.14)}],                         # gkbjungletreenew11v3, 2,327
    "tallpalm": [{"base": KOTM + "0EB91B", "tall": 14.45, "across": 10.34, "scale": (.41, 1.32), "low": .27},       # datepalm1, 592
                 {"base": KOTM + "0E679F", "tall": 18.12, "across": 8.82, "scale": (.33, 1.05)}],                   # ctq_treepalm02, 1,732
}
TREES = {"banana", "slim", "tree", "tallpalm"}


def choose(plant: dict) -> dict | None:
    """The held plant for one row: of its kind, able to be that tall within its scales and inside `wide`."""
    t, w = float(plant.get("tall") or 0), plant.get("wide")
    fit = [k for k in KINDS[plant["kind"]] if k["scale"][0] - .01 <= t / k["tall"] <= k["scale"][1] + .01
           and (k.get("pot") or not plant.get("fixture")) and (not w or k["across"] * t / k["tall"] <= float(w) * 1.05)]
    return fit[int(hashlib.sha1(str(plant["id"]).encode()).hexdigest(), 16) % len(fit)] if fit else None


def rows(plants: list[dict], place: str, space: str) -> list[dict]:
    """A held plant for each row, as a row of ours. The outside's `at` is in world units, a room's in metres."""
    from tools.places.draft.io import mint
    unit, bad, out = 1.0 if space == "exterior" else UNITS, [], []
    for p in plants:
        who = f"{space}: plant {p.get('id')}"
        if p.get("kind") not in KINDS:
            bad.append(f"{who}: no held plant is known for the kind {p.get('kind')!r} ({', '.join(KINDS)})")
            continue
        k = choose(p)
        if k is None:
            bad.append(f"{who}: no held {p['kind']} is {p.get('tall')} m tall" + (f" within {p['wide']} m" if p.get("wide") else "")
                       + (" in a pot" if p.get("fixture") else ""))
            continue
        size = float(p["tall"]) / k["tall"]
        turn = p.get("turn")
        spin = -float(turn) if turn is not None else int(hashlib.sha1(f"{p['id']}/turn".encode()).hexdigest(), 16) % 6283 / 1000
        x, y, z = (float(v) * unit for v in p["at"])
        out.append({"id": mint(place, "kit-plant", space, str(p["id"])), "edid": None, "base": k["base"],
                    "kind": "tree" if p["kind"] in TREES else "plant",
                    "pos": [round(x, 2), round(y, 2), round(z - k.get("low", 0) * size * UNITS, 2)], "rot": [0, 0, round(spin, 5)],
                    "scale": round(size, 3), "layer": "place", "flags": [], "seat": {"mode": "free"},
                    "kit": {"plant": p["id"], "grows": p["kind"]}})
    if bad:
        raise SystemExit("\n".join(bad))
    return out


def outside(draft: Path, place: str, prefixes: list[str] | None = None, exclude: list[str] | None = None) -> list[dict]:
    """The outdoor plants of a kit's draft; those with a `section` only where the place's sections take it."""
    from tools.places.kit_intake import in_sections
    f = draft / "plants.json"
    got = json.loads(f.read_text()) if f.exists() else []
    return rows([x for x in got if not (prefixes and x.get("section")) or in_sections(x["section"], prefixes, exclude or [])],
                place, "exterior")


def main(argv: list[str] | None = None) -> int:
    from tools.places.hands import write_rows
    a = argparse.ArgumentParser(prog="python -m tools.places.kit_plants", description=__doc__,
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
            new = rows(json.loads((room / "room.json").read_text()).get("plants") or [], q.place, d.name)
        there = [json.loads(line) for line in (d / "refs.jsonl").read_text().splitlines() if line.strip()]
        rest = [r for r in there if not (r.get("kit") or {}).get("plant")]
        total += len(new)
        print(f"{d.name:28} plants {len(new):4}")
        if q.write:
            write_rows(d / "refs.jsonl", rest + new)
    print(f"{total} rows" + ("" if q.write else " (nothing written)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
