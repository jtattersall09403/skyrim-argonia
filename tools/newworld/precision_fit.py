"""How well the shapes that Precision hits with sit on a creature's own flesh, from its files.

Precision 2.0.6 hangs a capsule on a bone for each blow that a block describes. Its size is worked out here exactly as the
mod does it (PrecisionHandler.cpp GetNodeAttackDimensions, AttackCollision.cpp Add and CreateCollision):

  radius = the bone's own capsule's (4.8 units where it has none) x Scale x RadiusMult x the actor's scale
  far end = the bone capsule's first point x Scale x LengthMult x fWeaponLengthMult (1.2) x Length / (2 x its radius)
  near end = the bone capsule's second point, neither stretched nor shrunk but by the actor's scale

So `Radius` in the toml never makes a shape wider: it only divides `Length`. A wanted width is written as RadiusMult, which
is what `wanted` does. The flesh is every point of the creature's worn models that the bone carries more than any other bone
does (tools/dungeon_measure/skinsize --bones), at rest.

    python -m tools.newworld.precision_fit show <boss id>|<plugin:actor id>      each shape beside the flesh of its bone
    python -m tools.newworld.precision_fit measure                                 every boss of bosses.json, into measured.json
    python -m tools.newworld.precision_fit bones <boss id>|<plugin:actor id>     each bone: where it is, its capsule, its flesh
"""
from __future__ import annotations

import json
import math
import struct
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np

from tools.newworld import precision

SKINSIZE = Path.home() / ".argonia/bin/skinsize"
HAND = (np.array([0.002939, 0.003175, 0.054681]), np.array([0.001875, 0.003175, 0.054681]), 0.068565)   # AttackCollision.cpp Add: a bone with no capsule
LENGTH_MULT = 1.2                                                                     # fWeaponLengthMult, MCM/Config/Precision/settings.ini
BOSSES = precision.BOSSES


def zs(b: bytes | None) -> str:
    return (b or b"").split(b"\0", 1)[0].decode("cp1252")


@lru_cache(maxsize=None)
def plugin(path: Path):
    from tools.argonia_world.esm import Plugin
    return Plugin.read(path, {"RACE", "NPC_", "ARMO", "ARMA"})


def where(name: str) -> Path:
    """The file of a plugin we hold; the hydra's, which is never active, is unpacked by `stack.py fetch` and named by its boss row."""
    from tools.newworld.ecology.census import plugin_path
    return plugin_path(name)


def read(key: str, file: Path | None = None) -> dict:
    """One actor: its race (body part data, blows, reach, harm), skeleton, worn models and scale. `key` is `XXXXXX:Plugin`."""
    from tools.dungeon_measure import beasts
    fid, name = precision._hexid(key)
    P = plugin(file or where(name))

    def gid(f):
        m = [*P.masters, P.name]
        return f"{f & 0xFFFFFF:06X}:{m[min(f >> 24, len(P.masters))]}"

    def get(k, sig):
        f, n = precision._hexid(k)
        Q = P if n.lower() == P.name.lower() else plugin(where(n))
        r = next((r for r in Q.records(sig) if r.formid & 0xFFFFFF == f and (r.formid >> 24 >= len(Q.masters) or Q is not P)), None)
        if r is None:
            raise SystemExit(f"{k}: no {sig}")
        return Q, r
    n = next((r for r in P.records("NPC_") if r.formid & 0xFFFFFF == fid and r.formid >> 24 >= len(P.masters)), None)
    if n is None:
        raise SystemExit(f"{key}: no such actor in {P.name}")
    rk = gid(struct.unpack("<I", n.sub("RNAM"))[0])
    Q, race = get(rk, "RACE")

    def gq(f, Q=Q):
        m = [*Q.masters, Q.name]
        return f"{f & 0xFFFFFF:06X}:{m[min(f >> 24, len(Q.masters))]}"
    skin = gid(struct.unpack("<I", n.sub("WNAM"))[0]) if n.sub("WNAM") else gq(struct.unpack("<I", race.sub("WNAM"))[0])
    S, armour = get(skin, "ARMO")
    worn = []
    as_race = {rk} | ({gq(struct.unpack("<I", race.sub("RNAM"))[0])} if race.sub("RNAM") and len(race.sub("RNAM")) == 4 else set())
    for s, d in armour.subs:
        if s == "MODL" and len(d) == 4:
            f = struct.unpack("<I", d)[0]
            k = f"{f & 0xFFFFFF:06X}:{[*S.masters, S.name][min(f >> 24, len(S.masters))]}"
            T, arma = get(k, "ARMA")
            whose = {f"{struct.unpack('<I', x)[0] & 0xFFFFFF:06X}:{[*T.masters, T.name][min(struct.unpack('<I', x)[0] >> 24, len(T.masters))]}" for g, x in arma.subs if g in ("RNAM", "MODL") and len(x) == 4}
            if arma.sub("MOD2"):
                worn.append((zs(arma.sub("MOD2")), bool(whose & as_race)))
    models = [m for m, mine in worn if mine] or [m for m, _ in worn]
    acbs, dnam, nam6 = n.sub("ACBS"), n.sub("DNAM") or b"", n.sub("NAM6")
    lvl = struct.unpack_from("<h", acbs, 8)[0]
    b = beasts.body(race)
    female = bool(struct.unpack_from("<I", acbs)[0] & 1)
    tall = struct.unpack_from("<2f", race.sub("DATA"), 16)[1 if female else 0]
    bones = [zs(d) for s, d in race.subs if s == "ANAM"]
    graph = next((zs(d) for s, d in reversed(race.subs) if s == "MODL" and zs(d).lower().endswith(".hkx")), "")
    return {"actor": zs(n.sub("EDID")), "race": zs(race.sub("EDID")), "race_key": rk, "bptd": race.ref("GNAM"), "events": sorted(a["event"] for a in beasts.attacks(race)), "blows": beasts.attacks(race),
            "skeleton": bones[1 if female and len(bones) > 1 else 0], "models": models, "project": graph, "scale": round(tall * (struct.unpack("<f", nam6)[0] if nam6 else 1.0), 3),
            "reach": round(b["reach_m"] * 70), "unarmed": b["unarmed"], "level": f"{lvl / 1000:g} x the player's" if struct.unpack_from("<I", acbs)[0] & 0x80 else lvl,
            "health": struct.unpack_from("<H", dnam, 36)[0] if len(dnam) >= 38 else 0}


def capsules(data: bytes) -> dict[str, tuple]:
    """bone -> (first point, second point, radius) of its capsule, in Havok's units and the bone's own space."""
    from tools.navmesh.nif import COLLISION_OBJECTS, Nif
    n, out = Nif(data), {}
    for i, t in enumerate(n.types):
        if not t.endswith("Node") or t == "BSFurnitureMarkerNode":
            continue
        o = n.offsets[i]
        si = n.i32(o)
        name = n.strings[si] if 0 <= si < len(n.strings) else None
        o += 8 + 4 * n.u32(o + 4) + 4
        o += (4 if n.bsver > 26 else 2) + 52
        c = n.i32(o)
        if not name or not (0 <= c < len(n.types) and n.types[c] in COLLISION_OBJECTS):
            continue
        body = n.i32(n.offsets[c] + 6)
        if not (0 <= body < len(n.types) and n.types[body].startswith("bhkRigidBody")):
            continue
        s = n.i32(n.offsets[body])
        if 0 <= s < len(n.types) and n.types[s] == "bhkCapsuleShape":       # the mod looks at the body's own shape alone
            so = n.offsets[s] + 16
            out[name] = (np.array(n.f(so, 3)), np.array(n.f(so + 16, 3)), n.f(n.offsets[s] + 4))
    return out


def rest(who: dict) -> dict:
    """bone -> {at, turn (3 x 3), scale, flesh (points)} at rest, unscaled by the actor."""
    from tools.places.assets import resolve
    R = resolve.Resolver()
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for i, m in enumerate([who["skeleton"], *who["models"]]):
            b = R.read(resolve.norm(m, "meshes"))
            if b is None:
                raise SystemExit(f"{m}: not held")
            p = Path(d) / f"{i}.nif"
            p.write_bytes(b)
            paths.append(str(p))
        caps = capsules(Path(paths[0]).read_bytes())
        r = subprocess.run([str(SKINSIZE), "--bones", *paths], capture_output=True, text=True, timeout=300)
    if r.returncode:
        raise SystemExit(f"{who['actor']}: {r.stderr.strip()}")
    return {k: {"at": np.array(v["at"]), "turn": np.array(v["turn"]).reshape(3, 3), "scale": v["scale"], "flesh": np.array(v["flesh"]).reshape(-1, 3), "capsule": caps.get(k)} for k, v in json.loads(r.stdout).items()}


def euler(x: float, y: float, z: float) -> np.ndarray:
    """NiMatrix3::SetEulerAnglesXYZ, in degrees."""
    sx, sy, sz = (math.sin(math.radians(v)) for v in (x, y, z))
    cx, cy, cz = (math.cos(math.radians(v)) for v in (x, y, z))
    return np.array([[cy * cz, cy * sz, -sy], [sx * sy * cz - cx * sz, sx * sy * sz + cx * cz, sx * cy], [cx * sy * cz + sx * sz, cx * sy * sz - sx * cz, cx * cy]])


def shape(bone: dict, c: dict, scale: float) -> tuple[np.ndarray, np.ndarray, float]:
    """(far end, near end, radius) of a block's collision as Precision makes it, in game units round the actor at rest and at its scale."""
    a, b, r0 = bone["capsule"] or HAND
    s = c.get("Scale", 1.0)
    width = r0
    k = s * c.get("LengthMult", 1.0) * LENGTH_MULT * ((c["Length"] / precision.HAVOK_SCALE) / (2 * width) if "Length" in c else 1.0)
    turn = euler(*c.get("Rotation", (0, 0, 0)))
    move = np.array(c.get("Translation", (0, 0, 0)), float)

    def out(p):                                                 # the shape keeps its size whatever the bone's own scale is; where it hangs does not
        return (bone["at"] + bone["turn"] @ (move * bone["scale"])) * scale + bone["turn"] @ (turn @ (p * precision.HAVOK_SCALE)) * scale
    return out(a * k), out(b), r0 * precision.HAVOK_SCALE * s * c.get("RadiusMult", 1.0) * scale


def away(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """How far each point is from the line between two."""
    d = b - a
    t = np.clip((p - a) @ d / max(d @ d, 1e-9), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * d, axis=1)


def lay(capsule: tuple | None, near: np.ndarray, far: np.ndarray, r: float, scale: float = 1.0) -> dict:
    """The toml's values for a shape as wide as r from one point to another (the same point twice: a ball), both in the bone's own space, in
    game units at the actor's scale 1."""
    a, b, r0 = capsule or HAND
    a, b = a * precision.HAVOK_SCALE, b * precision.HAVOK_SCALE
    out = {}
    L = float(np.linalg.norm(far - near))
    turn = np.eye(3)
    if L > 0.05:                                                        # the far end is the first point stretched by k: |a k - b| = L
        A, B, C = a @ a, -2 * a @ b, b @ b - L * L
        k = (-B + math.sqrt(max(B * B - 4 * A * C, 0.0))) / (2 * A)
        turn = _turn(a * k - b, far - near)
        out = {"Rotation": [round(x, 1) for x in _angles(turn)], "LengthMult": round(k / LENGTH_MULT, 2)}
        hang = near - turn @ b
    else:                                                               # a ball: the bone's own line as short as it goes, its middle at the point
        k = max(float(a @ b) / max(float(a @ a), 1e-9), 0.05)
        out = {"LengthMult": round(k / LENGTH_MULT, 2)} if capsule else {}
        hang = near - (a * k + b) / 2
    return {**out, "Translation": [round(float(x), 1) for x in hang / scale], "RadiusMult": round(r / (r0 * precision.HAVOK_SCALE), 2)}


def wanted(bone: dict, flesh: np.ndarray, grow: float = 1.0, wide: float = 0.9) -> dict:
    """The toml's values for one shape that lies along this flesh (points at rest, unscaled): the flesh's own long line, as wide as `wide` of its points lie from it."""
    mid = flesh.mean(0)
    line = np.linalg.svd(flesh - mid, full_matrices=False)[2][0]
    along = (flesh - mid) @ line
    r = float(np.quantile(np.linalg.norm(flesh - mid - along[:, None] * line, axis=1), wide)) * grow
    lo, hi = along.min() + r, along.max() - r
    if hi < lo:
        lo = hi = (lo + hi) / 2
    back = bone["turn"].T
    return lay(bone["capsule"], back @ (mid + lo * line - bone["at"]), back @ (mid + hi * line - bone["at"]), r, bone["scale"])


def _turn(v: np.ndarray, w: np.ndarray) -> np.ndarray:
    """The least turn that lays v along w."""
    if np.linalg.norm(v) < 1e-6 or np.linalg.norm(w) < 1e-6:
        return np.eye(3)
    v, w = v / np.linalg.norm(v), w / np.linalg.norm(w)
    x, c = np.cross(v, w), float(v @ w)
    if c < -0.999999:
        o = np.cross(v, [1, 0, 0] if abs(v[0]) < 0.9 else [0, 1, 0])
        o /= np.linalg.norm(o)
        return 2 * np.outer(o, o) - np.eye(3)
    K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def _angles(m: np.ndarray) -> tuple[float, float, float]:
    y = math.asin(max(-1.0, min(1.0, -m[0, 2])))
    return math.degrees(math.atan2(m[1, 2], m[2, 2])), math.degrees(y), math.degrees(math.atan2(m[0, 1], m[0, 0]))


def block_of(who: dict, blocks: dict, own: str | None = None) -> dict | None:
    """Its own block, its body part data's, or Precision's own."""
    b = next((b for b in blocks["blocks"] if b["id"] == own or not own and who["bptd"] in b["bptd"]), None)
    return b or next((b for b in base() if who["bptd"] in b["bptd"]), None)


def base() -> list[dict]:
    """Precision_base.toml's definitions in the form of our blocks."""
    import tomllib
    out = []
    for d in tomllib.loads(precision.BASE_TOML.read_text()).get("AttackDefinitions", []):
        at = [{"events": a.get("EventNames", []), "collisions": [{("node" if k == "NodeName" else k): (tuple(v[x] for x in "xyz") if isinstance(v, dict) else v) for k, v in c.items()} for c in a["Collisions"]]} for a in d.get("Attacks", [])]
        out.append({"id": "base", "bptd": [f"{f['FormID']:06X}:{f['Plugin']}" for f in d["BodyPartDataFormIDs"]], "attacks": at})
    return out


def named(arg: str) -> tuple[dict, dict]:
    """(the boss row, its body): by the row's id, or any actor by its key."""
    row = next((b for b in json.loads(BOSSES.read_text())["bosses"] if b["id"] == arg), None) if BOSSES.exists() else None
    row = row or {"id": arg, "actor": arg}
    return row, read(row["actor"], archive(row))


def archive(row: dict) -> Path | None:
    """A plugin that only its own archive holds (the hydra's), taken out of it into a folder of the machine's cache."""
    if "archive" not in row:
        return None
    out = Path.home() / ".argonia/cache/precision" / row["archive"]["file"]
    if not out.exists():
        mods = list((Path.home() / ".argonia/mods").glob(row["archive"]["name"]))
        if not mods:
            raise SystemExit(f"{row['archive']['name']}: fetch it first (infra/gpu-box/stack.py fetch --only {row['archive']['mod']})")
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["7z", "e", "-y", f"-o{out.parent}", str(mods[0]), "-r", out.name], check=True, capture_output=True)
    return out


def measure() -> tuple[dict, dict]:
    """Each boss of bosses.json by its name, with its race and its blows; and their skeletons, each bone with its shape."""
    from tools.places.assets import resolve
    R, out, skel = resolve.default(), {}, {}
    for row in json.loads(BOSSES.read_text())["bosses"]:
        w = named(row["id"])[1]
        if w["skeleton"] not in skel:
            skel[w["skeleton"]] = precision.skeleton_bones(R.read(resolve.norm(w["skeleton"], "meshes")))
        out[row["id"]] = {"actor": row["actor"], "race": w["race"], "bptd": w["bptd"], "events": w["events"], "scale": w["scale"], "reach": w["reach"], "skeleton": w["skeleton"]}
    return out, skel


def main(argv: list[str]) -> int:
    if argv == ["measure"]:
        doc = json.loads(precision.MEASURED.read_text())
        doc["bosses"], doc["boss_skeletons"] = measure()
        precision.MEASURED.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
        print(f"measured: {len(doc['bosses'])} bosses")
        return 0
    if len(argv) < 2 or argv[0] not in ("show", "bones"):
        print(__doc__)
        return 2
    row, who = named(argv[1])
    b = rest(who)
    s = row.get("scale", who["scale"])
    print(f"{who['actor']} ({who['race']}, {who['bptd']}), scale {s}, reach {who['reach']}, harm {who['unarmed']}, level {who['level']}, health {who['health']}, {who['skeleton']}")
    every = np.vstack([x["flesh"] for x in b.values() if len(x["flesh"])]) * s
    print(f"the whole body at rest: {every.min(0).round()} to {every.max(0).round()}")
    if argv[0] == "bones":
        for k, x in sorted(b.items()):
            if len(x["flesh"]) >= 20 or x["capsule"]:
                f = x["flesh"] * s
                c = x["capsule"]
                print(f"{k:34} at {(x['at'] * s).round()} x{x['scale']:.2f} {'capsule r%.1f' % (c[2] * precision.HAVOK_SCALE) if c else 'none':14} {len(f):5} {f.min(0).round() if len(f) else ''} {f.max(0).round() if len(f) else ''}")
        return 0
    bl = block_of(who, json.loads(precision.BLOCKS.read_text()), row.get("block"))
    if not bl:
        print("no block")
        return 1
    for a in bl["attacks"]:
        print(" ", " ".join(e for e in a["events"] if e in who["events"]) or "(none of its blows)")
        for c in a["collisions"]:
            x = b.get(c["node"])
            if x is None:
                print(f"    {c['node']}: not in its skeleton")
                continue
            far, near, r = shape(x, c, s)
            f = x["flesh"] * s
            hit = f"{100 * float((away(f, far, near) <= r + 2).mean()):.0f}% of its flesh inside, flesh to y {f[:, 1].max():.0f}" if len(f) else "no flesh of its own"
            print(f"    {c['node']:30} {far.round()} to {near.round()} r{r:.0f}, front y {max(far[1], near[1]) + r:.0f}; {hit}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
