"""Precision for our creatures: which bones bite or claw, measured from each skeleton and race (owner, #132 item 1).

Precision (Ersh1, Nexus 72347) picks a creature's melee collisions by its race's body part data record and the
attack's event name (Precision_base.toml lines 38-39; PrecisionHandler.cpp GetAttackCollisionDefinition returns
false, and the game's own hit detection is used, when the event is not named). Its base file covers people, werewolf
and dragon bodies only (Precision_base.toml line 2), so our creatures' blocks live in our own toml, laid by the
`precision` row's `files` in mods/dependencies.json.

    python -m tools.newworld.precision measure [--esm W] [--audit A] [--placed DIR]
        -> newworld/sources/precision/measured.json: every placed hostile creature kind, its world-file race
           (body part data, attack events) and each skeleton's bones with their collision shapes
    python -m tools.newworld.precision write
        -> renders newworld/sources/precision/blocks.json (the hand choice of bones per attack) into the row's toml
    python -m tools.newworld.precision spots [--placed DIR]
        -> newworld/sources/precision/creature_spots.json: per block, the cells where its creatures stand (hostile
           first), from which the travel power's "Creatures" page takes the first with dry clear ground
           (tools/newworld/teleports.py CREATURES)
    python -m tools.newworld.precision check     every kind resolves to a block; every bone and event a block names
                                                 exists in each skeleton and race of its group (exit 1 on a fault)

`measure` needs the anim audit's report (`python -m tools.newworld.ecology.anim_audit --json A`), which resolves each
placed record to its race and skeleton on the New World card.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "newworld/sources/precision"
MEASURED = SRC / "measured.json"
BLOCKS = SRC / "blocks.json"
BOSSES = SRC / "bosses.json"
DEPS = REPO / "mods/dependencies.json"
TOML_PATH = "SKSE/Plugins/Precision/Precision_Argonia.toml"
WORLD = "ArgoniaNewWorld.esm"
HAVOK_SCALE = 69.99125


def _plugin_main() -> Path:
    return Path.home() / "skyrim-argonia/out/newworld/plugin"


def skeleton_bones(data: bytes) -> dict:
    """Each named node of a skeleton nif with its collision: {name: {"shape": type, "radius", "length"}} (shape
    None when the node has no collision)."""
    from tools.navmesh.nif import Nif, COLLISION_OBJECTS
    n = Nif(data)
    out = {}
    for i, t in enumerate(n.types):
        if not t.endswith("Node") or t == "BSFurnitureMarkerNode":
            continue
        o = n.offsets[i]
        si = n.i32(o)
        name = n.strings[si] if 0 <= si < len(n.strings) else None
        if not name:
            continue
        o += 4
        o += 4 + 4 * n.u32(o) + 4
        o += 4 if n.bsver > 26 else 2
        o += 52
        coll = n.i32(o)
        row = {"shape": None}
        if 0 <= coll < len(n.types) and n.types[coll] in COLLISION_OBJECTS:
            body = n.i32(n.offsets[coll] + 6)
            if 0 <= body < len(n.types) and n.types[body].startswith("bhkRigidBody"):
                s = n.i32(n.offsets[body])
                while 0 <= s < len(n.types) and n.types[s] in ("bhkTransformShape", "bhkConvexTransformShape",
                                                               "bhkMoppBvTreeShape"):
                    s = n.i32(n.offsets[s])
                st = n.types[s] if 0 <= s < len(n.types) else None
                row["shape"] = st
                if st == "bhkCapsuleShape":
                    so = n.offsets[s] + 16
                    a, r1 = n.f(so, 3), n.f(so + 12)
                    b = n.f(so + 16, 3)
                    row["radius"] = round(r1 * HAVOK_SCALE, 1)
                    row["length"] = round(math.dist(a, b) * HAVOK_SCALE, 1)
        out[name] = row
    return out


def placed_kinds(placed: Path) -> dict[str, dict]:
    """kind -> {"placed": n, "hostile": n, "srcs": {actor record src}} over the placed ecology's creatures."""
    out: dict[str, dict] = {}
    for f in sorted(glob.glob(str(placed / "cy*.jsonl"))):
        for ln in Path(f).read_text().splitlines():
            if not ln.strip():
                continue
            r = json.loads(ln)
            if r.get("people"):
                continue
            k = out.setdefault(r["kind"], {"hostile": 0, "placed": 0, "srcs": set()})
            k["placed"] += 1
            k["hostile"] += bool(r.get("hostile"))
            k["srcs"].add(r["actor"].rsplit("@", 1)[0])
    return out


def measure(esm: Path, audit: Path, placed: Path) -> dict:
    from tools.argonia_world.esm import Plugin
    from tools.places.assets.resolve import Resolver
    from tools.newworld.ecology.anim_audit import norm
    from tools.newworld.ecology.census import plugin_path
    aud = json.loads(audit.read_text())["kinds"]
    world = Plugin.read(esm, {"RACE"})
    races = {r.edid: r for r in world.records("RACE") if r.edid}
    R = Resolver()
    loaded: dict[str, dict] = {}
    kinds, race_rows, skel = {}, {}, {}
    for kind, pk in sorted(placed_kinds(placed).items()):
        rows = [s for s in aud.get(kind, {}).get("srcs", []) if s["src"] in pk["srcs"]]
        kr, srcs = set(), {}
        for s in rows:
            cp = (s.get("copy") or {}).get("edid")
            rec = races.get(cp) if cp else None
            if rec is None:                     # a race of the world's masters, used as it is
                cp = s["race"]["edid"]
                owner = s["race"]["key"].split(":", 1)[1]
                if owner not in loaded:
                    loaded[owner] = {r.edid: r for r in Plugin.read(plugin_path(owner), {"RACE"}).records("RACE")}
                rec = loaded[owner][cp]
            kr.add(cp)
            srcs[s["src"]] = cp
            if cp not in race_rows:
                race_rows[cp] = {
                    "bptd": rec.ref("GNAM"),
                    "events": sorted({d.split(b"\0", 1)[0].decode("cp1252") for sg, d in rec.subs if sg == "ATKE"}),
                    "skeletons": [],
                    "swing": swing_events(R, s),
                }
            # the skeleton the placed record's sex uses (the audit's; the world's copy keeps it, anim_audit checks)
            sk = s["skeleton"]
            if sk not in race_rows[cp]["skeletons"]:
                race_rows[cp]["skeletons"] = sorted(race_rows[cp]["skeletons"] + [sk])
            if sk not in skel:
                b = R.read(norm(sk))
                if b is None:
                    raise SystemExit(f"{kind}: skeleton {sk} not on the card")
                skel[sk] = skeleton_bones(b)
        kinds[kind] = {"hostile": pk["hostile"], "placed": pk["placed"], "races": sorted(kr),
                       "srcs": dict(sorted(srcs.items()))}
    return {"kinds": kinds, "races": race_rows, "skeletons": skel, "base": base_events()}


SPOTS = SRC / "creature_spots.json"
SPOT_CANDIDATES = 40


def spots(meas: dict, blocks: dict, placed: Path) -> dict:
    """Per block (its label and kinds), the cells its placed creatures stand in, hostile ones first, then by how
    many of the block's creatures the cell holds; each cell once."""
    regions = {json.loads(ln)["id"]: json.loads(ln)["name"] for ln in
               (REPO / "newworld/story/data/db/region.jsonl").read_text().splitlines() if ln.strip()}
    from tools.newworld import worldspaces as W
    isles = {r for i in json.loads(W.CONFIG.read_text()).get("isles", []) for r in i.get("regions", [])}
    src_block = {}                     # a placed record -> the block of its race (a kind may wear two races)
    for b in blocks["blocks"]:
        for kv in meas["kinds"].values():
            for src, rn in kv["srcs"].items():
                if meas["races"][rn]["bptd"] in b["bptd"] and meas["races"][rn]["events"]:
                    src_block[src] = b["id"]
    cells: dict[str, dict[tuple, dict]] = {b["id"]: {} for b in blocks["blocks"]}
    for f in sorted(glob.glob(str(placed / "cy*.jsonl"))):
        for ln in Path(f).read_text().splitlines():
            if not ln.strip():
                continue
            r = json.loads(ln)
            if r.get("people") or r.get("region") in isles:     # the isles are worldspaces of their own
                continue
            src = r["actor"].rsplit("@", 1)[0]
            for bid in [src_block[src]] if src in src_block else []:
                c = cells[bid].setdefault(tuple(r["cell"]), {"cell": list(r["cell"]), "kind": r["kind"],
                                                             "region": regions.get(r["region"], r["region"]),
                                                             "hostile": 0, "n": 0, "src": src})
                c["n"] += 1
                c["hostile"] += bool(r.get("hostile"))
    out = []
    for b in blocks["blocks"]:
        rows = sorted(cells[b["id"]].values(), key=lambda c: (-bool(c["hostile"]), -c["n"], c["cell"]))
        out.append({"id": b["id"], "label": b["label"], "name": "ANWCreature" + b["id"].title().replace("-", ""),
                    "candidates": rows[:SPOT_CANDIDATES]})
    return {"blocks": out}


SWING = ("weaponSwing", "preHitFrame", "CastOKStart", "CastOKStop")   # Precision_base.toml lines 11-12


def swing_events(R, row: dict) -> list[str]:
    """The swing events Precision can start a collision on that the race's behaviour files carry (the files the
    anim audit followed from the race's project)."""
    import re
    from tools.newworld.ecology.anim_audit import norm
    prj = row.get("project") or ""
    base = prj.replace("/", "\\").rsplit("\\", 1)[0]
    pat = re.compile(rb"\b(" + b"|".join(e.encode() for e in SWING) + rb")\b")
    found: set[str] = set()
    for h in row.get("project_refs") or {}:
        if h.lower().startswith("behaviors"):
            b = R.read(norm(f"{base}\\{h}"))
            if b:
                found |= {m.decode() for m in pat.findall(b)}
    return sorted(found)


BASE_TOML = Path.home() / ".argonia/stack/MO2/mods/precision/SKSE/Plugins/Precision/Precision_base.toml"


def base_events(path: Path = BASE_TOML) -> dict[str, list[str]]:
    """Body part data key -> the attack event names Precision's own base file defines for it."""
    import tomllib
    out: dict[str, set] = {}
    for d in tomllib.loads(path.read_text()).get("AttackDefinitions", []):
        for b in d["BodyPartDataFormIDs"]:
            k = f"{b['FormID']:06X}:{b['Plugin']}"
            out.setdefault(k, set()).update(e for a in d.get("Attacks", []) for e in a.get("EventNames", []))
    return {k: sorted(v) for k, v in out.items()}


# ---- the blocks and the toml ----

def _hexid(key: str) -> tuple[int, str]:
    fid, plugin = key.split(":", 1)
    return int(fid, 16), plugin


def render(blocks: dict) -> str:
    """The toml of every block of blocks.json, in Precision_base.toml's own layout."""
    out = [l for l in blocks.get("header", [])]
    for b in blocks["blocks"]:
        if not b["bptd"]:                        # a boss's own, waiting for the record that it will be named to
            continue
        out.append("")
        out += [f"# {ln}" for ln in b["about"]]
        out.append("[[AttackDefinitions]]")
        ids = ", ".join(f'{{ FormID = 0x{f:06X}, Plugin = "{p}" }}' for f, p in map(_hexid, b["bptd"]))
        out.append(f"    BodyPartDataFormIDs = [ {ids} ]")
        for a in b["attacks"]:
            out.append("    [[AttackDefinitions.Attacks]]")
            out.append("        EventNames = [" + ", ".join(f'"{e}"' for e in a["events"]) + "]")
            if a.get("swing"):
                out.append(f'        SwingEvent = "{a["swing"]}"')
            for c in a["collisions"]:
                out.append("        [[AttackDefinitions.Attacks.Collisions]]")
                out.append(f'            NodeName = "{c["node"]}"')
                for k in ("ID", "Length", "Scale", "RadiusMult", "LengthMult"):
                    if k in c:
                        out.append(f"            {k} = {c[k]}")
                for k in ("Rotation", "Translation"):
                    if k in c:
                        v = c[k]
                        out.append(f"            {k} = {{ x = {v[0]}, y = {v[1]}, z = {v[2]} }}")
    return "\n".join(out) + "\n"


SPECIAL_NODES = {"WEAPON", "SHIELD"}     # Precision's own names for the held weapon and shield (Precision_base.toml)


def misfit(block: str, c: dict, bone: dict | None, where: str) -> list[str]:
    """What is wrong with the bone a collision hangs on."""
    if c["node"] in SPECIAL_NODES:
        return []
    if bone is None:
        return [f"{block}: bone {c['node']!r} not in {where}"]
    if bone["shape"] != "bhkCapsuleShape" and "RadiusMult" not in c:
        return [f"{block}: bone {c['node']!r} of {where} has no capsule ({bone['shape']}) and the block sets no RadiusMult: a ball of 4.8 units"]
    return []


def boss_faults(meas: dict, blocks: dict) -> list[str]:
    """Each boss of bosses.json is measured, every one of its blows is in its block, in Precision's base file or said to be an area
    attack, and each bone of its block is its own."""
    bad, by_id = [], {b["id"]: b for b in blocks["blocks"]}
    rows = json.loads(BOSSES.read_text())["bosses"]
    for row in rows:
        m = meas.get("bosses", {}).get(row["id"])
        if m is None or m["actor"] != row["actor"]:
            bad.append(f"{row['id']}: not measured (precision_fit measure)")
            continue
        b = by_id.get(row["block"]) if "block" in row else next((b for b in blocks["blocks"] if m["bptd"] in b["bptd"]), None)
        if "block" in row and b is None:
            bad.append(f"{row['id']}: no block {row['block']}")
            continue
        named = {e for a in (b or {"attacks": []})["attacks"] for e in a["events"]} | set(row.get("area", [])) | (set() if "block" in row else set(meas["base"].get(m["bptd"], [])))
        gone = [e for e in m["events"] if e not in named]
        if gone:
            bad.append(f"{row['id']} ({m['race']}): blows in no block and not said to be over an area: {', '.join(gone)}")
        for a in (b or {"attacks": []})["attacks"]:
            if set(a["events"]) & set(m["events"]):
                for c in a["collisions"]:
                    bad += misfit(b["id"], c, meas["boss_skeletons"][m["skeleton"]].get(c["node"]), f"{m['skeleton']} ({row['id']})")
    own = {r["block"] for r in rows if "block" in r}
    return bad + [f"{b['id']}: a block that waits is no boss's" for b in blocks["blocks"] if not b["bptd"] and b["id"] not in own]


def faults(meas: dict, blocks: dict, toml_text: str | None = None) -> list[str]:
    """Every placed creature kind with melee attacks resolves to a block, or to Precision's own base file naming
    every one of its attacks (bar the base's own measured omissions, blocks.json "base_left_out"); every event a
    block names is an attack of one of its races and every attack of its races is named; every bone an attack names
    is in the skeleton of each race with that attack, with a capsule or a hand Radius and Length; the attack's swing
    event is in each such race's behaviour; the row's toml is blocks.json rendered."""
    import tomllib
    bad = []
    by_bptd: dict[str, dict] = {}
    for b in blocks["blocks"]:
        for k in b["bptd"]:
            if k in by_bptd:
                bad.append(f"{k}: two blocks")
            by_bptd[k] = b
    left_out = {k: set(v["events"]) for k, v in blocks.get("base_left_out", {}).items()}
    for kind, kv in sorted(meas["kinds"].items()):
        for rn in kv["races"]:
            race = meas["races"][rn]
            if not race["events"]:
                continue                                    # no melee attack: nothing to cover (hare, chicken)
            k = race["bptd"]
            named = set(meas["base"].get(k, [])) | left_out.get(k, set())
            if k in by_bptd:
                named |= {e for a in by_bptd[k]["attacks"] for e in a["events"]}
            gone = [e for e in race["events"] if e not in named]
            if gone:
                bad.append(f"{kind} ({rn}, body part data {k}): attacks in no block: {', '.join(gone)}")
    own = {r["block"]: r["id"] for r in json.loads(BOSSES.read_text())["bosses"] if "block" in r}
    for b in blocks["blocks"]:
        rs = {rn: r for rn, r in meas["races"].items() if r["bptd"] in b["bptd"]}
        evs = set().union(*(set(r["events"]) for r in rs.values())) if rs else set()
        evs |= set(meas.get("bosses", {}).get(own.get(b["id"]), {}).get("events", []))
        for a in b["attacks"]:
            swing = a.get("swing", "weaponSwing")
            for e in a["events"]:
                if e not in evs:
                    bad.append(f"{b['id']}: event {e} is no attack of its races")
            for rn, r in rs.items():
                if not set(a["events"]) & set(r["events"]):
                    continue
                if swing not in r["swing"]:
                    bad.append(f"{b['id']}: {rn}'s behaviour carries no {swing} event")
                for c in a["collisions"]:
                    for sk in r["skeletons"]:
                        bad += misfit(b["id"], c, meas["skeletons"][sk].get(c["node"]), f"{sk} ({rn})")
            if len(a["collisions"]) > 1 and not all("ID" in c for c in a["collisions"]):
                bad.append(f"{b['id']}: {a['events'][0]} has several shapes and one without an ID: each would strike by itself, so one blow lands twice")
            bad += [f"{b['id']}: {a['events'][0]}, {c['node']}: Radius never widens a shape (PrecisionHandler.cpp); write RadiusMult, by precision_fit" for c in a["collisions"] if "Radius" in c]
        if not b["bptd"] and not b.get("waits"):
            bad.append(f"{b['id']}: names no body part data and doesn't say what it waits for")
    bad += boss_faults(meas, blocks)
    if toml_text is not None:
        if toml_text != render(blocks):
            bad.append(f"the precision row's {TOML_PATH} is not blocks.json rendered (run `write`)")
        tomllib.loads(toml_text)
    return bad


def row_toml() -> str | None:
    row = next(m for m in json.loads(DEPS.read_text())["mods"] if m["id"] == "precision")
    return next((f["text"] for f in row.get("files", []) if f["path"] == TOML_PATH), None)


def write(blocks: dict) -> None:
    text = DEPS.read_text()
    doc = json.loads(text)
    row = next(m for m in doc["mods"] if m["id"] == "precision")
    f = next(f for f in row["files"] if f["path"] == TOML_PATH)
    new = render(blocks)
    old = json.dumps(f["text"], ensure_ascii=False)
    if f["text"] == new:
        return
    assert text.count(old) == 1, "the toml's text is not found once in dependencies.json"
    DEPS.write_text(text.replace(old, json.dumps(new, ensure_ascii=False)))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("measure", "write", "check", "spots"))
    pl = _plugin_main()
    ap.add_argument("--esm", type=Path, default=pl / "ArgoniaNewWorld.esm")
    ap.add_argument("--audit", type=Path)
    ap.add_argument("--placed", type=Path, default=pl / "ecology")
    a = ap.parse_args(argv)
    if a.cmd == "measure":
        if not a.audit:
            ap.error("measure needs --audit (the anim audit's --json report)")
        m = measure(a.esm, a.audit, a.placed)
        old = json.loads(MEASURED.read_text())
        m |= {k: old[k] for k in ("bosses", "boss_skeletons") if k in old}     # precision_fit's, by name
        SRC.mkdir(parents=True, exist_ok=True)
        MEASURED.write_text(json.dumps(m, indent=1, sort_keys=True) + "\n")
        print(f"measured: {len(m['kinds'])} kinds, {len(m['races'])} races, {len(m['skeletons'])} skeletons")
        return 0
    blocks = json.loads(BLOCKS.read_text())
    if a.cmd == "spots":
        doc = spots(json.loads(MEASURED.read_text()), blocks, a.placed)
        SPOTS.write_text(json.dumps(doc, indent=1) + "\n")
        bare = [b["id"] for b in doc["blocks"] if not b["candidates"]]
        print(f"spots: {len(doc['blocks'])} blocks" + (f"; none placed: {', '.join(bare)}" if bare else ""))
        return 1 if bare else 0
    if a.cmd == "write":
        write(blocks)
    bad = faults(json.loads(MEASURED.read_text()), blocks, row_toml())
    for f in bad:
        print("FAIL", f)
    print(f"precision: {len(blocks['blocks'])} blocks, {len(bad)} faults")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
