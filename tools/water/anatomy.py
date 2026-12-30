"""One water model taken apart into numbers: its sheets (where, how many triangles, shader, textures, blending, how fast and
which way each moves), its particle systems, its collision, its planes of current, and its outline by height.

    python -m tools.water.anatomy effects/fxwaterfallbodytall.nif [...]      a table a model, for reading
    anatomy(data) -> dict                                                    the same as a row

How a sheet's speed is found: a texture is drawn at `uv * scale + offset` (the engine's own shaders, see the page), so a
pattern that stays with the offset moves over the surface by -(offset per second) / scale along the way the coordinate
grows; that way and its units are read from the triangles themselves. Checked in tools/tests/test_water_anatomy.py on a sheet
made for it."""
from __future__ import annotations

import sys

import numpy as np

from tools.water import nif

F1 = ("Specular Skinned Temp_Refraction Vertex_Alpha Greyscale_To_PaletteColor Greyscale_To_PaletteAlpha Use_Falloff Environment_Mapping "
      "Recieve_Shadows Cast_Shadows Facegen_Detail_Map Parallax Model_Space_Normals Non_Projective_Shadows Landscape Refraction "
      "Fire_Refraction Eye_Environment_Mapping Hair_Soft_Lighting Screendoor_Alpha_Fade Localmap_Hide_Secret FaceGen_RGB_Tint Own_Emit "
      "Projected_UV Multiple_Textures Remappable_Textures Decal Dynamic_Decal Parallax_Occlusion External_Emittance Soft_Effect "
      "ZBuffer_Test").split()
F2 = ("ZBuffer_Write LOD_Landscape LOD_Objects No_Fade Double_Sided Vertex_Colors Glow_Map Assume_Shadowmask Packed_Tangent "
      "Multi_Index_Snow Vertex_Lighting Uniform_Scale Fit_Slope Billboard No_LOD_Land_Blend EnvMap_Light_Fade Wireframe Weapon_Blood "
      "Hide_On_Local_Map Premult_Alpha Cloud_LOD Anisotropic_Lighting No_Transparency_Multisampling Unused01 Multi_Layer_Parallax "
      "Soft_Lighting Rim_Lighting Back_Lighting Unused02 Tree_Anim Effect_Lighting HD_LOD_Objects").split()
WATER = ("displacement lod depth actor_in_water actor_in_water_moving underwater reflections refractions vertex_uv vertex_alpha_depth "
         "procedural fog update_constants cubemap").split()
BLEND = "one zero src_color inv_src_color dest_color inv_dest_color src_alpha inv_src_alpha dest_alpha inv_dest_alpha saturate".split()
EFFECT_VAR = {0: "emissive", 1: "falloff start angle", 2: "falloff stop angle", 3: "falloff start opacity", 4: "falloff stop opacity",
              5: "alpha", 6: "u offset", 7: "u scale", 8: "v offset", 9: "v scale"}
LIGHT_VAR = {0: "refraction", 8: "environment scale", 9: "glossiness", 10: "specular", 11: "emissive", 12: "alpha", 20: "u offset",
             21: "u scale", 22: "v offset", 23: "v scale"}
LAYER = {1: "static", 2: "animstatic", 3: "transparent", 4: "clutter", 11: "water", 12: "trigger", 15: "noncollidable"}
UNITS_A_METRE = 69.99125


def bits(v: int, names: list[str]) -> list[str]:
    return [n for i, n in enumerate(names) if v >> i & 1]


def short(p: str) -> str:
    return p.lower().replace("/", "\\").removeprefix("data\\").removeprefix("textures\\").removesuffix(".dds")


def curve(keys: list[dict], how: int, t: np.ndarray) -> np.ndarray:
    """The keys' value at times t. Smooth keys are drawn by each key's leaving slope and the next one's arriving slope, which
    the format's description calls 'Backward' and 'Forward' (two keys 0 and -1 with those two slopes at -1 run even)."""
    T, V = np.array([k["Time"] for k in keys]), np.array([float(k["Value"]) for k in keys])
    if len(T) == 1:
        return np.full(len(t), V[0])
    i = np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 2)
    s = np.clip((t - T[i]) / np.maximum(T[i + 1] - T[i], 1e-9), 0, 1)
    if how == 5:
        return V[np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 1)]
    if how == 2:
        a, b = np.array([k.get("Backward", 0.) for k in keys])[i], np.array([k.get("Forward", 0.) for k in keys])[i + 1]
        return (2 * s**3 - 3 * s**2 + 1) * V[i] + (s**3 - 2 * s**2 + s) * a + (3 * s**2 - 2 * s**3) * V[i + 1] + (s**3 - s**2) * b
    return V[i] + s * (V[i + 1] - V[i])


def track(n: nif.Nif, c: nif.Block, names: dict[int, str]) -> dict:
    """One controller: what it drives, its loop's length, its values and whether the loop closes."""
    ip = n.get(c.get("Interpolator"))
    d = n.get(ip.get("Data")) if ip else None
    out = {"drives": names.get(c.get("Controlled Variable"), str(c.get("Controlled Variable"))), "start": round(c["Start Time"], 3),
           "stop": round(c["Stop Time"], 3), "frequency": round(c["Frequency"], 3), "phase": round(c["Phase"], 3), "flags": c["Flags"],
           "cycle": ("loop", "reverse", "clamp")[c["Flags"] >> 1 & 3] if (c["Flags"] >> 1 & 3) < 3 else "?"}
    if not d or "Data" not in d or not d["Data"].get("Keys"):
        out["value"] = round(float(ip["Value"]), 4) if ip and "Value" in ip else None
        return out
    g = d["Data"]
    ks = g["Keys"]
    out["keys"] = [[round(k["Time"], 3), round(float(k["Value"]), 4)] for k in ks]
    t = np.linspace(c["Start Time"], c["Stop Time"], 241)
    v = curve(ks, g["Interpolation"], t)
    out["range"] = [round(float(v.min()), 4), round(float(v.max()), 4)]
    span = max(c["Stop Time"] - c["Start Time"], 1e-9)
    if "offset" in out["drives"]:
        go = float(v[-1] - v[0])
        out["per_second"] = round(go / span * c["Frequency"], 5)
        out["jump"] = round(abs(go - round(go)), 4)                       # what the picture jumps by at the loop's restart
        out["uneven"] = round(float(np.abs(v - (v[0] + go * (t - t[0]) / span)).max()), 4)
    else:
        out["jump"] = round(float(abs(v[-1] - v[0])), 4)
    return out


def chain(n: nif.Nif, i: int):
    seen = set()
    while (b := n.get(i)) is not None and i not in seen:
        seen.add(i)
        yield b
        i = b.get("Next Controller", -1)


def flow(P, UV, I, axis: int):
    """For each triangle: the vector over the surface by which this texture coordinate grows by one, and the triangle's area."""
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]
    e1, e2 = b - a, c - a
    n = np.cross(e1, e2)
    area = np.linalg.norm(n, axis=1) / 2
    ok = area > 1e-6
    e1, e2, n, area, I = e1[ok], e2[ok], n[ok], area[ok], I[ok]
    n = n / (2 * area[:, None])
    d1, d2 = UV[I[:, 1], axis] - UV[I[:, 0], axis], UV[I[:, 2], axis] - UV[I[:, 0], axis]
    g = (np.cross(e2, n) * d1[:, None] + np.cross(n, e1) * d2[:, None]) / (2 * area[:, None])
    q = (g * g).sum(1)
    good = q > 1e-12
    return g[good] / q[good, None], area[good]


def median(v, w):
    o = np.argsort(v)
    return float(v[o][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)])


def moves(P, UV, I, tracks: list[dict], scale) -> dict | None:
    """The pattern's speed over the surface in game units a second, and its way: the model's x, y, z shares of it."""
    rate = [next((t.get("per_second", 0) for t in tracks if t["drives"] == f"{a} offset"), 0) for a in "uv"]
    if not any(rate):
        return None
    tot = None
    out = {}
    for axis, r in enumerate(rate):
        if abs(r) < 1e-6:
            continue
        g, w = flow(P, UV, I, axis)
        if not len(w):
            continue
        step = -r / (scale[axis] or 1)
        L = np.linalg.norm(g, axis=1)
        way = (g / L[:, None] * w[:, None]).sum(0) / w.sum() * np.sign(step)
        out["uv"[axis]] = {"uv_per_second": round(r, 4), "units_per_second": round(median(L, w) * abs(step), 1),
                           "units_a_tile": round(median(L, w) / abs(scale[axis] or 1), 1), "way": [round(float(x), 2) for x in way]}
        tot = 1
    return out if tot else None


def outline(P, I, at=(0.02, 0.25, 0.5, 0.75, 0.98)) -> list[list[float]]:
    """The sheet cut level at five heights: [height, x from, x to, y from, y to], from the triangles themselves."""
    z0, z1 = P[:, 2].min(), P[:, 2].max()
    out = []
    for s in at:
        z = z0 + s * (z1 - z0)
        T = P[I]
        cut = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            p, q = T[:, a], T[:, b]
            k = (p[:, 2] - z) * (q[:, 2] - z) < 0
            u = ((z - p[k, 2]) / (q[k, 2] - p[k, 2]))[:, None]
            cut.append(p[k] + u * (q[k] - p[k]))
        c = np.concatenate(cut)
        if len(c):
            out.append([round(float(x)) for x in (z, c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max())])
    return out


def hull(sp) -> dict:
    """A convex shape's box in the model's units (Havok's are metres)."""
    if sp is None or sp.type != "bhkConvexVerticesShape":
        return {}
    P = np.asarray(sp["Vertices"])[:, :3] * UNITS_A_METRE
    return {"min": P.min(0).round().tolist(), "max": P.max(0).round().tolist()}


def swim_box(n: nif.Nif, b) -> dict:
    """The box a water plane's own phantom fills, in the model's units: what is under water because of this plane."""
    sp, M = n.get(b["Shape"]), np.eye(4)
    while sp is not None and sp.type == "bhkTransformShape":
        M = M @ np.array([[sp["Transform"][f"m{r}{c}"] for c in "1234"] for r in "1234"], float)
        sp = n.get(sp["Shape"])
    if sp is not None and sp.type == "bhkConvexVerticesShape":
        V = np.asarray(sp["Vertices"], float)[:, :3] @ M[:3, :3].T + M[:3, 3]
        return {"min": (V.min(0) * UNITS_A_METRE).round().tolist(), "max": (V.max(0) * UNITS_A_METRE).round().tolist()}
    if sp is None or sp.type != "bhkBoxShape":
        return {"made_of": sp.type if sp else None}
    d = np.array([sp["Dimensions"][k] for k in "xyz"], float)
    c, h = M[:3, 3], np.abs(M[:3, :3]) @ d
    return {"min": ((c - h) * UNITS_A_METRE).round().tolist(), "max": ((c + h) * UNITS_A_METRE).round().tolist()}


def above(n: nif.Nif, i: int, kind: str) -> bool:
    while i is not None:
        if n.blocks[i].type == kind:
            return True
        i = n.up.get(i)
    return False


def ordered(n: nif.Nif, i: int) -> bool:
    return above(n, i, "BSOrderedNode")


def anatomy(data: bytes) -> dict:
    n = nif.read(data)
    out: dict = {"root": n.root.type, "bad": n.bad, "sheets": [], "particles": [], "currents": [], "collision": [], "extra": []}
    allp = []
    for b in n.blocks:
        if b.type in ("BSTriShape", "BSDynamicTriShape", "BSSubIndexTriShape", "BSLODTriShape") and "Vertex Data" in b:
            v, I = b["Vertex Data"], np.asarray(b["Triangles"], int)
            R, T = n.world(b.index)
            P = v["P"] @ R.T + T
            sh, al = n.get(b["Shader Property"]), n.get(b["Alpha Property"])
            if sh is None:
                if "current" in (b.name + (n.get(n.up.get(b.index)) or b).name).lower():
                    N = R @ (v["N"].astype(float).mean(0) / 127.5 - 1) if "N" in v else None
                    out["currents"].append({"at": P.mean(0).round().tolist(), "size": np.ptp(v["P"], 0).round().tolist(),
                                            "facing": (N / np.linalg.norm(N)).round(2).tolist() if N is not None else None,
                                            "node_y": (R[:, 1] / np.linalg.norm(R[:, 1])).round(2).tolist()})
                continue
            s = {"name": b.name, "shader": sh.type, "triangles": len(I), "corners": len(P), "min": P.min(0).round(1).tolist(), "max": P.max(0).round(1).tolist(),
                 "ordered": ordered(n, b.index), "hidden": bool(b["Flags"] & 1) or b.name.startswith("EditorMarker"),
                 "faces_camera": above(n, b.index, "NiBillboardNode"), "flags1": bits(sh.get("Shader Flags 1", 0), F1), "flags2": bits(sh.get("Shader Flags 2", 0), F2)}
            scale = [round(sh["UV Scale"]["u"], 4), round(sh["UV Scale"]["v"], 4)] if "UV Scale" in sh else [1, 1]
            s["uv_scale"] = scale
            if sh.type == "BSEffectShaderProperty":
                s.update(texture=short(sh["Source Texture"]), palette=short(sh["Greyscale Texture"]), clamp=sh["Texture Clamp Mode"],
                         soft_depth=round(sh["Soft Falloff Depth"], 2), colour=[round(sh["Base Color"][k], 3) for k in "rgba"],
                         colour_scale=round(sh["Base Color Scale"], 3), light_share=sh["Lighting Influence"],
                         falloff=[round(sh[k], 3) for k in ("Falloff Start Angle", "Falloff Stop Angle", "Falloff Start Opacity", "Falloff Stop Opacity")])
            elif sh.type == "BSLightingShaderProperty":
                ts = n.get(sh["Texture Set"])
                s.update(shader_type=sh["Shader Type"], textures=[short(t) for t in ts["Textures"] if t] if ts else [], alpha=round(sh["Alpha"], 3),
                         gloss=round(sh["Glossiness"], 1), specular=round(sh["Specular Strength"], 2), env=round(sh.get("Environment Map Scale", 0), 3))
            elif sh.type == "BSWaterShaderProperty":
                s["water_flags"] = bits(sh["Water Shader Flags"], WATER)
            if al:
                f = al["Flags"]
                s["blend"] = f"{BLEND[f >> 1 & 15]}/{BLEND[f >> 5 & 15]}" if f & 1 else None
                s["alpha_test"] = al["Threshold"] if f >> 9 & 1 else None
                s["alpha_flags"] = f
                s["no_sorter"] = bool(f >> 13 & 1)
            if "C" in v:
                c = v["C"].astype(float) / 255
                z = P[:, 2]
                h = np.ptp(z) or 1
                s["corner_alpha"] = [round(float(c[:, 3].min()), 2), round(float(c[:, 3].max()), 2)]
                s["corner_alpha_top_mid_foot"] = [round(float(c[k, 3].mean()), 2) if k.any() else None for k in
                                                  (z > z.max() - h * .04, abs(z - z.min() - h / 2) < h * .15, z < z.min() + h * .04)]
                s["corner_colour_mean"] = c[:, :3].mean(0).round(2).tolist()
            tr = [track(n, k, EFFECT_VAR if "Effect" in k.type else LIGHT_VAR) for k in chain(n, sh.get("Controller", -1)) if "Controlled Variable" in k]
            for k in chain(n, sh.get("Controller", -1)):
                d = n.get((n.get(k.get("Interpolator")) or {}).get("Data")) if "Controlled Color" in k else None
                if d:
                    ks = d["Data"]["Keys"]
                    c = [[round(q["Time"], 3), *(round(q["Value"][a], 3) for a in "xyz")] for q in ks]
                    tr.append({"drives": "colour", "stop": round(k["Stop Time"], 3), "phase": round(k["Phase"], 3), "keys": c, "value": c,
                               "jump": round(max(abs(a - b) for a, b in zip(c[0][1:], c[-1][1:])), 3)})
            if tr:
                s["tracks"] = tr
            if "UV" in v:
                uv = v["UV"].astype(float)
                s["uv_range"] = [uv.min(0).round(2).tolist(), uv.max(0).round(2).tolist()]
                if (m := moves(P, uv, I, tr, scale)):
                    s["moves"] = m
            for k in chain(n, b.get("Controller", -1)):
                s.setdefault("own_controllers", []).append([k.type, round(k.get("Stop Time", 0), 2)])
            s["outline"] = outline(P, I) if np.ptp(P[:, 2]) > 20 else []
            if not s["hidden"]:
                allp.append(P)
            out["sheets"].append(s)
        elif b.type in ("NiParticleSystem", "BSStripParticleSystem", "NiMeshParticleSystem", "BSMasterParticleSystem"):
            out["particles"].append(particles(n, b))
        elif b.type in ("bhkRigidBody", "bhkRigidBodyT"):
            sp = n.get(b["Shape"])
            out["collision"].append({"layer": LAYER.get(b["Havok Filter"]["Layer"], b["Havok Filter"]["Layer"]), "shape": sp.type if sp else None,
                                     "motion": b["Rigid Body Info"].get("Motion System"), **hull(sp)})
        elif b.type == "bhkSimpleShapePhantom":
            out["collision"].append({"layer": b["Havok Filter"]["Layer"], "shape": "phantom", **swim_box(n, b)})
        elif b.type == "BSXFlags":
            out["bsx"] = b["Integer Data"]
        elif b.type in ("NiStringExtraData",):
            out["extra"].append(str(b.get("String Data"))[:60])
        elif b.type == "NiControllerSequence":
            out.setdefault("sequences", []).append([b.name, round(b["Start Time"], 2), round(b["Stop Time"], 2), ("loop", "reverse", "clamp")[b["Cycle Type"]],
                                                    len(b["Controlled Blocks"])])
        elif b.type == "BSBehaviorGraphExtraData":
            out["behaviour"] = b.get("Behaviour Graph File")
        elif b.type.endswith("Light"):
            out.setdefault("lights", []).append(b.type)
    if allp:
        A = np.concatenate(allp)
        out["min"], out["max"] = A.min(0).round(1).tolist(), A.max(0).round(1).tolist()
    seen = [s for s in out["sheets"] if not s["hidden"]]
    out["triangles"], out["draws"] = sum(s["triangles"] for s in seen), len(seen) + len(out["particles"])
    return out


def particles(n: nif.Nif, b: nif.Block) -> dict:
    d, sh, al = n.get(b.get("Data")), n.get(b.get("Shader Property")), n.get(b.get("Alpha Property"))
    p = {"name": b.name, "max": d.get("BS Max Vertices") if d else None, "world_space": bool(b.get("World Space")), "ordered": ordered(n, b.index)}
    if sh is not None and "Source Texture" in sh:
        p.update(texture=short(sh["Source Texture"]), palette=short(sh["Greyscale Texture"]), soft_depth=round(sh["Soft Falloff Depth"], 1),
                 flags1=bits(sh["Shader Flags 1"], F1), flags2=bits(sh["Shader Flags 2"], F2))
    if d:
        p["frames"] = len(d.get("Subtexture Offsets", []))
    if al:
        f = al["Flags"]
        p["blend"] = f"{BLEND[f >> 1 & 15]}/{BLEND[f >> 5 & 15]}" if f & 1 else None
    for c in chain(n, b.get("Controller", -1)):
        if c.type == "NiPSysEmitterCtlr":
            t = track(n, c, {})
            p["rate"] = t.get("value", t.get("range"))
            p["loop"] = [t["stop"], t["cycle"]]
    for i in b.get("Modifiers", []):
        m = n.get(int(i))
        if m is None:
            continue
        if "Emitter" in m.type:
            p.update(emitter=m.type, speed=[round(m["Speed"], 1), round(m["Speed Variation"], 1)], life=[round(m["Life Span"], 2), round(m["Life Span Variation"], 2)],
                     size=[round(m["Initial Radius"], 1), round(m["Radius Variation"], 1)], declination=[round(m["Declination"], 2), round(m["Declination Variation"], 2)])
            for k in ("Width", "Height", "Depth", "Radius"):
                if k in m:
                    p.setdefault("from", {})[k.lower()] = round(m[k], 1)
            o = n.get(m.get("Emitter Object"))
            if o is not None:
                R, T = n.world(o.index)
                p["at"], p["way"] = T.round().tolist(), (R[:, 2] / np.linalg.norm(R[:, 2])).round(2).tolist()
        elif m.type == "NiPSysGravityModifier":
            p.setdefault("pull", []).append(round(m["Strength"], 1))
        elif m.type == "BSPSysLODModifier":
            p["lod"] = [round(m[k], 3) for k in ("LOD Begin Distance", "LOD End Distance", "End Emit Scale", "End Size")]
        elif m.type == "BSPSysScaleModifier" and len(m["Scales"]):
            p["grows"] = [round(float(m["Scales"][0]), 2), round(float(m["Scales"][-1]), 2)]
        elif m.type not in ("NiPSysAgeDeathModifier", "NiPSysPositionModifier", "NiPSysBoundUpdateModifier", "NiPSysSpawnModifier"):
            p.setdefault("also", []).append(m.type)
    return p


def table(name: str, a: dict) -> str:
    L = [f"## {name}  {a['root']} {a['triangles']} tris {a['draws']} draws box {a.get('min')}..{a.get('max')} bsx {a.get('bsx')} coll {a['collision']} "
         f"cur {len(a['currents'])} {a.get('sequences', '')} {a.get('behaviour', '')} {a['bad'] or ''}"]
    for s in a["sheets"]:
        m = " ".join(f"{k}:{v['uv_per_second']}/s={v['units_per_second']}u/s tile {v['units_a_tile']} {v['way']}" for k, v in s.get("moves", {}).items())
        L.append(f"  - {s['name']} {s['shader'][2:-14]} {s['triangles']}t {s['min']}..{s['max']} {'ORD' if s['ordered'] else ''}{' HIDDEN' if s['hidden'] else ''} "
                 f"tex {s.get('texture') or s.get('textures') or s.get('water_flags')} pal {s.get('palette')} uv*{s['uv_scale']} {m} blend {s.get('blend')} "
                 f"at {s.get('alpha_test')} soft {s.get('soft_depth')} col {s.get('colour')} alph {s.get('corner_alpha_top_mid_foot')} "
                 f"others {[(t['drives'], t.get('range', t.get('value')), t['stop'], t['jump'] if 'jump' in t else '') for t in s.get('tracks', []) if t['drives'] not in ('u offset', 'v offset')]}"
                 f" jumps {[t['jump'] for t in s.get('tracks', []) if 'offset' in t['drives'] and 'jump' in t]}")
    for p in a["particles"]:
        L.append("  * " + " ".join(f"{k}={v}" for k, v in p.items() if k not in ("flags1", "flags2", "world_space")))
    return "\n".join(L)


def main() -> None:
    from tools.places.assets.resolve import default, norm
    for m in sys.argv[1:]:
        d = default().read(norm(m, "meshes"))
        print(table(m, anatomy(d)) if d else f"## {m}: not held")


if __name__ == "__main__":
    main()
