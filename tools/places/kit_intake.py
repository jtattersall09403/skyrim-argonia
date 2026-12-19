"""Take a place built whole by the owner's city kit into our place files (docs/design/kit-built-places.md, skill
place-kit-intake).

The kit (jtattersall09403/codex-city-kit-builder) stages a city at our coordinates in `work/<City>/ProjectDraft`:
its models under `Data/`, one STAT or DOOR base a model (`bases.json`), the placed references by cell row
(`refs/cy*.jsonl`), door slots (`interactions.json`) and reserved spots (`reservations.json`). This tool moves them
into our pipeline:

    python -m tools.places.kit_intake statics <ProjectDraft> --namespace gideon   # bases -> newworld/sources/own/kit_statics.json
    python -m tools.places.kit_intake data <ProjectDraft> --namespace gideon      # Data -> ~/.argonia/derived/argonia-<ns>/
    python -m tools.places.kit_intake sections <ProjectDraft>                     # the sections and their counts
    python -m tools.places.kit_intake refs <ProjectDraft> <place_id> --sections Watch   # refs -> spaces/exterior/refs.jsonl

A kit base is a static of ours keyed `ArgoniaOwn.esp:<6 hex>` in the kit block (KIT_BASE onward), stable for life:
a key once given to a model is never given to another, so a rerun after a kit rebuild keeps every id. The build writes
each as a `modelstatic` record under the place's own form ids (own_bases.plan_own)."""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIT_FILE = ROOT / "newworld" / "sources" / "own" / "kit_statics.json"
KIT_BASE = 0x0E0000          # the kit block of ArgoniaOwn.esp's pseudo keys (pack statics 00C000, banners 00D000)
KIT_END = 0x0EFFFF
PLUGIN = "ArgoniaOwn.esp"
UNITS = 70.0
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))


def load(path: Path = KIT_FILE) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def statics(draft: Path, namespace: str, path: Path = KIT_FILE, bases_file: Path | None = None) -> dict:
    """Every kit base as a row of kit_statics.json: keys kept from the file, a new model given the next free key."""
    bases = json.loads((bases_file or draft / "bases.json").read_text())
    have = load(path)
    by_kit = {(v["namespace"], v["kit"]): k for k, v in have.items()}
    nxt = max((int(k.split(":")[1], 16) for k in have), default=KIT_BASE - 1) + 1
    for kit_key, b in sorted(bases.items()):
        lo, hi = b["obnd"][:3], b["obnd"][3:]
        row = {"edid": f"ArgoniaKit{namespace.title()}_{kit_key}", "model": b["model"].replace("\\", "/"),
               "bounds": [lo, hi], "sig": b["sig"], "kit": kit_key, "namespace": namespace}
        k = by_kit.get((namespace, kit_key))
        if k is None:
            if nxt > KIT_END:
                raise SystemExit("the kit block of ArgoniaOwn.esp is full")
            k = f"{PLUGIN}:{nxt:06X}"
            nxt += 1
        have[k] = row
    path.write_text(json.dumps(dict(sorted(have.items())), indent=1) + "\n")
    return have


def data(draft: Path, namespace: str) -> Path:
    """The kit's models and textures into our derived folder (decision 0014: made on the machine, never committed)."""
    dest = DERIVED / f"argonia-{namespace}"
    for sub in ("meshes", "textures"):
        src = draft / "Data" / sub
        if src.is_dir():
            shutil.copytree(src, dest / sub, dirs_exist_ok=True)
    return dest


def kit_refs(draft: Path) -> list[dict]:
    out = []
    for f in sorted((draft / "refs").glob("cy*.jsonl")):
        out += [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
    return out


def in_sections(sec: str, prefixes: list[str], exclude: list[str]) -> bool:
    return any(sec.startswith(p) for p in prefixes) and not any(sec.startswith(p) for p in exclude)


def place_rows(draft: Path, place_id: str, prefixes: list[str], exclude: list[str], namespace: str,
               table: dict | None = None) -> list[dict]:
    """The place's kit refs as exterior rows of ours: an id minted from the kit's identity, the base's kit key, the
    pose as staged (world units, radians), seated free (the kit's heights stand; the ground is patched to them)."""
    from tools.places.draft.io import mint
    table = load() if table is None else table
    keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
    rows = []
    for r in kit_refs(draft):
        if not in_sections(r["section"], prefixes, exclude):
            continue
        kit = r["base"].split(":", 1)[1]
        base = keys.get(kit)
        if base is None:
            raise SystemExit(f"{kit}: not in kit_statics.json (run statics first)")
        rows.append({"id": mint(place_id, "kit", r["id"]), "edid": None, "base": base,
                     "kind": "door" if table[base]["sig"] == "DOOR" else "static",
                     "pos": [round(v, 3) for v in r["pos"]], "rot": [r["rx"], r["ry"], r["rz"]], "scale": r["scale"],
                     "layer": "place", "flags": [], "seat": {"mode": "free"},
                     "kit": {"id": r["id"], "section": r["section"]}})
    return sorted(rows, key=lambda q: q["id"])


def room_statics(room: Path, namespace: str, path: Path = KIT_FILE) -> dict:
    """A kit room's models as kit statics (bounds read from each NIF), keys kept as `statics` keeps them."""
    from tools.navmesh.nif_bounds import bounds
    mesh_dir = room / "Data" / "meshes" / "Argonia" / namespace.title()
    bases = {}
    for p in json.loads((room / "survey" / "placements.json").read_text()):
        b = bounds((mesh_dir / f"{p['mesh']}.nif").read_bytes())
        bases[p["mesh"]] = {"sig": p["type"], "model": f"Argonia\\{namespace.title()}\\{p['mesh']}.nif",
                            "obnd": [*map(math.floor, b["lo"]), *map(math.ceil, b["hi"])]}
    tmp = room / "Review" / "bases.json"
    tmp.write_text(json.dumps(bases))
    return statics(room, namespace, path, bases_file=tmp)


def room_rows(room: Path, place_id: str, space: str, outside_door: str, namespace: str,
              table: dict | None = None) -> tuple[list[dict], dict]:
    """A kit room as an interior of ours: its pieces as rows in the room's own cell (game units, the room's frame),
    its door the room's hatch or leaf paired with the exterior door `outside_door` (our id) both ways, each arrival
    where the kit set it. Returns (the room's rows, the exterior door's `door` field)."""
    from tools.places.draft.io import mint
    table = load() if table is None else table
    keys = {v["kit"]: k for k, v in table.items() if v["namespace"] == namespace}
    rec = json.loads((room / "room.json").read_text())
    rows, door_id = [], None
    for i, p in enumerate(json.loads((room / "survey" / "placements.json").read_text())):
        rid = mint(place_id, "kit-room", space, str(i), p["mesh"])
        row = {"id": rid, "edid": None, "base": keys[p["mesh"]], "kind": "door" if p["type"] == "DOOR" else "static",
               "pos": [round(float(v), 3) for v in p["position"]], "rot": [0, 0, float(p["yaw"])], "scale": p["scale"],
               "layer": "place", "flags": [], "seat": {"mode": "free"}, "kit": {"room": rec["shell"], "slot": p.get("slot")}}
        if p["type"] == "DOOR" and door_id is None:
            door_id = rid
            x, y, z, a = rec["arrival"]
            row["door"] = {"to_space": "exterior", "to_ref": outside_door}
            inside = {"to_pos": [round(x * UNITS, 2), round(y * UNITS, 2), round(z * UNITS, 2)], "to_rot": [0, 0, float(a)]}
        rows.append(row)
    if door_id is None:
        raise SystemExit(f"{rec['shell']}: the room has no door")
    return rows, {"to_space": space, "to_ref": door_id, **inside}


STEP_OUT = 100.0   # units: a step out from an outside door's leaf, where its way out lands (place-doors, The arrival)


def ways(ext: dict, room_door: dict) -> None:
    """A kit door pair's ways through, each in the space it leads to: into the room at the kit's arrival (the outside
    door's `to_pos`, `to_rot`), out a step from the outside leaf on its open side, facing away from it (the room
    door's `to_pos`, `to_rot`, and the outside door's `arrival`, the same value). A kit building stands behind its
    leaf's local +y, so its open side is local -y."""
    x, y, z = ext["pos"]
    t = float((ext.get("rot") or [0, 0, 0])[2])
    out = [round(x - STEP_OUT * math.sin(t), 2), round(y - STEP_OUT * math.cos(t), 2), round(z, 2)]
    d = room_door["door"]
    if "arrival" in d:   # an older intake wrote the room's arrival on the room's own door
        ext["door"].setdefault("to_pos", d.pop("arrival"))
    if "arrival_yaw" in d:
        ext["door"].setdefault("to_rot", [0, 0, float(d.pop("arrival_yaw"))])
    d["to_pos"], d["to_rot"] = out, [0, 0, round((t + math.pi) % (2 * math.pi), 5)]
    ext["door"]["arrival"] = list(out)


def reserve_rows(room: Path, place_id: str, space: str, roles: dict[str, tuple[str, str]]) -> list[dict]:
    """The kit room's reserves (`room.json` `reserves`: a role, a pose in metres in the room's frame, an extent) given
    held things of ours: `roles` maps a reserve's role to (kind, base). Each row stands at its reserve's pose in game
    units, turned as the reserve is, with an id minted from the room, the role and its order (reruns keep ids). It
    carries no `kit` field: the kit made the spot, we made the thing, so the checks judge it as ours."""
    from tools.places.draft.io import mint
    rec = json.loads((room / "room.json").read_text())
    rows, seen = [], Counter()
    for r in rec.get("reserves") or []:
        role = r["role"]
        seen[role] += 1
        if role not in roles:
            continue
        kind, base = roles[role]
        x, y, z, yaw = (list(r["position"]) + [0.0])[:4]
        rows.append({"id": mint(place_id, "kit-reserve", space, role, str(seen[role])), "edid": None, "base": base,
                     "kind": kind, "pos": [round(x * UNITS, 2), round(y * UNITS, 2), round(z * UNITS, 2)],
                     "rot": [0, 0, float(yaw)], "scale": 1, "layer": "place", "flags": [], "seat": {"mode": "free"},
                     "why": f"the city kit's reserve '{role}' in {rec['shell']}",
                     "reserve": {"role": role, "extent": [round(v * UNITS, 1) for v in (r.get("extent") or [])]}})
    return rows


FIT_SLACK = 1.15   # a thing up to this much wider or deeper than its reserve still sits in the kit's spot


def seat_reserves(place: str, space: str) -> tuple[list[str], list[str]]:
    """Seat the room's reserve rows as the kit seats a reserved thing (its bearing fit): the reserve's z is where the
    thing's underside stands, never its origin, so each row is set on the surface truly under its mesh and pushed out
    of what it cuts (tools/places/settle.py, from the meshes' triangles), and the settled pose written back to the
    rows. Returns what is still wrong: a row settle could not seat, or a thing wider or deeper than its reserve (a
    base too big for the kit's spot: choose a smaller one)."""
    from tools.places import settle, shape
    from tools.places.hands import write_rows
    from tools.places.look.scene import Scene
    from tools.places.seat import PLACES
    f = PLACES / place / "spaces" / space / "refs.jsonl"
    rows = [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
    res = {r["id"]: r for r in rows if r.get("reserve")}
    sc = Scene(place, None, space=space)
    bad, notes = [], []
    for i, r in res.items():
        p = next((q for q in sc.pieces if q["id"] == i), None)
        ext = r["reserve"].get("extent") or []
        if p is None or len(ext) < 2:
            continue
        S = shape.posed(p)
        w, d = float(S.hi[0] - S.lo[0]), float(S.hi[1] - S.lo[1])
        if r["rot"][2] % math.pi > math.pi / 4 and r["rot"][2] % math.pi < 3 * math.pi / 4:
            w, d = d, w
        if w > ext[0] * FIT_SLACK or d > ext[1] * FIT_SLACK:
            notes.append(f"{i} ({r['reserve']['role']}): {r['base']} is {w:.0f} x {d:.0f} units, the kit's reserve "
                       f"{ext[0]:.0f} x {ext[1]:.0f}")
    got = settle.settle(sc.pieces, list(res), {})
    for g in got:
        if g.get("left"):
            bad.append(f"{g['id']}: {g['did']}")
            continue
        r = res[g["id"]]
        r["pos"] = [round(r["pos"][0] + g["dx"], 2), round(r["pos"][1] + g["dy"], 2), round(r["pos"][2] + g["dz"], 2)]
    write_rows(f, rows)
    return bad, notes


def paint_rows(intent: dict, textures: dict[str, str], pins: dict[str, tuple[float, float]]) -> dict[str, list[dict]]:
    """The kit's symbolic ground paint (ProjectDraft/ground-intent.json rows, each naming a texture by editor id) as
    paint.jsonl strokes of the place whose pin is nearest the stroke's middle, each texture resolved to our land
    texture's key (`textures`: editor id -> key); numbered from paint.0001 in each place."""
    out: dict[str, list[dict]] = {p: [] for p in pins}
    for r in intent["rows"]:
        pts = r.get("polygon") or [p[:2] for p in r.get("points") or []]
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        place = min(pins, key=lambda p: (pins[p][0] - cx) ** 2 + (pins[p][1] - cy) ** 2)
        row = {k: v for k, v in r.items() if k not in ("id", "edid")}
        row.update(texture=textures[r["edid"]], by="agent", why=f"{r.get('why', '')} (the city kit's {r['edid']})")
        out[place].append(row)
    for rows in out.values():
        for i, row in enumerate(rows, 1):
            row["id"] = f"paint.{i:04d}"
    return out


def make_ground(place_id: str, root: Path) -> Path | None:
    """A kit place's ground bundle (`ground.<place_id>`), extracted from our world file round the place when no tool
    has made it yet: the kit place has no source drafting stage that would (a carried place's comes at place-site).
    Only under the bundles root the extractor writes to; elsewhere (a test's root) None."""
    from tools.places import extract
    if Path(root).resolve() != extract.BUNDLES.resolve():
        return None
    return extract.run(extract.ground_job(extract.load_place(place_id), None))


def ensure_bundle(bundle_id: str, root: Path) -> bool:
    """The source bundle of a kit-built place (`src.kit.<place_id>`), made on demand and never committed: the kit's
    statics as its bases, no refs (the place's refs are its own files), and the place's ground as the source's ground,
    since the kit builds at our coordinates. The tools read a kit place through it as they read a carried one. Returns
    whether it was made."""
    if not bundle_id.startswith("src.kit."):
        return False
    place_id = bundle_id[len("src.kit."):]
    ground = root / f"ground.{place_id}"
    if not (ground / "bundle.json").exists():
        ground = make_ground(place_id, root)
        if ground is None:
            return False
    bdir = root / bundle_id
    table = load()
    stamp = {"kit_statics": __import__("hashlib").sha256(KIT_FILE.read_bytes()).hexdigest()[:16] if KIT_FILE.exists() else None,
             "ground": json.loads((ground / "bundle.json").read_text()).get("stamp")}
    bj = bdir / "bundle.json"
    if bj.exists() and json.loads(bj.read_text()).get("stamp") == stamp:
        return True
    tmp = bdir.with_name(bdir.name + ".part")
    shutil.rmtree(tmp, ignore_errors=True)
    (tmp / "spaces" / "exterior").mkdir(parents=True)
    gmeta = json.loads((ground / "bundle.json").read_text())
    meta = {"bundle_id": bundle_id, "kind": "source", "title": f"The owner's city kit at {place_id}",
            "plugins": gmeta.get("plugins", []), "source_plugins": [], "worldspace": gmeta.get("worldspace"),
            "worldspace_edid": gmeta.get("worldspace_edid"), "anchor": gmeta.get("anchor"),
            "cells": gmeta.get("cells", []), "stamp": stamp}
    bj_tmp = tmp / "bundle.json"
    bj_tmp.write_text(json.dumps(meta, indent=1))
    rows = [{"key": k, "edid": v["edid"], "type": "Door" if v["sig"] == "DOOR" else "Static",
             "kind": "door" if v["sig"] == "DOOR" else "static", "name": None, "model": v["model"],
             "plugin": PLUGIN, "bounds": v["bounds"], "nordic": False} for k, v in sorted(table.items())]
    (tmp / "bases.jsonl").write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows))
    (tmp / "npcs.jsonl").write_text("")
    gx = ground / "spaces" / "exterior"
    sj = json.loads((gx / "space.json").read_text())
    (tmp / "spaces" / "exterior" / "space.json").write_text(json.dumps({**sj, "refs": 0, "doors": 0}, indent=1))
    (tmp / "spaces" / "exterior" / "refs.jsonl").write_text("")
    (tmp / "spaces" / "exterior" / "navmesh.jsonl").write_text("")
    for f in ("terrain.json", "terrain.f32"):
        shutil.copyfile(gx / f, tmp / "spaces" / "exterior" / f)
    if bdir.is_symlink():   # a link to another tree's copy (the look daemon's bundles): this tree's own made in its place
        bdir.unlink()
    shutil.rmtree(bdir, ignore_errors=True)
    tmp.rename(bdir)
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kit_intake")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("statics", "data", "sections"):
        p = sub.add_parser(name)
        p.add_argument("draft", type=Path)
        p.add_argument("--namespace", default="gideon")
    p = sub.add_parser("refs")
    p.add_argument("draft", type=Path)
    p.add_argument("place")
    p.add_argument("--sections", nargs="+", required=True, help="the section name prefixes of this place")
    p.add_argument("--exclude", nargs="*", default=[])
    p.add_argument("--namespace", default="gideon")
    p = sub.add_parser("room")
    p.add_argument("room", type=Path, help="a kit room's game folder (RoomDraft-*/<Shell>)")
    p.add_argument("place")
    p.add_argument("space")
    p.add_argument("--door", required=True, help="our id of the exterior door the room is entered by")
    p.add_argument("--name", required=True, help="the room's name, shown on its door and inside")
    p.add_argument("--copy-of", required=True, help="the header cell `<source_id>/<cell edid>` (lighting, sound, flags)")
    p.add_argument("--namespace", default="gideon")
    p = sub.add_parser("reserves")
    p.add_argument("room", type=Path, help="a kit room's game folder (RoomDraft-*/<Shell>)")
    p.add_argument("place")
    p.add_argument("space")
    p.add_argument("--role", action="append", default=[], required=True,
                   help="ROLE=KIND:BASE, e.g. \"keeperBedroll=furniture:CampNewZainab.esp:000036\"")
    p = sub.add_parser("ways", help="write every kit door pair's ways through of a place already taken in")
    p.add_argument("place")
    a = ap.parse_args(argv)
    if a.cmd == "ways":
        from tools.places.hands import write_rows
        pdir = ROOT / "newworld" / "places" / a.place
        ext_f = pdir / "spaces" / "exterior" / "refs.jsonl"
        ext_rows = [json.loads(line) for line in ext_f.read_text().splitlines() if line.strip()]
        n = 0
        for e in ext_rows:
            d = e.get("door") or {}
            if not (e.get("kit") and d.get("to_space") and d["to_space"] != "exterior"):
                continue
            f = pdir / "spaces" / d["to_space"] / "refs.jsonl"
            rows = [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
            ways(e, next(r for r in rows if r["id"] == d["to_ref"]))
            write_rows(f, rows)
            n += 1
        write_rows(ext_f, ext_rows)
        print(n, "door pairs given their ways through")
        return 0
    if a.cmd == "reserves":
        from tools.places.hands import write_rows
        roles = {}
        for spec in a.role:
            role, rest = spec.split("=", 1)
            kind, base = rest.split(":", 1)
            roles[role] = (kind, base)
        f = ROOT / "newworld" / "places" / a.place / "spaces" / a.space / "refs.jsonl"
        have = [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
        new = reserve_rows(a.room, a.place, a.space, roles)
        ids = {r["id"] for r in new}
        write_rows(f, [r for r in have if r["id"] not in ids] + new)
        bad, notes = seat_reserves(a.place, a.space)
        print(len(new), "reserve rows in", a.space, "seated on the surfaces under them")
        for b in notes:
            print("bigger than its reserve (look at it):", b)
        for b in bad:
            print("NOT SEATED:", b)
        return 1 if bad else 0
    if a.cmd == "room":
        from tools.places.hands import write_rows
        room_statics(a.room, a.namespace)
        for sub_ in ("meshes", "textures"):
            if (a.room / "Data" / sub_).is_dir():
                shutil.copytree(a.room / "Data" / sub_, DERIVED / f"argonia-{a.namespace}" / sub_, dirs_exist_ok=True)
        rows, outside = room_rows(a.room, a.place, a.space, a.door, a.namespace)
        pdir = ROOT / "newworld" / "places" / a.place
        sdir = pdir / "spaces" / a.space
        sdir.mkdir(parents=True, exist_ok=True)
        (sdir / "space.json").write_text(json.dumps({"copy_of": a.copy_of, "cut": {"empty": True}, "name": a.name,
                                                     "kit": {"room": json.loads((a.room / "room.json").read_text())["shell"]}},
                                                    indent=1) + "\n")
        write_rows(sdir / "refs.jsonl", rows)
        ext = pdir / "spaces" / "exterior" / "refs.jsonl"
        ext_rows = [json.loads(line) for line in ext.read_text().splitlines() if line.strip()]
        hit = [r for r in ext_rows if r["id"] == a.door]
        if not hit:
            raise SystemExit(f"{a.door}: not an exterior ref of {a.place}")
        hit[0]["door"] = {**(hit[0].get("door") or {}), **outside}
        ways(hit[0], next(r for r in rows if r["id"] == outside["to_ref"]))
        write_rows(sdir / "refs.jsonl", rows)
        write_rows(ext, ext_rows)
        print(len(rows), "room refs;", a.door, "->", outside["to_ref"])
        return 0
    if a.cmd == "statics":
        print(len(statics(a.draft, a.namespace)), "kit statics")
    elif a.cmd == "data":
        print(data(a.draft, a.namespace))
    elif a.cmd == "sections":
        for s, n in sorted(Counter(r["section"] for r in kit_refs(a.draft)).items()):
            print(n, s)
    else:
        from tools.places.hands import write_rows
        rows = place_rows(a.draft, a.place, a.sections, a.exclude, a.namespace)
        d = ROOT / "newworld" / "places" / a.place / "spaces" / "exterior"
        d.mkdir(parents=True, exist_ok=True)
        write_rows(d / "refs.jsonl", rows)
        print(len(rows), "refs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
