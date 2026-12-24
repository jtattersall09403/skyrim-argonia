"""Land textures for the studio's terrain splat: out/places/assets/land/.

Every land texture the bundles' terrains use (each bundle's terrain.json `ltex` map) and every land texture record
of the catalogue's sources (out/places/catalogue/ltex.jsonl), its diffuse as WebP at LAND_SIZE without alpha (a
land texture's alpha is specular, not cut-out), named by the record key (`Skyrim.esm_013876.webp`), and
land.json: {key: {edid, plugin, diffuse, file, avg, w, h}}, `file` relative to land/, `avg` the average colour
(the splat's colour at a distance and while a texture loads). A key whose diffuse the profile lacks gets
`file: null` and its reason; the front end draws it in a neutral colour."""
from __future__ import annotations

import json
import os
from pathlib import Path

from tools.places.assets import cache, dds
from tools.places.assets.resolve import default, norm

LAND_SIZE = 512


def bundles_dir() -> Path:
    return cache.root().parent / "bundles"


def gather() -> dict[str, dict]:
    out: dict[str, dict] = {}
    cat = cache.root().parent / "catalogue" / "ltex.jsonl"
    if cat.exists():
        for line in cat.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            out[r["key"]] = {"edid": r.get("edid"), "plugin": r.get("plugin"), "diffuse": r.get("diffuse")}
    for t in bundles_dir().glob("*/spaces/*/terrain.json"):
        for k, r in json.loads(t.read_text(encoding="utf-8")).get("ltex", {}).items():
            out[k] = {"edid": r.get("edid"), "plugin": r.get("plugin"), "diffuse": r.get("diffuse")}
    out.update({k: r for k, r in world_ltex().items() if k not in out})
    return out


TWIN = "~nograss"


def world_ltex() -> dict[str, dict]:
    """Every land texture the world file defines for a ground material (`ltex:<material>` in world_formids.json,
    ANW_Ground_<material>, its diffuse from texture.py MATERIALS), whether or not a cell a bundle carries uses it yet:
    a place paints with any of them (a road's earth track where the ground round it is marsh)."""
    root = Path(__file__).resolve().parents[3]
    f = root / "newworld" / "sources" / "world_formids.json"
    if not f.exists():
        return {}
    ids = (json.loads(f.read_text(encoding="utf-8")).get("ids") or {}).get("ground") or {}
    try:
        from tools.newworld.world.texture import MATERIALS
    except Exception:  # noqa: BLE001 - no world tools here: the bundles' own textures stand
        return {}
    out = {}
    for name, v in ids.items():
        mat = name[5:] if name.startswith("ltex:") else None
        mat, twin = (mat[:-len(TWIN)], TWIN) if mat and mat.endswith(TWIN) else (mat, "")    # the same look with no grass
        if mat in MATERIALS:
            out[f"ArgoniaNewWorld.esm:{int(str(v), 16):06X}"] = {
                "edid": f"ANW_Ground_{mat}{twin}", "plugin": "ArgoniaNewWorld.esm",
                "diffuse": "textures/" + MATERIALS[mat][2].replace("\\", "/").lower()}
    return out


_seen: tuple | None = None


def ensure() -> bool:
    """Write the table again when a land texture the bundles or the catalogue list is not in it (a new ground or
    source bundle names textures the table has never converted): -> whether it was written. Checked again only when
    a terrain file or the catalogue changes."""
    global _seen
    files = sorted(bundles_dir().glob("*/spaces/*/terrain.json"))
    cat = cache.root().parent / "catalogue" / "ltex.jsonl"
    stamp = tuple((str(f), f.stat().st_mtime_ns) for f in files + ([cat] if cat.exists() else []))
    t = cache.root() / "land" / "land.json"
    if _seen == stamp and t.exists():
        return False
    have = set(json.loads(t.read_text()).keys()) if t.exists() else set()
    wrote = bool(set(gather()) - have)
    if wrote:
        run()
    _seen = stamp
    return wrote


def run() -> dict:
    d = cache.root() / "land"
    d.mkdir(parents=True, exist_ok=True)
    r = default()
    table, missing = {}, []
    for k, row in sorted(gather().items()):
        e = dict(row)
        name = k.replace(":", "_").replace(" ", "_") + ".webp"
        raw = r.read(norm(row["diffuse"], "textures")) if row.get("diffuse") else None
        if raw is None:
            e |= {"file": None, "why": "no diffuse in the record" if not row.get("diffuse") else "diffuse not in the NewWorld profile"}
            missing.append(k)
        else:
            try:
                data, meta = dds.to_webp(raw, LAND_SIZE, keep_alpha=False)
                if meta["avg"] == "#000000":   # a read that gave nothing (a mod being rewritten): no picture is better
                    raise ValueError("the texture read as black")
                tmp = d / f".{name}.tmp"
                tmp.write_bytes(data)
                os.replace(tmp, d / name)
                e |= {"file": name, "avg": meta["avg"], "w": meta["w"], "h": meta["h"]}
            except Exception as ex:
                e |= {"file": None, "why": f"{type(ex).__name__}: {ex}"[:200]}
                missing.append(k)
        table[k] = e
    (d / "land.json").write_text(json.dumps(table, indent=0))
    total = sum(p.stat().st_size for p in d.glob("*.webp"))
    return {"table": table, "summary": {"land_textures": len(table), "written": len(table) - len(missing),
                                        "missing": [{"key": k, "why": table[k]["why"], "diffuse": table[k].get("diffuse")} for k in missing],
                                        "bytes": total}}
