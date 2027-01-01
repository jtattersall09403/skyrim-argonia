"""Every water piece we hold, the game's own and our mods', with the sizes a builder fits a lip, a basin or a channel to.

    python -m tools.water.held              writes docs/research/skyrim/water-held.jsonl

Sizes are the model's own at scale 1, from its triangles. `lip` and `foot` are the biggest moving sheet's outline near its
top and its foot: [height, left, right, back, front]. `scaled` is what the plugins that place it scale it by."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from tools.argonia_world import esm
from tools.water.anatomy import anatomy
from tools.water.census import DATA, key
from tools.water.models import DOC, WATER, the_games
from tools.water.tables import World

MODS = Path.home() / ".argonia" / "stack" / "MO2" / "mods"
NOT_WATER = re.compile(r"magic|spell|actors|monsters|weapons|blacksmith|explosion|workingexamples|apoc|elemental|witchlight|azura|alduin|beam_|triumvirate|odin\\|deathfx|icewraith|dirtmound", re.I)
KINDS = [("water sheet, swum in or stood in", r"water\\water\d|waterpuddle|darkdungeoncavewater|apocontrolring|apofake|treecircle|waterpool|millpond|warrens|barrelwater|rainwaterbarrel|basinblood|streamexit|dwaspwater|watermesh"),
         ("mist and wet air", r"mist|smoke|volumemist|rainand"), ("steam", r"steam"), ("drips and leaks", r"drip|leak|floorsplash"),
         ("jet or spout", r"jet|scoop|pour|fountain"), ("skirt of spray at a fall's foot", r"skirt"),
         ("churn and splash", r"churn|splash"), ("rapids and foam", r"rapid"), ("ocean wave", r"wave"),
         ("falling sheet", r"waterfall|bg1way|cascade"), ("stream or river surface", r"creek|stream|river|channel"), ("thick or coloured liquid", r"goo|ichor|blood|lava|mineralpool|cocoon|tentacle|apohead|apomouth"),
         ("vessel holding water", r"trough|barrel|bowl|wash")]


def kind(path: str) -> str:
    n = path.rsplit("\\", 1)[-1]
    if "dripanim" in n or "blackreachlargedrip" in n:
        return "drips and leaks"
    for k, r in KINDS:
        if re.search(r, "water\\" + n if "\\water\\" in "\\" + path and n.startswith("water") else n):
            return k
    return "a built thing with water in it"


def plugin(path: Path) -> dict:
    """One mod plugin's planes of water, its water types, and how it scales whatever model it places."""
    p = esm.Plugin.stream(path)
    acti, watr, scale, model = [], [], defaultdict(list), {}
    for r in p.records():
        if r.sig == "WATR":
            d = r.sub("DNAM") or b""
            watr.append({"id": r.key, "edid": r.edid, "colours": colours(d.hex()), "opacity": (r.sub("ANAM") or b"\0")[0]})
        elif r.sig in ("ACTI", "MSTT", "STAT", "FURN") and r.zstr("MODL"):
            model[r.key] = r.zstr("MODL").lower()
            if r.sig == "ACTI" and r.sub("WNAM"):
                acti.append({"id": r.key, "edid": r.edid, "model": model[r.key], "water": key(p, r.sub("WNAM"))})
        elif r.sig == "REFR" and (b := r.ref("NAME")):
            s = r.sub("XSCL")
            scale[b].append(float(np.frombuffer(s, "<f4")[0]) if s else 1.0)
    want = {b for b, m in model.items() if WATER.search(m.encode()) or re.search(r"water|fall|creek|rapid|fountain|splash|drip|trough|wash", m)}
    return {"plugin": path.name, "acti": acti, "watr": watr, "scale": {b: [model[b], v] for b, v in scale.items() if b in want}}


def colours(dnam_hex: str) -> list | None:
    """Shallow, deep and reflected colour of a water type (floats 10 to 12 of its data, as bytes)."""
    d = bytes.fromhex(dnam_hex)
    return [list(d[i:i + 3]) for i in (40, 44, 48)] if len(d) >= 52 else None


def tint(s: dict) -> list | None:
    """A sheet's own colour: its shader colour times the mean of its corners' colours, 0 to 1."""
    c, v = s.get("colour"), s.get("corner_colour_mean")
    return [round(a * b, 2) for a, b in zip((c or [1, 1, 1])[:3], v or [1, 1, 1])] if c or v else None


def piece(path: str, a: dict) -> dict:
    sh = [s for s in a["sheets"] if not s["hidden"]]
    mv = [s for s in sh if s.get("moves")]
    main = max(mv or sh, key=lambda s: s["triangles"] * 0 + float(np.prod([max(b - c, 1) for b, c in zip(s["max"], s["min"])])), default=None)
    r = {"model": path, "kind": kind(path), "triangles": a["triangles"], "draws": a["draws"], "particle_systems": len(a["particles"])}
    if sh:
        lo, hi = np.min([s["min"] for s in sh], 0), np.max([s["max"] for s in sh], 0)
        r |= {"width": round(float(hi[0] - lo[0])), "depth": round(float(hi[1] - lo[1])), "height": round(float(hi[2] - lo[2])),
              "above_origin": round(float(hi[2])), "below_origin": round(float(-lo[2])), "left": round(float(lo[0])), "back_to_front": [round(float(hi[1])), round(float(lo[1]))]}
    if main:
        o = main.get("outline") or []
        if o and hi[2] - lo[2] > 60:
            r["foot"], r["lip"] = o[0], o[-1]
        m = main.get("moves") or {}
        q = max(m.values(), key=lambda x: x["units_per_second"], default=None)
        if q:
            r |= {"flows": q["way"], "units_per_second": q["units_per_second"]}
        r["colour"] = tint(main)
        if main["shader"].startswith("BSWater"):
            r["colour"] = "its record's water type"
    r["swim_box"] = [[c["min"], c["max"]] for c in a["collision"] if c.get("shape") == "phantom" and "min" in c] or None
    r["blocks"] = sorted({str(c["layer"]) for c in a["collision"] if c.get("shape") != "phantom"}) or None
    return {k: v for k, v in r.items() if v is not None}


def span(v: list[float]) -> dict:
    p = np.percentile(v, [10, 50, 90])
    return {"placed": len(v), "min": round(min(v), 2), "p10": round(float(p[0]), 2), "median": round(float(p[1]), 2), "p90": round(float(p[2]), 2), "max": round(max(v), 2)}


def main() -> None:
    from tools.places.assets.resolve import default
    R, W = default(), World()
    G = the_games(R)
    game = [json.loads(x) for x in (DOC / "water-models.jsonl").read_text().splitlines()]
    water = {k: v for k, v in W.watr.items()}
    out = []
    for x in game:
        if NOT_WATER.search(x["model"]):
            continue
        i = np.concatenate([W.of(b["id"]) for b in x.get("bases", [])]) if x.get("bases") else np.zeros(0, int)
        r = {"from": "the game", **piece(x["model"], anatomy(G("meshes\\" + x["model"])))}
        r["base"] = [b["edid"] for b in x.get("bases", [])]
        if len(i):
            r["scaled"] = span([float(s) for s in W.pos[i.astype(int), 6]])
        t = {b["edid"]: water.get(W.bases[b["id"]]["water"], {}).get("edid") for b in x.get("bases", []) if b.get("water")}
        if t:
            r["water_types"] = t
        out.append(r)
    seen = {r["model"] for r in out}
    plugins = sorted({p for d in (MODS, DATA) for p in [*d.glob("*/*.es[pmlPML]"), *d.glob("*.es[pmlPML]")]} - {DATA / n for n in ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm")})
    with ProcessPoolExecutor(2) as pool:
        P = list(pool.map(plugin, plugins))
    scale, planes, types = defaultdict(list), defaultdict(dict), {}
    for p in P:
        for w in p["watr"]:
            types.setdefault(w["edid"], {**w, "plugin": p["plugin"]})
            water[w["id"]] = w
        for m, v in p["scale"].values():
            scale[m] += v
    for p in P:
        for a in p["acti"]:
            planes[a["model"]][a["edid"]] = water.get(a["water"], {}).get("edid") or a["water"]
    loose = {str(f.relative_to(d / "meshes")).replace("/", "\\").lower(): (d.name, f) for d in sorted(MODS.iterdir()) if (d / "meshes").is_dir()
             for f in (d / "meshes").rglob("*") if f.suffix.lower() == ".nif"}
    for m, (mod, f) in sorted(loose.items()):
        if m in seen or NOT_WATER.search(m):
            continue
        d = f.read_bytes()
        if not (b"BSWaterShaderProperty" in d or WATER.search(d) and re.search(r"water|fall|fountain|well|pool|stream|rapid|creek|splash|river|wash|wave|drip|goo|trough", m)):
            continue
        a = anatomy(d)
        r = {"from": mod, **piece(m, a)}
        if scale.get(m):
            r["scaled"] = span(scale[m])
        if planes.get(m):
            r["water_types"] = planes[m]
        out.append(r)
    (DOC / "water-held.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out))
    T = [{"from": "the game", "edid": w["edid"], "id": w["id"], "opacity": w["opacity"], "damage": w["damage"], "spell": w["spell"], "colours": colours(w["dnam_hex"]),
          "fog_above": w["dnam"][8:10], "fog_below": w["dnam"][36:38], "reflects": w["dnam"][5], "wind": w["dnam"][28:31], "flow": w["flow"]} for w in W.watr.values() if w.get("dnam_hex")]
    T += [{"from": t["plugin"], **{k: t[k] for k in ("edid", "id", "opacity", "colours")}} for t in types.values()]
    (DOC / "water-types.jsonl").write_text("".join(json.dumps(t) + "\n" for t in T))
    (DOC / "water-planes.jsonl").write_text("".join(json.dumps({"model": m, "planes": v}) + "\n" for m, v in sorted(planes.items())))
    print(len(out), "pieces;", len(T), "water types;", sum(len(v) for v in planes.values()), "planes of mods;", len(P), "mod plugins")


if __name__ == "__main__":
    main()
