"""A light-kit city's own hand-over (`cities/<city>/draft` and its built `Data`) laid out as the folders the intake reads
(tools.places.kit_intake), with each piece given to the place it stands in. The kit's records are never changed.

    python -m tools.places.kit_stage <draft> <Data> <rooms export> <out> --place Thorn --part Fort X0 Y0 X1 Y1 --own Fort Moth

writes `<out>/ProjectDraft` (bases, refs, doors, spots, fires, plants, LAND.npz, each row's `section` begun by its place's
name) and `<out>/rooms` (`Data` and `rooms/<Room>`; models exported in a `rooms` folder are moved up beside the outside's). A part's pieces are those whose section begins with one of `--own`'s
names and those standing in its box (world units); every other piece is the city's. A room's `.` becomes `_`: a room's
name is a folder and an editor id of ours. The Hist a kit reserves (`reservations.json`, role `hist`) becomes the
stand-in the intake puts the held Hist in place of."""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
from pathlib import Path

UNITS = 70.0


def read(f: Path) -> list[dict]:
    if not f.exists():
        return []
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.suffix == ".jsonl" else json.loads(f.read_text())


def giver(place: str, parts: list[tuple[str, tuple[float, ...]]], own: dict[str, list[str]]):
    """Which place a piece belongs to: its section's name first, then the box it stands in, else the city."""
    def of(section: str, at) -> str:
        for name, box in parts:
            if any(section.startswith(p) for p in own.get(name, [])):
                return name
            if box[0] <= at[0] <= box[2] and box[1] <= at[1] <= box[3]:
                return name
        return place
    return of


def hist_rows(reserved: list[dict], have: set[str]) -> tuple[dict, list[dict]]:
    """The reserved Hists as a base without a model and a ref each, for the intake to put the held Hist there."""
    bases, refs = {}, []
    for i, h in enumerate(r for r in reserved if r.get("role") == "hist"):
        key = f"{h['key']}{i or ''}"
        if key in have:
            continue
        r = round(h["footprint"][0] * UNITS / 2)
        bases[key] = {"edid": key, "sig": "STAT", "model": None, "obnd": [-r, -r, 0, r, r, round(h["height"] * UNITS)]}
        refs.append({"id": f"hist-{i}", "key": key, "pos": h["at"], "turn": h.get("turn") or 0, "scale": 1.0, "section": "hist"})
    return bases, refs


def stage(draft: Path, data: Path, rooms: Path | None, out: Path, of) -> dict[str, int]:
    pd = out / "ProjectDraft"
    shutil.rmtree(out, ignore_errors=True)
    pd.mkdir(parents=True)
    (pd / "Data").symlink_to(data.resolve())
    for f in list(data.glob("meshes/[aA]rgonia/*/rooms/*.nif")):          # a small place's rooms lie a folder down: the intake reads one folder
        f.replace(f.parent.parent / f.name)
    bases, refs = read(draft / "bases.json"), read(draft / "refs.jsonl")
    more, trees = hist_rows(read(draft / "reservations.json"), set(bases))
    n: dict[str, int] = {}
    for r in refs + trees:
        who = of(r["section"], r["pos"])
        r["section"] = f"{who}/{r['section']}"
        n[who] = n.get(who, 0) + 1
    (pd / "bases.json").write_text(json.dumps({**bases, **more}))
    (pd / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs + trees))
    rings = [r for r in refs if str(r["key"]).endswith("TreeRing")]          # a square's tree stands in its ring's soil
    for f in ("fires.json", "plants.json", "reservations.json"):
        got = read(draft / f)
        for r in got if f == "plants.json" else ():
            ring = next((q for q in rings if math.dist(q["pos"][:2], r["at"][:2]) < 8), None)
            if ring and not r.get("fixture"):
                r["fixture"], r["bed"] = ring["key"], True          # open soil: any size of plant stands in it
        for r in got:
            at = r.get("at") or r.get("pos") or [sum(v) / len(r["outline"]) for v in zip(*r["outline"])]
            r["section"] = "/".join((of(str(r.get("belongs") or ""), at), str(r.get("belongs") or "streets")))
        (pd / f).write_text(json.dumps(got))
    for f in ("interactions.json", "spots.json", "spaces.json", "ground-intent.json"):
        shutil.copyfile(draft / f, pd / f)
    if (draft / "occluders.json").exists():
        shutil.copyfile(draft / "occluders.json", pd / "occluders.json")
    shutil.copyfile(draft / "land.npz", pd / "LAND.npz")
    if rooms:
        rd = out / "rooms"
        (rd / "rooms").mkdir(parents=True)
        (rd / "Data").symlink_to(((rooms / "Data") if (rooms / "Data").exists() else data).resolve())          # a small place has one Data
        for d in sorted(p for p in rooms.iterdir() if (p / "room.json").exists()):
            (rd / "rooms" / re.sub(r"\W", "_", d.name)).symlink_to(d.resolve())
            n["rooms"] = n.get("rooms", 0) + 1
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kit_stage")
    ap.add_argument("draft", type=Path)
    ap.add_argument("data", type=Path, help="the outside's built Data folder")
    ap.add_argument("rooms", type=Path, help="the rooms' export (Data/, where they have one of their own, and a folder a room)")
    ap.add_argument("out", type=Path)
    ap.add_argument("--place", required=True, help="the city's section name")
    ap.add_argument("--part", nargs=5, action="append", default=[], metavar=("NAME", "X0", "Y0", "X1", "Y1"))
    ap.add_argument("--own", nargs="+", action="append", default=[], metavar="NAME", help="a part's name, then its sections' beginnings")
    a = ap.parse_args(argv)
    parts = [(p[0], tuple(float(v) for v in p[1:])) for p in a.part]
    print(stage(a.draft, a.data, a.rooms, a.out, giver(a.place, parts, {o[0]: o[1:] for o in a.own})))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
