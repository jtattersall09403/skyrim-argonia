"""Community Shaders' height fog for the new world (tools/newworld/atmosphere_cs.py): the per-weather file names and
blocks, the ranges, the veil guard, the sky through the fog, the manifest row and the profile split."""
from __future__ import annotations

import json
import math

import pytest

from tools.newworld import atmosphere as A
from tools.newworld import atmosphere_cs as C

# ExponentialHeightFog::Settings' JSON names in Community Shaders 1.9.1 (NLOHMANN_DEFINE_TYPE_NON_INTRUSIVE_WITH_DEFAULT)
SETTINGS = {"enabled", "useDynamicCubemaps", "startDistance", "fogHeight", "fogHeightFalloff", "fogDensity",
            "directionalInscatteringMultiplier", "directionalInscatteringAnisotropy", "inscatteringTint",
            "cubemapMipLevel", "sunlightAttenuationAmount", "respectVanillaFogFade", "disableVanillaFog",
            "fogInscatteringColor", "originalFogColorAmount", "volumetricFogEnabled", "volumetricGridPixelSize",
            "volumetricGridSizeZ", "volumetricFogDistance", "volumetricFogStartDistance",
            "volumetricFogNearFadeInDistance", "volumetricFogExtinctionScale", "volumetricFogScatteringDistribution",
            "volumetricFogAlbedo", "volumetricFogEmissive", "volumetricDirectionalScatteringIntensity",
            "volumetricShadowBias", "volumetricDepthDistributionScale", "volumetricSkyLightingIntensity",
            "volumetricHistoryWeight", "volumetricHistoryMissSampleCount", "volumetricSampleJitterMultiplier",
            "volumetricUpsampleJitterMultiplier", "volumetricLocalLightScatteringIntensity"}


def weather(formid, cls, kind, far, band="middle"):
    return {"formid": formid, "edid": f"ANW_W_{A.camel(cls)}_{band.capitalize()}_{kind.capitalize()}", "kind": kind,
            "class": cls, "band": band, "set": {"FogDistanceDayFar": far, "FogNearColor.Day": [143, 153, 118]}}


SPEC = {"weathers": [weather(0x80520 + k, "green-marsh", kind, far)
                     for k, (kind, far) in enumerate([("fair", 48000), ("cloudy", 60000), ("mist", 15000),
                                                      ("rain", 9000), ("storm", 15000), ("steam", 12750)])]
        + [weather(0x80568 + k, "highland", kind, far)
           for k, (kind, far) in enumerate([("fair", 80000), ("cloudy", 100000), ("mist", 25000),
                                            ("rain", 15000), ("storm", 25000), ("steam", 21250)])]}
FLOORS = {"build_id": "t", "floors": {"green-marsh": 210, "highland": 1220}}
WANT = {C.weather_file(w["formid"]).lower(): w["edid"] for w in SPEC["weathers"]}   # as the ESM read back gives it


def test_the_weather_file_is_named_as_community_shaders_keys_it():
    # Util::GetFormFileKey: "0x" + local form id (hex, upper, unpadded) + "~" + the defining plugin
    assert C.weather_file(0x080508) == "SKSE/Plugins/CommunityShaders/Weathers/0x80508~ArgoniaNewWorld.esm.json"
    assert C.weather_file(0x0B0805DA) == "SKSE/Plugins/CommunityShaders/Weathers/0x805DA~ArgoniaNewWorld.esm.json"


def test_generate_is_deterministic_and_reads_back_green():
    files = C.generate(SPEC, FLOORS)
    assert files == C.generate(SPEC, FLOORS)
    assert [f["path"] for f in files] == sorted(f["path"] for f in files)
    assert len(files) == 3 + len(SPEC["weathers"]) + 1   # and the world map's own
    rows = C.file_rows(WANT, {f["path"]: f["text"] for f in files})
    assert all(ok for _, _, ok, _ in rows), [r for r in rows if not r[2]]


def test_file_rows_judge_against_the_esm_not_the_generator():
    files = {f["path"]: f["text"] for f in C.generate(SPEC, FLOORS)}
    moved = {C.weather_file(0x80700).lower() if k == C.weather_file(0x80520).lower() else k: v for k, v in WANT.items()}
    assert not dict((r[0], r[2]) for r in C.file_rows(moved, files))[
        "one height-fog file per weather of the ESM, at its form id, parsed back"]
    renamed = dict(WANT, **{C.weather_file(0x80520).lower(): "ANW_W_Other"})
    assert not dict((r[0], r[2]) for r in C.file_rows(renamed, files))["each file names the weather the ESM has at that form id"]
    no_inside = {k: v for k, v in files.items() if k != C.INTERIOR}
    assert not all(r[2] for r in C.file_rows(WANT, no_inside))


def test_esm_weathers_reads_editor_id_and_local_form_id():
    st = {C.ESM: {"WTHR": [{"FormKey": "080520:ArgoniaNewWorld.esm", "EditorID": "ANW_W_GreenMarsh_Middle_Fair"},
                           {"FormKey": "000800:ArgoniaNewWorld.esm", "EditorID": "SomethingElse"}]}}
    assert C.esm_weathers(st) == {C.weather_file(0x80520).lower(): "ANW_W_GreenMarsh_Middle_Fair"}


def test_the_interior_switch_is_one_setting_off():
    inner = json.loads(next(f["text"] for f in C.global_files() if f["path"] == C.INTERIOR))
    assert C.INTERIOR.startswith("SKSE/Plugins/CommunityShaders/SceneSettings/InteriorOnly/")
    assert inner == {"_feature": "ExponentialHeightFog", "enabled": 0}
    assert [k for k in inner if not k.startswith("_")] == ["enabled"] and "enabled" in SETTINGS


def test_the_global_fog_is_vanilla_clears_visibility_with_the_sky_kept():
    g = C.global_fog()
    assert 1 - shader_transmittance(g, 0, C.GLOBAL_FAR, 0) == pytest.approx(0.9, abs=2e-3)
    assert C.sky_transmittance(g, 15) >= C.SKY_MIN["fair_15deg"]
    assert C.sky_transmittance(dict(g, **{"Fog Height Falloff": g["Fog Height Falloff"] - 0.05}), 15) < C.SKY_MIN["fair_15deg"]
    assert all(C.in_range(k, v) for k, v in g.items())


def test_each_block_is_the_features_own_names_and_ranges():
    for f in [f for f in C.generate(SPEC, FLOORS) if "/Weathers/" in f["path"] and f["path"] != C.map_weather_file()]:
        doc = json.loads(f["text"])
        s = doc["featureSettings"]["ExponentialHeightFog"]
        assert s["__enabled"] is True and s["disableVanillaFog"] is True
        assert all(C.in_range(k, v) for k, v in s.items()), s
        assert s["Fog Height Falloff"] == 2.0 and s["Fog Height"] in (210.0, 1220.0)
        assert s["volumetricFogEnabled"] == (doc["_argonia"]["kind"] in ("fair", "cloudy", "steam"))
        assert len(s["Volumetric Albedo"]) == 4   # in every weather: no blend to the white default


def test_ranges_reject_out_of_range_and_unknown_values():
    assert not C.in_range("Fog Density", 1.5)
    assert not C.in_range("Fog Height Falloff", 30.0)   # round 4's falloff, 15x the documented cap
    assert not C.in_range("Fog Density", True)
    assert not C.in_range("Made Up", 1.0)
    assert C.in_range("volumetricFogEnabled", False)


def shader_transmittance(s, cam_over_floor, length, dz):
    """ExponentialHeightFog.hlsli GetExponentialHeightFogInternal (no start distance, no volumetric): exp2(-integral)."""
    f, d = s["Fog Height Falloff"] * 1e-3, s["Fog Density"] * 1e-3
    origin = d * 2 ** (-f * max(cam_over_floor, 0))
    fall = f * dz
    li = (1 - 2 ** -fall) / fall if abs(fall) > 0.01 else 0.69314718056 - 0.24022650695 * fall
    return 2 ** -(origin * li * length)


def test_density_follows_the_region_kind_and_weather_and_never_fogs_the_sky():
    from tools.newworld import looks
    s = {w["edid"]: C.weather_settings(w, 0) for w in SPEC["weathers"]}
    gm, hl = "ANW_W_GreenMarsh_Middle_", "ANW_W_Highland_Middle_"
    assert s[gm + "Mist"]["Fog Density"] > s[gm + "Fair"]["Fog Density"]
    assert s[gm + "Steam"]["Fog Density"] > s[gm + "Cloudy"]["Fog Density"]
    for k in ("Fair", "Mist", "Steam"):
        assert s[gm + k]["Fog Density"] > 2 * s[hl + k]["Fog Density"]
    for look in looks.LOOKS:   # the densest weather of every look still shows the sky
        for cid in looks.FOG_CLASS:
            for kind in looks.FOG_KIND:
                d = {"Fog Density": looks.fog_density(look, cid, kind), "Fog Height Falloff": C.FALLOFF}
                assert C.sky_transmittance(d, 90) >= looks.FOG_ZENITH_MIN - 1e-9
                assert C.sky_transmittance(d, 15) >= looks.FOG_LOW_MIN


def test_fog_failures_catch_a_sky_fill_and_a_fog_over_the_eye():
    from tools.newworld import looks
    fl = {"floors": FLOORS["floors"], "places": {"weir": {"region": "green-marsh", "wet": 600.0}}}
    files = {f["path"]: f["text"] for f in C.generate(SPEC, fl)}
    assert C.fog_failures(files, fl) == []
    # the November fog at Reed-Sill: density 0.447, floor 190 over ground at 56
    p = C.weather_file(0x80522)
    doc = json.loads(files[p])
    doc["_argonia"]["region"] = "green-marsh"
    doc["featureSettings"][C.FEATURE].update({"Fog Density": 0.447, "Fog Height": 190.0})
    bad = C.fog_failures(dict(files, **{p: json.dumps(doc)}), dict(fl, places={"weir": {"region": "green-marsh", "wet": 56.0}}))
    assert any("straight up" in b for b in bad) and any("15 degrees" in b for b in bad) and any("eye height" in b for b in bad)
    assert looks.fog_through(0.447, 90) < looks.FOG_ZENITH_MIN


def test_sky_transmittance_is_the_shaders_line_integral():
    s = {"Fog Density": 0.3, "Fog Height Falloff": 2.0}
    e, L = math.radians(15), 400000.0   # a sky pixel: a ray to the far plane
    for over in (0.0, 500.0):
        want = shader_transmittance(s, over, L, L * math.sin(e))
        assert C.sky_transmittance(s, 15, above_floor=over) == pytest.approx(want, rel=1e-6)
    assert C.sky_transmittance(s, 90) > C.sky_transmittance(s, 15)
    assert C.sky_transmittance(s, 15, above_floor=500) > C.sky_transmittance(s, 15)


def test_the_global_overrides_are_the_features_settings_and_replace_the_play_rows():
    g = {f["path"]: json.loads(f["text"]) for f in C.global_files()}
    ehf = g["SKSE/Plugins/CommunityShaders/Overrides/Argonia_ExponentialHeightFog.json"]
    assert set(ehf) - {"_metadata"} <= SETTINGS
    assert ehf["enabled"] == 1 and ehf["disableVanillaFog"] == 1 and ehf["useDynamicCubemaps"] == 0
    assert ehf["inscatteringTint"][3] == 0 and ehf["fogInscatteringColor"][3] == 0
    vl = g["SKSE/Plugins/CommunityShaders/Overrides/Argonia_VolumetricLighting.json"]
    assert vl["ExteriorEnabled"] is True
    doc = json.loads(C.MANIFEST.read_text())
    play = {f["path"] for f in next(m for m in doc["mods"] if m["id"] == "community-shaders")["files"]}
    assert set(g) - {C.INTERIOR} <= play   # the same paths, so the newworld row's copies win in its profile only


def test_the_manifest_row_is_newworld_only_and_whole():
    from tools.newworld import looks
    doc = json.loads(C.MANIFEST.read_text())
    ids = [m["id"] for m in doc["mods"]]
    row = C.manifest_row(doc)
    assert row["profile"] == "newworld" and row["source"]["tag"] == "v1.9.1" and row["pick"] == ["Shaders"]
    assert ids.index(C.ROW) > ids.index("community-shaders")
    cs = next(m for m in doc["mods"] if m["id"] == "community-shaders")
    assert cs["version"] == "1.9.1"
    cls = json.loads((A.SRC / "classes.json").read_text())
    ident = json.loads((A.REPO / "newworld/sources/identity/regions.json").read_text())["regions"]
    weathers = [f for f in row["files"] if "/Weathers/" in f["path"]]
    # the world map's own weather (2b8dce984) is one file beside the regions' sets, marked "map"
    maps = [f for f in weathers if json.loads(f["text"])["_argonia"].get("map")]
    assert len(maps) == 1
    weathers = [f for f in weathers if f not in maps]
    assert len(weathers) == len(ident) * len(cls["kinds"]) * len(looks.LOOKS)   # each region its own weather set in each look
    for f in weathers:
        meta = json.loads(f["text"])["_argonia"]
        rid = next(r for r in ident if A.camel(r) == meta["weather"].split("_")[2])
        look = meta["look"]
        formid = A.look_ids(look)["WTHR"] + ident[rid]["slot"] * 8 + cls["kinds"].index(meta["kind"])   # atmosphere.py's fixed ids per look
        assert f["path"] == C.weather_file(formid)
        tag = "" if look == looks.DEFAULT else f"_{look}"
        assert meta["weather"] == f"ANW_W_{A.camel(rid)}_{meta['kind'].capitalize()}{tag}"
        block = json.loads(f["text"])["featureSettings"]["ExponentialHeightFog"]
        assert all(C.in_range(k, v) for k, v in block.items())


def test_stack_rows_split_the_profiles_and_read_the_laid_bytes(tmp_path):
    def key(p):
        return p.replace("/", "\\").lower()
    files = {f["path"]: f["text"] for f in C.generate(SPEC, FLOORS)}
    mods = tmp_path / "MO2/mods" / C.ROW
    for p, t in files.items():
        (mods / p).parent.mkdir(parents=True, exist_ok=True)
        (mods / p).write_text(t)
    ini = mods / C.ADDON_INI
    ini.parent.mkdir(parents=True)
    ini.write_text("[Info]\nVersion = 1-3-2\nUnreleased = True\n")
    nw = {key(C.ADDON_INI): [C.ROW, "h"], **{key(p): [C.ROW, C.sha_text(t)] for p, t in files.items()}}
    ov = [key(f"{C.CS}/Overrides/{n}") for n in ("Argonia_ExponentialHeightFog.json", "Argonia_VolumetricLighting.json")]
    ar = {k: ["community-shaders", "h"] for k in ov}
    (tmp_path / "installed-NewWorld.json").write_text(json.dumps({"files": nw}))
    (tmp_path / "installed.json").write_text(json.dumps({"files": ar}))
    rows = C.stack_rows(tmp_path, WANT, files)
    assert all(ok for _, _, ok, _ in rows), [r for r in rows if not r[2]]
    p = next(iter(WANT))
    (mods / next(x for x in files if x.lower() == p)).write_text("{}")   # a laid file not the generated bytes
    assert not all(ok for _, _, ok, _ in C.stack_rows(tmp_path, WANT, files))
    (mods / next(x for x in files if x.lower() == p)).write_text(files[next(x for x in files if x.lower() == p)])
    (tmp_path / "installed.json").write_text(json.dumps({"files": {**ar, key(C.ADDON_INI): [C.ROW, "h"]}}))
    assert not all(ok for _, _, ok, _ in C.stack_rows(tmp_path, WANT, files))


def test_the_map_has_a_warm_haze_the_ground_shows_through():
    """The world map's own weather file (owner, #128): Skyrim's map weather by its key, a warm colour, the ground kept
    to MAP_SEEN at the highest camera and more at the lowest, every value in the feature's ranges."""
    f = next(f for f in C.generate(SPEC, FLOORS) if f["path"] == C.map_weather_file())
    assert f["path"].endswith("/Weathers/0xA6858~Skyrim.esm.json")
    s = json.loads(f["text"])["featureSettings"]["ExponentialHeightFog"]
    assert all(C.in_range(k, v) for k, v in s.items()), s
    r, g, b, _ = s["Fog Inscattering Color"]
    assert g > r > b                           # green, never white or Skyrim's cool blue
    assert s["Original Fog Color Amount"] == 0.0 and C.MAP_SEEN == 0.85 and C.MAP_HAZE == [0.52, 0.64, 0.46, 1.0]
    lo, hi, pitch = C.MAP_CAMERA
    seen = lambda h: 2 ** (-s["Fog Density"] * 1e-3 * h / math.sin(math.radians(pitch)))  # noqa: E731
    assert seen(hi) == pytest.approx(C.MAP_SEEN, abs=0.01) and seen(lo) > 0.9
