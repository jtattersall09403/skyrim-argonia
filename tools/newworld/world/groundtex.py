"""The ground's texture sets and the grass rule on roads (newworld/sources/ground_textures.json), the Python half of
tools/ArgoniaPlugin/GroundTextures.cs, and their check.

The engine grows a quadrant's base texture's grass over the whole quadrant, and an alpha layer's grass only where the
layer weighs enough. Bethesda's road quadrants (Skyrim.esm, Tamriel, 650 cells) sit on a grassless base in 72 % of
cases, the grassy ground as alpha layers at full weight off the road and next to none on it (p99 0.083 on vertices the
road holds to 0.9). So in a quadrant a road reaches, the base is a grassless texture of the road, and the grassy
ground is an alpha layer of exactly the weight it shows: the picture is the same and the grass stands to the verge.

    python -m tools.newworld.world.groundtex [--esm PATH] [--places PATH]    # the check (exit 1 on a fault)
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SOURCES = REPO / "newworld/sources/ground_textures.json"
MATERIALS = REPO / "out/newworld/plugin/tex/materials.json"
ESM = REPO / "out/newworld/plugin/ArgoniaNewWorld.esm"
PLACES = REPO / "out/places/plugin/ArgoniaNWPlaces.esp"
PREFIX = "ANW_Ground_"


def rule() -> dict:
    return json.loads(SOURCES.read_text())["road_grass"]


def material_roles(path: Path = MATERIALS) -> tuple[set[str], set[str]]:
    """-> (grassy edids, road edids) of the world's ground land textures."""
    rows = json.loads(path.read_text())
    return ({PREFIX + m["id"] for m in rows if m["grass"]}, {PREFIX + m["id"] for m in rows if m["road"]})


def choose_base(order: list[int], keys: list[str], weights, grassy: set[str], road: set[str], extra_road=()) -> list[int]:
    """A quadrant's layer order (base first; heaviest first by default) -> the same order with a grassless base where a
    road reaches the quadrant (a road texture weighing road_quadrant_opacity somewhere) and the base is grassy. The
    base is then the heaviest grassless road texture kept there (else the heaviest grassless one); every other texture
    keeps its own weight as an alpha layer (the engine adds them), so the picture does not change.
    weights: [289, len(keys)] vertex weights."""
    r = rule()
    roadish = set(road) | set(extra_road)
    if not order or keys[order[0]] not in grassy:
        return order
    if not any(keys[i] in roadish and float(weights[:, i].max()) >= r["road_quadrant_opacity"] for i in order):
        return order
    free = [i for i in order if keys[i] not in grassy]
    if not free:
        return order
    pick = next((i for i in free if keys[i] in roadish), free[0])
    return [pick] + [i for i in order if i != pick]


def quadrant_faults(base: str, layers: list[tuple[str, dict]], grassy: set[str], road: set[str]) -> list[str]:
    """One written quadrant (base edid, [(edid, {position: opacity})]) -> its faults: an alpha layer with no opacity
    anywhere (xLODGen bakes it over the whole quadrant: a hard square in the far terrain and on the map), and the
    road grass rule."""
    r = rule()
    empty = [f"an alpha layer {e} with no opacity (a hard square in the far terrain)" for e, a in layers if max(a.values(), default=0) <= 0]
    return empty + _road_faults(base, layers, grassy, road, r)


def _road_faults(base, layers, grassy, road, r) -> list[str]:
    if not any(e in road and max(a.values(), default=0) >= r["road_quadrant_opacity"] for e, a in layers):
        if base not in road:
            return []
    out = []
    if base in grassy:
        out.append("a road quadrant on a grassy base")
    over = 0
    for p in range(289):
        s = sum(a.get(p, 0.0) for _, a in layers)
        rw = sum(a.get(p, 0.0) for e, a in layers if e in road) + (max(0.0, 1 - s) if base in road else 0.0)
        gw = sum(a.get(p, 0.0) for e, a in layers if e in grassy)
        if rw >= r["road_vertex_opacity"] and gw > r["grass_on_road_max"] + 1e-6:
            over += 1
    if over:
        out.append(f"{over} road vertices under grassy weight over {r['grass_on_road_max']}")
    return out


def _subs(body: bytes):
    out, i, big = [], 0, None
    while i + 6 <= len(body):
        s = body[i:i + 4].decode("ascii", "replace")
        n = struct.unpack_from("<H", body, i + 4)[0]
        if s == "XXXX":
            big = struct.unpack_from("<I", body, i + 6)[0]
            i += 6 + n
            continue
        if big is not None:
            n, big = big, None
        out.append((s, body[i + 6:i + 6 + n]))
        i += 6 + n
    return out


def scan(path: Path, on_land=None):
    """-> (ltex {formkey: (edid, grass count, txst fk)}, txst {fk: (diffuse, normal)}) read straight from the plugin's
    bytes in one pass; each LAND's quadrants {q: {base, layers: [[ltex, {position: opacity}]]}} go to on_land(form id,
    quadrants, ltex) as they are read (a plugin's LTEX come before its world), so no land is kept."""
    import zlib
    data = path.read_bytes()
    hs = struct.unpack_from("<I", data, 4)[0]
    masters = [d.split(b"\0")[0].decode() for s, d in _subs(data[24:24 + hs]) if s == "MAST"]

    def fk(v):
        i = v >> 24
        return f"{v & 0xFFFFFF:06X}:{masters[i] if i < len(masters) else path.name}"
    ltex, txst = {}, {}
    off, end = 24 + hs, len(data)
    stack = [end]
    while off < end:
        while stack and off >= stack[-1]:
            stack.pop()
        sig = data[off:off + 4]
        size = struct.unpack_from("<I", data, off + 4)[0]
        if sig == b"GRUP":
            gt = struct.unpack_from("<i", data, off + 12)[0]
            if gt == 0 and data[off + 8:off + 12] not in (b"LTEX", b"TXST", b"WRLD"):
                off += size
                continue
            off += 24
            continue
        if sig in (b"LTEX", b"TXST", b"LAND"):
            flags, fid = struct.unpack_from("<II", data, off + 8)
            body = data[off + 24:off + 24 + size]
            if flags & 0x40000:
                body = zlib.decompress(body[4:])
            ss = _subs(body)
            d = dict(ss)
            if sig == b"LTEX":
                ltex[fk(fid)] = (d.get("EDID", b"").split(b"\0")[0].decode(), sum(1 for a, _ in ss if a == "GNAM"),
                                 fk(struct.unpack("<I", d["TNAM"])[0]) if "TNAM" in d else None)
            elif sig == b"TXST":
                txst[fk(fid)] = tuple(d[k].split(b"\0")[0].decode() if k in d else "" for k in ("TX00", "TX01"))
            else:
                quads: dict[int, dict] = {}
                for a, b in ss:
                    if a == "BTXT":
                        quads.setdefault(b[4], {"layers": []})["base"] = fk(struct.unpack_from("<I", b)[0])
                    elif a == "ATXT":
                        quads.setdefault(b[4], {"layers": []})["layers"].append([fk(struct.unpack_from("<I", b)[0]), {}])
                        cur = (b[4])
                    elif a == "VTXT":
                        quads[cur]["layers"][-1][1] = {struct.unpack_from("<H", b, i)[0]: struct.unpack_from("<f", b, i + 4)[0]
                                                      for i in range(0, len(b), 8)}
                if on_land:
                    on_land(fid, quads, ltex)
        off += 24 + size
    return ltex, txst


def check(esm: Path = ESM, places: Path | None = PLACES, resolve: bool = True) -> list[str]:
    """Faults: a ground texture set with no normal map (or one the game cannot find), a road quadrant on a grassy
    base or with grass on its road line, in the world file and in the places plugin's own land."""
    faults = []
    road_ids = _road_ids()
    stats = {}

    def land_check(name, base_lt):
        st = stats.setdefault(name, {"n": 0, "bad": 0})

        def on(fid, quads, own):
            if "grassy" not in st:
                lt = dict(base_lt or {}, **own)
                st["grassy"] = {k for k, (e, g, _) in lt.items() if g > 0}
                st["road"] = {k for k, (e, g, _) in lt.items() if e.startswith(PREFIX) and e[len(PREFIX):].split("~")[0] in road_ids}
            for q, Q in quads.items():
                st["n"] += 1
                f = quadrant_faults(Q.get("base"), [(e, a) for e, a in Q["layers"]], st["grassy"], st["road"])
                if f:
                    st["bad"] += 1
                    if st["bad"] <= 8:
                        faults.append(f"{name}: land {fid:08X} quadrant {q}: {'; '.join(f)}")
        return on
    lt, ts = scan(esm, land_check("world", None))
    all_ts = dict(ts)
    if places and places.exists():
        _, pts = scan(places, land_check("places", lt))
        all_ts.update(pts)
    R = norm = None
    if resolve:
        from tools.places.assets.resolve import default, norm
        R = default()
    for k, (edid, _, t) in sorted(lt.items()):
        if not edid.startswith(PREFIX) or t not in all_ts:
            continue
        diffuse, normal = all_ts[t]
        if not normal or normal.lower() == diffuse.lower() or not normal.lower().removesuffix(".dds").endswith("_n"):
            faults.append(f"{edid}: its texture set names no normal map ({normal or 'none'})")
        elif R is not None and R.read(norm(normal, "textures")) is None:
            faults.append(f"{edid}: its normal map {normal} is not in the game")
    for name, st in stats.items():
        if st["bad"] > 8:
            faults.append(f"{name}: {st['bad']} quadrants in all break the road grass rule or carry an empty alpha layer (of {st['n']})")
        print(f"groundtex {name}: {st['n']} quadrants, {st['bad']} break the road grass rule or carry an empty alpha layer")
    return faults


def empty_layers(path: Path) -> list[str]:
    """Every quadrant of one plugin's own LAND that carries an alpha layer with no opacity (the places plugin's check
    after its write; the world file's is check())."""
    out = []

    def on(fid, quads, own):
        for q, Q in quads.items():
            out.extend(f"land {fid:08X} quadrant {q}: alpha layer {e} has no opacity" for e, a in Q["layers"] if max(a.values(), default=0) <= 0)
    scan(path, on)
    return out


def _road_ids() -> set[str]:
    from tools.newworld.world import roadpaint as rp
    return set(rp.ROAD_MATERIALS)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--esm", type=Path, default=ESM)
    ap.add_argument("--places", type=Path, default=PLACES)
    ap.add_argument("--no-places", action="store_true")
    a = ap.parse_args(argv)
    faults = check(a.esm, None if a.no_places else a.places)
    for f in faults:
        print("FAIL", f)
    print("groundtex:", "PASS" if not faults else f"FAIL ({len(faults)})")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
