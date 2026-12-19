"""Community Shaders' half of the new world's air: a low, warm height fog per weather, for the NewWorld profile only.

    python3 -m tools.newworld.atmosphere_cs write [--plugin out/newworld/plugin]   # the row's files into the manifest
    python3 -m tools.newworld.atmosphere_cs check [--plugin out/newworld/plugin]   # the rows below, PASS/FAIL

The fog is Community Shaders' Exponential Height Fog (the add-on of the same build as the Community Shaders the stack
lays, mods/dependencies.json row `cs-height-fog`, profile newworld). Each of our weathers gets a per-weather settings
file, `SKSE/Plugins/CommunityShaders/Weathers/0x<local form id>~ArgoniaNewWorld.esm.json` (Community Shaders 1.9.1:
WeatherManager reads `featureSettings.<feature>` from the file whose stem is Util::GetFormFileKey of the weather; a
feature block is used only with `"__enabled": true`; the keys are the names the feature registers, e.g. "Fog Density").

Per weather (atmosphere.py's spec, <plugin>/atmosphere.json):
- the vanilla fog is replaced by the height fog (`disableVanillaFog`): with the vanilla fog kept, Community Shaders'
  composite (ISSAOComposite.hlsl) paints every sky pixel with the weather's far fog colour at its fog max, the flat
  veil with no clouds; with it replaced, the sky takes only the height fog, which thins upward;
- the fog has no top (ExponentialHeightFog.hlsli): density at and below the floor, halving every 500 units above it
  (falloff 2.0, the feature's maximum). A camera at the floor stands inside it, so it cannot be mist that stops below
  the eye; it is the air's haze, and the low drifting cloud is the placed mist (tools/newworld/world/mist.py);
- density: looks.fog_density (look, region kind, weather kind), never past the cap that leaves 0.95 of the sky
  straight up and 0.82 at 15 degrees: mist and steam thicken the air, they never paint the sky;
- floor (`Fog Height`): per region (the feature reads per weather only, and our weathers are per region), the lowest
  wet ground of the region and of its built places and their ways in, + eye height - 500: at eye height over that
  ground the fog is at most half its floor density (floors(), fog_failures());
- colour: the weather's own fog colour by the hour (`Original Fog Color Amount` 1), no added colour and no sky
  cubemap (their alphas 0), the sun's own colour scattered forward (anisotropy 0.6, humid haze), so it never greys;
- volumetric (the froxel fog, lit and shadowed: shafts through canopy) in the sunlit kinds (fair, cloudy, steam),
  out to 20,000 units, its albedo (stated in every weather) the weather's day fog colour.
The feature has no time-of-day input: the per-weather values hold at every hour.

Global (overrides, the NewWorld profile only, the same paths as the community-shaders row's so they win there):
the height fog on; a weather with no file (another worldspace's) takes global_fog(), vanilla clear weather's
visibility at sea level thinning upward; Community Shaders' volumetric lighting on outdoors (it sets the engine's
bEnableVolumetricLighting, so our weathers' volumetric lighting records draw). Indoors the feature is off
(SceneSettings/InteriorOnly), so each interior keeps its own vanilla cell fog.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from tools.newworld.world import relief_read as RR

REPO = Path(__file__).resolve().parents[2]
MANIFEST = REPO / "mods/dependencies.json"
ROW = "cs-height-fog"
ESM = "ArgoniaNewWorld.esm"
FEATURE = "ExponentialHeightFog"
CS = "SKSE/Plugins/CommunityShaders"
ADDON_INI = "Shaders/Features/ExponentialHeightFog.ini"
ADDON_VERSION = "1-3-2"   # CS 1.9.1's FEATURE_MINIMAL_VERSIONS entry (features/Exponential Height Fog/.../ExponentialHeightFog.ini)
FALLOFF = 2.0             # the feature's documented maximum: the thinnest layer it draws, halving every 500 units
OPACITY_AT_FAR = 0.9      # fogged at the weather's own day fog far
VOLUMETRIC_DISTANCE = 20000.0
GLOBAL_FAR = 80000.0      # vanilla SkyrimClear's day fog far (Update.esm, the load order's winner)
# Indoors (Community Shaders' SceneSettings, applied when the sky mode is not full): the feature off, so the shaders
# take their vanilla fog branch and each interior keeps its own cell fog. One setting a file, `_feature` naming it.
INTERIOR = "SKSE/Plugins/CommunityShaders/SceneSettings/InteriorOnly/Argonia_ExponentialHeightFog.json"
INTERIOR_OFF = {"_feature": "ExponentialHeightFog", "enabled": 0}
LOADED_LOG = "Finished loading per-weather settings. Total weathers: {}"   # WeatherManager.cpp, CommunityShaders.log
ANISOTROPY = 0.6
WET_PERCENTILE = 75
# The kind's: density factor, sunlight scattered in the fog, volumetric (sunlit kinds)
KIND = {"fair": (0.7, 1.0, True), "cloudy": (0.9, 0.8, True), "mist": (1.0, 0.4, False),
        "steam": (1.0, 1.0, True), "rain": (0.5, 0.2, False), "storm": (0.5, 0.2, False)}
# The ranges the feature registers (CS 1.9.1 ExponentialHeightFog.cpp RegisterWeatherVariables): name -> (min, max)
RANGES = {"Start Distance": (0.0, 100000.0), "Fog Height": (-22000.0, 22000.0), "Fog Height Falloff": (0.001, 2.0),
          "Original Fog Color Amount": (0.0, 1.0), "Fog Density": (0.0, 1.0),
          "Directional Inscattering Multiplier": (0.0, 10.0), "Sunlight Attenuation Amount": (0.0, 1.0),
          "Directional Inscattering Anisotropy": (-0.99, 0.99), "Volumetric View Distance": (1000.0, 200000.0),
          "Volumetric Start Distance": (0.0, 200000.0), "Volumetric Near Fade In Distance": (0.0, 20000.0),
          "Volumetric Extinction Scale": (0.0, 10.0), "Volumetric Scattering Distribution": (-0.9, 0.9),
          "Volumetric Directional Scattering Intensity": (0.0, 10.0), "Volumetric Sky Lighting Intensity": (0.0, 10.0),
          "Volumetric Local Light Scattering Intensity": (0.0, 100.0)}
COLOURS = ("Fog Inscattering Color", "Inscattering Cubemap Tint", "Volumetric Albedo", "Volumetric Emissive")
FLAGS = ("respectVanillaFogFade", "disableVanillaFog", "volumetricFogEnabled")
# The sky through the fog, camera at the layer's floor (the worst case): least transmittance allowed
SKY_MIN = {"zenith": 0.95, "fair_15deg": 0.8}   # looks.FOG_ZENITH_MIN and FOG_LOW_MIN


# The world map's one weather (Skyrim.esm DOBJ WMWE -> WTHR WorldMapWeather 0A6858, read 2026-12-15): with the vanilla
# fog replaced, the map camera (50,000 to 160,000 units up, ArgoniaBlackMarsh MNAM) looks down through almost none of
# the global fog, so the map draws bare. Its own file gives it a thin marsh haze (owner, #131: the map too hazy, its
# haze very white): a near-level layer (the least falloff) whose floor is the highest the feature takes, so thin that
# MAP_SEEN of the ground shows through at the highest camera (the ray at the 50 degree pitch), coloured a green of its
# own (the haze takes no part of the weather's fog colour: Original Fog Color Amount 0, so it never greys or whitens).
# The map's light and grade are the weather's day colours and image space (newworld/sources/map/map_look.json, written
# by tools/ArgoniaPlugin/MapLook.cs). The map only: no weather of the game world reads this file.
MAP_WEATHER = (0x0A6858, "Skyrim.esm", "WorldMapWeather")
MAP_CAMERA = (50000.0, 160000.0, 50.0)       # min and max height, pitch (mapdata.camera)
MAP_SEEN = 0.85                              # the ground's share left through the haze at the highest camera
MAP_HAZE = [0.52, 0.64, 0.46, 1.0]           # a soft marsh green


def map_weather_file() -> str:
    formid, plugin, _ = MAP_WEATHER
    return f"{CS}/Weathers/0x{formid:X}~{plugin}.json"


def map_settings() -> dict:
    """The map weather's height-fog block: the ray from the highest camera to the ground keeps MAP_SEEN of the ground
    (transmittance 2^(-d L), d = density / 1000, L = height / sin(pitch)); the lowest camera keeps more."""
    lo, hi, pitch = MAP_CAMERA
    length = hi / math.sin(math.radians(pitch))
    density = round(math.log2(1 / MAP_SEEN) / length * 1000, 5)
    return {"__enabled": True, "Fog Density": density, "Fog Height": RANGES["Fog Height"][1],
            "Fog Height Falloff": RANGES["Fog Height Falloff"][0], "Start Distance": 0.0,
            "disableVanillaFog": True, "volumetricFogEnabled": False, "Directional Inscattering Multiplier": 0.6,
            "Original Fog Color Amount": 0.0, "Fog Inscattering Color": MAP_HAZE,
            "Inscattering Cubemap Tint": [1.0, 1.0, 1.0, 0.0], "Volumetric Albedo": MAP_HAZE}


def weather_file(formid: int) -> str:
    """The per-weather file of a weather of ours: Util::GetFormFileKey is 0x<local form id, hex upper, no padding>~<the
    plugin that defines it>."""
    return f"{CS}/Weathers/0x{formid & 0xFFFFFF:X}~{ESM}.json"


def floors(plugin: Path, landcover: Path | None = None) -> dict:
    """Per region: the fog's floor, set so that over the lowest wet ground of the region and of every built place in it
    (and its ways in) the fog's density at eye height is at most half its floor's (looks.FOG_HALF over the floor):
    floor = that wet ground + looks.EYE - looks.FOG_HALF. The wet ground is the surface (ground, water at the grid's
    level) over still and flowing water and marsh habitats; a region's is its WET_PERCENTILE low, a place's the lowest
    within its radius and PLACE_REACH beyond. Also each place's wet ground and region, and the terrain build."""
    import numpy as np

    from tools.newworld import looks
    from tools.newworld.world import mist
    lc = landcover or mist.LC
    man = json.loads((plugin / "land/manifest.json").read_text())
    leg = json.loads((lc / "legend.json").read_text())
    if leg["build_id"] != man["build_id"]:
        raise RuntimeError("landcover is another terrain build: rerun landcover")
    g = man["grid"]
    water = g.get("water", 0.0)
    hm = np.load(RR.heightmap_of(man), mmap_mode="r")
    reg, hab = np.load(lc / "region.npy", mmap_mode="r"), np.load(lc / "habitat.npy", mmap_mode="r")
    kind, flags = np.load(lc / "kind.npy", mmap_mode="r"), np.load(lc / "flags.npy", mmap_mode="r")
    habs, kinds, regs = leg["habitats"], leg["kinds"], leg["regions"]
    wet_h = [habs.index(h) for h in ("reed_marsh", "cypress_swamp", "drowned_forest", "open_still_water",
                                     "mangrove_fringe", "swamp_hummock") if h in habs]
    inland = [kinds.index(k) for k in (*mist.STILL, *mist.FLOWING) if k in kinds]

    def wet_and_surface(sl_y, sl_x):
        FL = np.asarray(flags[sl_y, sl_x])
        W, margin = (FL & 1) == 1, (FL & 4) == 4
        K, HB = np.asarray(kind[sl_y, sl_x]), np.asarray(hab[sl_y, sl_x])
        H = np.maximum(np.asarray(hm[sl_y, sl_x], dtype=np.float32), water)
        return ~margin & ((W & np.isin(K, inland)) | (~W & np.isin(HB, wet_h))), H

    low = {}
    for y0 in range(0, reg.shape[0], 512):   # in bands, to keep the memory small
        sl = slice(y0, y0 + 512)
        wet, H = wet_and_surface(sl, slice(0, reg.shape[1]))
        R = np.asarray(reg[sl])
        for i in np.unique(R[wet]):
            low.setdefault(int(i), []).append(H[wet & (R == i)])
    wet_low = {regs[i]: float(np.percentile(np.concatenate(v), WET_PERCENTILE)) for i, v in low.items() if i < len(regs)}
    places = {}
    for pid, (x, y, r_units) in built_places().items():
        cx, cy = (x - g["origin_x"]) / 128.0, (g["origin_y"] - y) / 128.0
        rr = int(r_units / 128) + 1
        ys, xs = slice(max(0, int(cy) - rr), int(cy) + rr + 1), slice(max(0, int(cx) - rr), int(cx) + rr + 1)
        wet, H = wet_and_surface(ys, xs)
        yy, xx = np.mgrid[ys, xs]
        disc = (yy - cy) ** 2 + (xx - cx) ** 2 <= rr * rr
        pick = H[wet & disc] if (wet & disc).any() else H[disc]
        ri = int(reg[min(int(cy), reg.shape[0] - 1), min(int(cx), reg.shape[1] - 1)])
        places[pid] = {"region": regs[ri] if ri < len(regs) else None, "wet": round(float(pick.min()), 1)}
    out = {}
    for rid, w in wet_low.items():
        w = min([w] + [p["wet"] for p in places.values() if p["region"] == rid])
        out[rid] = float(math.floor((w + looks.EYE - looks.FOG_HALF) / 10) * 10)
    return {"build_id": man["build_id"], "floors": out, "places": places}


PLACE_REACH = 150 * 70     # units beyond a place's radius: its ways in (70 units a metre)
PLACES = REPO / "newworld/places"


def built_places() -> dict[str, tuple[float, float, float]]:
    """Every built place of the new world (newworld/places/<id>/place.json with a fit): its anchor and the reach of
    its ground and ways in, in units."""
    out = {}
    from tools.places import variant
    for pid in variant.game_places(PLACES):
        f = PLACES / pid / "place.json"
        d = json.loads(f.read_text())
        a = (d.get("fit") or {}).get("anchor")
        if a:
            out[f.parent.name] = (float(a[0]), float(a[1]), float(d.get("radius_m") or 100) * 70 + PLACE_REACH)
    return out


def fog_failures(files: dict[str, str], fl: dict) -> list[str]:
    """Every way the height fog leaves the owner's air: the sky straight up under looks.FOG_ZENITH_MIN or at 15 degrees
    under looks.FOG_LOW_MIN in any weather (camera at the floor, the worst case; the shader's own integral); a fog's
    half-density height (floor + looks.FOG_HALF) above eye height over a built place's wet ground, or over its region's."""
    from tools.newworld import looks
    bad = []
    for p, doc in parse_weathers(files).items():
        meta, s = doc.get("_argonia", {}), doc["featureSettings"][FEATURE]
        if meta.get("map"):        # the world map looks down on the ground, never at a sky (map_settings)
            continue
        name = meta.get("weather", p.rsplit("/", 1)[-1])
        if sky_transmittance(s, 90) < looks.FOG_ZENITH_MIN - 1e-9:
            bad.append(f"{name}: sky straight up {sky_transmittance(s, 90):.3f} through the fog")
        if sky_transmittance(s, 15) < looks.FOG_LOW_MIN - 1e-9:
            bad.append(f"{name}: sky at 15 degrees {sky_transmittance(s, 15):.3f} through the fog")
        region = meta.get("region")
        for pid, pl in fl.get("places", {}).items():
            if pl["region"] == region and s["Fog Height"] + looks.FOG_HALF > pl["wet"] + looks.EYE + 1e-6:
                bad.append(f"{name}: fog half-height {s['Fog Height'] + looks.FOG_HALF:.0f} over eye height at {pid} "
                           f"(wet ground {pl['wet']:.0f})")
    return bad


def albedo(rgb) -> list[float]:
    m = max(rgb) or 1
    return [round(c / m, 3) for c in rgb] + [1.0]


def weather_settings(w: dict, floor: float) -> dict:
    """One weather's Exponential Height Fog block: its density from the look, the region kind and the weather kind
    (looks.fog_density, never past the cap that keeps the sky), its floor the region's."""
    from tools.newworld import looks
    _km, inscatter, vol = KIND[w["kind"]]
    s = {"__enabled": True,
         "Fog Density": looks.fog_density(w.get("look", looks.DEFAULT), w["class"], w["kind"]),
         "Fog Height": float(floor), "Fog Height Falloff": FALLOFF,
         "Directional Inscattering Multiplier": inscatter, "volumetricFogEnabled": vol,
         # the veil guard, also global: stated per weather so no other override can bring the vanilla fog back
         "disableVanillaFog": True, "Original Fog Color Amount": 1.0,
         "Fog Inscattering Color": [0.0, 0.0, 0.0, 0.0], "Inscattering Cubemap Tint": [1.0, 1.0, 1.0, 0.0],
         # in every weather, sunlit or not: a key a weather lacks blends to the global value through a transition
         "Volumetric Albedo": albedo(w["set"]["FogNearColor.Day"])}
    return s


def sky_transmittance(s: dict, elevation_deg: float, above_floor: float = 0.0) -> float:
    """The share of the sky's own colour left at an elevation, through the fog: the shader's line integral for a ray
    to the far plane, d0 2^(-f h) / (f sin e), taken as a power of 2 (d0 = density / 1000, f = falloff / 1000)."""
    d0, f = s["Fog Density"] * 1e-3, s["Fog Height Falloff"] * 1e-3
    return 2 ** (-(d0 * 2 ** (-f * max(above_floor, 0.0))) / (f * math.sin(math.radians(elevation_deg))))


def global_fog() -> dict:
    """The fog of a weather with no file of ours (other worldspaces, any weather not ours): the nearest the feature's
    formula comes to a plain distance fog without fogging the sky. A level-uniform fog (falloff toward 0) fogs every sky
    pixel, as the sky ray's integral d / (f sin e) grows without bound; so the density matches vanilla SkyrimClear's
    visibility (90 % at its 80,000-unit day fog far) along the floor at sea level (height 0), and the falloff is the
    least, in steps of 0.05, that leaves 0.8 of the sky at 15 degrees from that floor."""
    density = round(math.log2(1 / (1 - OPACITY_AT_FAR)) / math.log(2) * 1000 / GLOBAL_FAR, 4)
    falloff = next(x / 100 for x in range(5, 201, 5)
                   if sky_transmittance({"Fog Density": density, "Fog Height Falloff": x / 100}, 15) >= SKY_MIN["fair_15deg"])
    return {"Fog Density": density, "Fog Height Falloff": falloff, "Fog Height": 0.0}


def global_files() -> list[dict]:
    meta = {"modName": "Argonia (new world)", "version": "walk5", "enabled": True}
    g = global_fog()
    ehf = {"enabled": 1, "useDynamicCubemaps": 0, "disableVanillaFog": 1, "respectVanillaFogFade": 1,
           "originalFogColorAmount": 1.0, "fogInscatteringColor": [0.0, 0.0, 0.0, 0.0],
           "inscatteringTint": [1.0, 1.0, 1.0, 0.0], "fogHeight": g["Fog Height"],
           "fogHeightFalloff": g["Fog Height Falloff"], "fogDensity": g["Fog Density"], "startDistance": 0.0, "directionalInscatteringAnisotropy": ANISOTROPY, "directionalInscatteringMultiplier": 1.0,
           "sunlightAttenuationAmount": 1.0, "volumetricFogEnabled": 0, "volumetricFogDistance": VOLUMETRIC_DISTANCE,
           "volumetricFogExtinctionScale": 1.0, "volumetricDirectionalScatteringIntensity": 1.0,
           "volumetricSkyLightingIntensity": 0.5,
           "_metadata": {**meta, "description": "Exponential Height Fog on, replacing the vanilla fog (kept, it paints the "
                         "sky pixels with the far fog colour: a flat veil). Our weathers set their own low fog per "
                         "weather (Weathers/); any other weather takes a fog as thick as vanilla's clear weather at sea "
                         "level, thinning upward. Off indoors (SceneSettings/InteriorOnly). No sky cubemap and no added "
                         "colour: the fog takes the weather's own fog colour."}}
    vl = {"ExteriorEnabled": True, "ExteriorQuality": 1, "InteriorEnabled": True, "InteriorQuality": 1,
          "_metadata": {**meta, "description": "Volumetric lighting outdoors: it sets the engine's "
                        "bEnableVolumetricLighting, so our weathers' volumetric lighting records draw shafts through "
                        "the canopy and the mist. Medium quality."}}
    return [{"path": f"{CS}/Overrides/Argonia_ExponentialHeightFog.json", "text": json.dumps(ehf, indent=1) + "\n"},
            {"path": f"{CS}/Overrides/Argonia_VolumetricLighting.json", "text": json.dumps(vl, indent=1) + "\n"},
            {"path": INTERIOR, "text": json.dumps(INTERIOR_OFF) + "\n"}]


def generate(spec: dict, fl: dict) -> list[dict]:
    """The row's files, in path order: the two global overrides, then one file per weather of the spec."""
    files = global_files()
    for w in spec["weathers"]:
        doc = {"_argonia": {"weather": w["edid"], "class": w["class"], "band": w["band"], "kind": w["kind"],
                            "region": w.get("region"), "look": w.get("look")},
               "featureSettings": {FEATURE: weather_settings(w, fl["floors"][w.get("region") or w["class"]])}}
        files.append({"path": weather_file(w["formid"]), "text": json.dumps(doc) + "\n"})   # one line: the manifest stays small
    files.append({"path": map_weather_file(), "text": json.dumps(
        {"_argonia": {"weather": MAP_WEATHER[2], "map": True}, "featureSettings": {FEATURE: map_settings()}}) + "\n"})
    return sorted(files, key=lambda f: f["path"])


def manifest_row(doc: dict) -> dict:
    hit = [m for m in doc["mods"] if m["id"] == ROW]
    if len(hit) != 1:
        raise SystemExit(f"mods/dependencies.json: {len(hit)} rows {ROW!r}")
    return hit[0]


def write(plugin: Path) -> int:
    spec = json.loads((plugin / "atmosphere.json").read_text())
    fl = floors(plugin)
    doc = json.loads(MANIFEST.read_text())
    row = manifest_row(doc)
    files = generate(spec, fl)
    bad = fog_failures({f["path"]: f["text"] for f in files}, fl)
    if bad:
        raise SystemExit(f"atmosphere_cs: {len(bad)} weathers fog the sky or the eye: " + "; ".join(bad[:5]))
    changed = row.get("files") != files
    row["files"] = files
    if changed:
        MANIFEST.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    print(f"atmosphere_cs: {len(parse_weathers({f['path']: f['text'] for f in files}))} weather files, floors {fl['floors']} (terrain {fl['build_id']}); "
          f"{'written' if changed else 'unchanged'}", file=sys.stderr)
    return 0


# ---- the read-back --------------------------------------------------------------------------------------------------

def in_range(name: str, v) -> bool:
    if name in RANGES:
        lo, hi = RANGES[name]
        return isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi
    if name in COLOURS:
        return isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) and x >= 0 for x in v)
    return name in FLAGS + ("__enabled",) and isinstance(v, bool)


def parse_weathers(files: dict[str, str]) -> dict[str, dict]:
    """{path: the whole file} of the per-weather files among `files` (path -> text)."""
    return {p: json.loads(t) for p, t in files.items() if p.lower().startswith(f"{CS}/Weathers/".lower())}


def esm_weathers(st: dict) -> dict[str, str]:
    """{the per-weather file's path, lower case: the weather's editor id} for each of our weathers in the ESM read back
    (`atmosphere.readback`): the editor id and local form id as the game loads them."""
    return {weather_file(int(r["FormKey"].split(":")[0], 16) & 0xFFFFFF).lower(): r["EditorID"]
            for r in st[ESM]["WTHR"] if (r.get("EditorID") or "").startswith("ANW_W_")}


def file_rows(want: dict[str, str], files: dict[str, str]) -> list[tuple[str, object, bool, str]]:
    """Rows over the row's files (path -> text) against the weathers of the ESM (path, lower case -> editor id): one
    file per weather, naming it, parsed back, in the feature's ranges; the veil guard; the interior switch; the sky."""
    rows = []
    want = {**want, map_weather_file().lower(): MAP_WEATHER[2]}   # the world map's own, warm haze (map_settings)
    docs = {p.lower(): d for p, d in parse_weathers(files).items()}
    got = {p: d["featureSettings"][FEATURE] for p, d in docs.items()}
    meta = {p: d.get("_argonia", {}) for p, d in docs.items()}
    miss, extra = sorted(set(want) - set(got)), sorted(set(got) - set(want))
    rows.append(("one height-fog file per weather of the ESM, at its form id, parsed back", f"{len(set(want) & set(got))}/{len(want)}",
                 not miss and not extra and bool(want), (f"missing {miss[:2]} " if miss else "") + (f"extra {extra[:2]}" if extra else "")))
    named = [p for p in set(want) & set(got) if meta[p].get("weather") != want[p]]
    rows.append(("each file names the weather the ESM has at that form id", len(named), not named, ", ".join(named[:2])))
    bad = [(p, k, v) for p, s in got.items() for k, v in s.items() if not in_range(k, v)]
    rows.append(("every per-weather value inside the feature's registered range", len(bad), not bad,
                 "; ".join(f"{p.rsplit('/', 1)[-1]} {k}={v}" for p, k, v in bad[:3])))
    off = [p for p, s in got.items() if s.get("__enabled") is not True]
    rows.append(("every per-weather block enabled (__enabled)", len(off), not off, ", ".join(off[:3])))
    veil = [p for p, s in got.items() if not meta[p].get("map") and (s.get("disableVanillaFog") is not True or s.get("Original Fog Color Amount") != 1.0
            or s.get("Fog Inscattering Color", [0, 0, 0, 0])[3] != 0 or s.get("Inscattering Cubemap Tint", [0, 0, 0, 0])[3] != 0)]
    rows.append(("veil guard: vanilla fog replaced, colour the weather's own (no added colour, no sky cubemap)", len(veil),
                 not veil, ", ".join(veil[:3])))
    noalb = [p for p, s in got.items() if "Volumetric Albedo" not in s]
    rows.append(("every weather states its volumetric albedo (no blend to white in a transition)", len(noalb), not noalb,
                 ", ".join(noalb[:2])))
    inner = json.loads(files.get(INTERIOR, "{}"))
    keys = [k for k in inner if not k.startswith("_")]
    rows.append(("indoors the height fog is off (SceneSettings/InteriorOnly: one setting, enabled 0)", inner or "missing",
                 inner.get("_feature") == FEATURE and keys == ["enabled"] and inner["enabled"] == 0, ""))
    zen = {p: sky_transmittance(s, 90) for p, s in got.items() if not meta[p].get("map")}   # the map shows no sky
    fair = {p: sky_transmittance(s, 15) for p, s in got.items() if meta[p].get("kind") in ("fair", "cloudy")}
    zmin, fmin = min(zen.values(), default=0), min(fair.values(), default=0)
    rows.append((f"sky at the zenith through the fog, every weather, >= {SKY_MIN['zenith']}", round(zmin, 3),
                 zmin >= SKY_MIN["zenith"], min(zen, key=zen.get, default="").rsplit("/", 1)[-1]))
    rows.append((f"sky at 15 deg in fair and cloudy weather, >= {SKY_MIN['fair_15deg']}", round(fmin, 3),
                 fmin >= SKY_MIN["fair_15deg"], min(fair, key=fair.get, default="").rsplit("/", 1)[-1]))
    by, kd = {}, {}
    for p, s in got.items():
        by.setdefault(meta[p].get("class"), []).append(s["Fog Density"])
        if meta[p].get("class") == "green-marsh":
            kd.setdefault(meta[p].get("kind"), []).append(s["Fog Density"])
    mean = {c: sum(v) / len(v) for c, v in by.items()}
    thick = min((mean[c] for c in ("blackwater-swamp", "green-marsh") if c in mean), default=0)
    thin = max((mean[c] for c in ("highland", "island", "coast-east", "coast-west") if c in mean), default=1)
    rows.append(("peat swamp and green marsh fog thicker than highland, coasts and islands (mean density)",
                 f"{thick:.3f} > {thin:.3f}", thick > thin, ""))
    kmean = {k: sum(v) / len(v) for k, v in kd.items()}
    ok = bool(kmean) and min(kmean.get("mist", 0), kmean.get("steam", 0)) > max(kmean.get("fair", 1), kmean.get("cloudy", 1))
    rows.append(("mist and steam weathers thicker than fair and cloudy (green marsh)",
                 {k: round(v, 3) for k, v in sorted(kmean.items())}, ok, ""))
    return rows


def sha_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def stack_rows(stack: Path, want: dict[str, str], files: dict[str, str]) -> list[tuple[str, object, bool, str]]:
    """Rows over the staged stack: the add-on and the files in the NewWorld profile only, the laid bytes the row's,
    the overrides winning there."""
    rows = []
    rec = {p: stack / f for p, f in (("NewWorld", "installed-NewWorld.json"), ("Argonia", "installed.json"))}
    if not all(f.exists() for f in rec.values()):
        return [("height fog staged (installed records)", "missing", False, f"no {', '.join(str(f) for f in rec.values() if not f.exists())}: stack.py stage")]
    nw, ar = (json.loads(rec[p].read_text())["files"] for p in ("NewWorld", "Argonia"))

    def key(p: str) -> str:
        return p.replace("/", "\\").lower()
    ini = key(ADDON_INI)
    rows.append(("height-fog add-on laid in NewWorld, by its row", nw.get(ini, ["-"])[0], nw.get(ini, ["-"])[0] == ROW, ""))
    ours_ar = sorted(k for k, v in ar.items() if v[0] == ROW)
    rows.append(("Argonia profile lays none of the height-fog row's files", len(ours_ar), not ours_ar, ", ".join(ours_ar[:3])))
    laid = {k for k, v in nw.items() if k.startswith(key(f"{CS}/Weathers/")) and v[0] == ROW}
    wk = {key(p) for p in want} | {key(map_weather_file())}
    rows.append(("a per-weather file laid in NewWorld for every weather of the ESM, no other", f"{len(wk & laid)}/{len(wk)}",
                 laid == wk and bool(wk), f"{len(wk - laid)} missing, {len(laid - wk)} extra" if laid != wk else ""))
    stale = []
    for p, t in files.items():
        disk = stack / "MO2/mods" / ROW / p
        h = sha_text(t)
        if nw.get(key(p), ["-", ""])[1] != h or not disk.exists() or hashlib.sha256(disk.read_bytes()).hexdigest() != h:
            stale.append(p)
    rows.append(("every file of the row laid with the generated bytes (record and staged file sha256)",
                 f"{len(files) - len(stale)}/{len(files)}", not stale and bool(files), ", ".join(stale[:2])))
    for name in ("Overrides/Argonia_ExponentialHeightFog.json", "Overrides/Argonia_VolumetricLighting.json"):
        k = key(f"{CS}/{name}")
        rows.append((f"{name}: NewWorld's from the height-fog row, Argonia's from community-shaders",
                     f"{nw.get(k, ['-'])[0]} / {ar.get(k, ['-'])[0]}",
                     nw.get(k, ["-"])[0] == ROW and ar.get(k, ["-"])[0] == "community-shaders", ""))
    rows.append(("the interior switch laid in NewWorld by the height-fog row", nw.get(key(INTERIOR), ["-"])[0],
                 nw.get(key(INTERIOR), ["-"])[0] == ROW, ""))
    staged = stack / "MO2/mods" / ROW / ADDON_INI
    ver = ""
    if staged.exists():
        for ln in staged.read_text(errors="replace").splitlines():
            if ln.strip().lower().startswith("version"):
                ver = ln.split("=", 1)[1].strip()
    rows.append((f"add-on version is the one Community Shaders 1.9.1 requires ({ADDON_VERSION})", ver or "-", ver == ADDON_VERSION, str(staged) if not ver else ""))
    return rows


def readback(plugin: Path) -> dict:
    """The ESM's atmosphere records read back (atmosphere.readback), reusing its file when newer than the ESM."""
    from tools.newworld import atmosphere
    f, esm = plugin / "atmosphere-readback.json", plugin / ESM
    if f.exists() and esm.exists() and f.stat().st_mtime > esm.stat().st_mtime:
        return json.loads(f.read_text())
    return atmosphere.readback(plugin)[0]


def rows(plugin: Path, stack: Path | None = None) -> list[tuple[str, object, bool, str]]:
    """The verifier's rows: the weathers the built ESM holds, the manifest row's files read back against them, the
    row as the generator's output, the stack."""
    spec = json.loads((plugin / "atmosphere.json").read_text())
    row = manifest_row(json.loads(MANIFEST.read_text()))
    files = {f["path"]: f["text"] for f in row.get("files", [])}
    try:
        want = esm_weathers(readback(plugin))
    except Exception as e:  # noqa: BLE001 - a row that cannot be measured is a FAIL naming why
        return [("our weathers read back from the ESM", "unmeasured", False, f"{type(e).__name__}: {str(e)[:200]}")]
    out = file_rows(want, files)
    try:
        fl = floors(plugin)
        bad = fog_failures(files, fl)
        out.append(("no weather fogs the sky (straight up, at 15 degrees) or the eye over a built place's wet ground",
                    len(bad), not bad, "; ".join(bad[:3])))
        fresh = generate(spec, fl)
        same = fresh == row.get("files")
        out.append(("the manifest row's files are the generator's for this spec and terrain", same, same,
                    "" if same else "run python3 -m tools.newworld.atmosphere_cs write, then stack.py stage"))
    except (OSError, RuntimeError, KeyError) as e:
        out.append(("the manifest row's files are the generator's for this spec and terrain", "unmeasured", False, str(e)[:200]))
    if stack is not None:
        out += stack_rows(stack, want, files)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("write", "check"))
    ap.add_argument("--plugin", type=Path, default=REPO / "out/newworld/plugin")
    ap.add_argument("--stack", type=Path, default=Path.home() / ".argonia/stack")
    a = ap.parse_args(argv)
    if a.cmd == "write":
        return write(a.plugin)
    bad = 0
    for req, v, ok, det in rows(a.plugin, a.stack):
        print(f"{'PASS' if ok else 'FAIL'}  {req}: {v}" + (f"  ({det})" if det else ""))
        bad += not ok
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
