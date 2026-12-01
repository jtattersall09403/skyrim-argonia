"""The gap between the music and the background sound, Skyrim's and ours (docs/design/music.md "Music over the soundscape").

    python3 -m tools.newworld.music.gap skyrim        measure Skyrim's gap per kind of region -> newworld/sources/music/skyrim_gap.json
    python3 -m tools.newworld.music.gap check [dir]   every mix of the explorer (dir/mix/manifest.json, default out/music-explorer)
                                                      against the rule; exit 1 when a mix is outside it

Both sides are measured the same way, as combos.py mixes them: the engine's category gains (music -10.0 dB, region sound
-1.8 dB), each descriptor's static attenuation, a one-shot rolled once a second against its chance, and BS.1770 integrated
loudness (gated, so a one-shot is measured while it sounds). Three numbers per mix:
  bed gap      the music's loudness less the looping layers' together (the background that never stops)
  call gap     the music's loudness less the loudest one-shot layer's (a call heard now and then)
Skyrim's are measured on its own regions in fair weather at 13:00 with each region's own exploring music
(its day tracks, as the game plays them, at their files' level). The rule: a mix's bed gap is at least Skyrim's bed gap
for its kind less TOL_BED, and its call gap at least Skyrim's call gap for its kind less TOL_CALL (no call louder against
the music than Skyrim lets its own be). A quieter bed than Skyrim's passes. The coast's waves are sound markers in
Skyrim, heard near the shore only, so its bed is measured twice: inland (the wind) and on the beach beside a marker.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools.newworld import soundscape_mix as M  # noqa: E402
from tools.newworld.music import combos as C  # noqa: E402
from tools.newworld.music import soundtrack as T  # noqa: E402

OUT = REPO / "newworld/sources/music/skyrim_gap.json"
TOL_BED, TOL_CALL = 2.0, 2.0
# the kinds of Skyrim region measured, and which of our atmosphere classes each stands for
SKYRIM = {"marsh": "WeatherTundraMarsh", "forest": "WeatherPineForest", "fall-forest": "WeatherFallForest",
          "tundra": "WeatherTundra", "coast": "WeatherCoast", "mountain": "WeatherMountains", "town": "AudioExtTundraCity"}
KIND_OF_CLASS = {"blackwater-swamp": "marsh", "green-marsh": "marsh", "river-corridor": "marsh", "rainforest": "marsh",
                 "highland": "mountain", "coast-east": "coast", "coast-south": "coast", "coast-west": "coast", "island": "coast"}
# the bed Skyrim's region of each kind plays at chance 1, kept at its level while anything else can give way
OWN_BED = {"marsh": "Skyrim.esm:AMBrWindBedMarshLP", "coast": "Skyrim.esm:AMBrWindBedCoastLP",
           "mountain": "Skyrim.esm:AMBrWindBedMountainsLP", "town": None}
WAVES = "Skyrim.esm:AMBWaterCoastWavesLPSD"   # the near waves' marker sound (SOMStereoRad04000: full to 150 units, silent at 4,000)
CACHE = Path.home() / ".argonia/cache/skyrim-gap"


def _plugin(*a, capture=True):
    import os
    env = dict(os.environ, DOTNET_ROOT=str(Path.home() / ".dotnet"), PATH=f"{Path.home() / '.dotnet'}:{os.environ['PATH']}")
    b = REPO / "out/tools/ArgoniaPlugin"
    if not (b / "ArgoniaPlugin.dll").exists():
        subprocess.run(["dotnet", "build", "-c", "Release", "-o", str(b), str(REPO / "tools/ArgoniaPlugin"), "-v", "q", "-nologo"],
                       check=True, env=env, capture_output=True)
    return subprocess.run(["dotnet", str(b / "ArgoniaPlugin.dll"), *a], check=True, env=env, capture_output=capture, text=True).stdout


def study() -> tuple[dict, dict]:
    CACHE.mkdir(parents=True, exist_ok=True)
    st, cal = CACHE / "study.json", CACHE / "cal.json"
    if not st.exists():
        _plugin("sound", "study", str(st), str(M.DATA), "Skyrim.esm", "Update.esm")
    if not cal.exists():
        cal.write_text(_plugin("soundcal", str(M.DATA), "Skyrim.esm", "Update.esm"))
    return json.loads(st.read_text()), json.loads(cal.read_text())


def music_lufs(cal: dict, mtype: str) -> tuple[float, list]:
    """The day tracks of a music type (not night, not the silent spacers) at their files' level: the power mean of their
    integrated loudness, and each track's."""
    import math
    tracks = {t["EditorID"]: t for t in cal["music_tracks"]}
    mt = next(t for t in cal["music_types"] if t["EditorID"] == mtype)
    names = sorted({n for n in mt["Tracks"] if not n.startswith("_") and "Night" not in n})
    out = []
    for n in names:
        path = (tracks[n].get("TrackFilename") or {}).get("DataRelativePath", {}).get("Path")
        if not path:
            continue
        f = CACHE / "music" / (n + ".xwm")
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            for ext in (".xwm", ".wav"):
                try:
                    _plugin("asset", path.rsplit(".", 1)[0] + ext, str(f), str(M.DATA / "Skyrim.esm"))
                    break
                except subprocess.CalledProcessError:
                    continue
        if f.exists():
            out.append((n, T.loudness(f)[0]))
    p = 10 * math.log10(sum(10 ** (v / 10) for _, v in out) / len(out))
    return round(p, 1), out


def region_entries(st: dict, edid: str) -> list[dict]:
    allv = {a["edid"]: a for a in st["all"]}
    reg = next(r for r in st["regions"] if r["edid"] == edid and r["plugin"] == "Skyrim.esm")
    out = []
    for s in reg["sounds"]:
        if "Pleasant" not in s["flags"]:
            continue
        own = M.hours_of(allv.get(s["sound"].split(":")[1], {}).get("time", ""))
        if own and not M.in_span(13.0, *own):   # as heard at one moment of the day: a descriptor whose own half hour is not 13:00 is silent
            continue
        out.append({"src": s["sound"], "chance": s["chance"], "layer": "bed", "ours": False})
    return reg, out


def split(st_: dict, src: dict, entries: list) -> dict:
    """{bed, call, calls: {src: lufs}} of a set of stems: the loops summed, and each one-shot on its own."""
    loops = [v for s, v in st_.items() if v is not None and not s.startswith("music:") and (src.get(s, {}).get("loop") or
             next((e["chance"] >= 1 for e in entries if e["src"] == s), False))]
    calls = {s: C.level(v) for s, v in st_.items() if v is not None and not s.startswith("music:") and not any(v is x for x in loops)}
    calls = {s: v for s, v in calls.items() if v is not None}
    return {"bed": C.level(sum(loops)) if loops else None, "calls": calls, "call": max(calls.values()) if calls else None}


def skyrim() -> dict:
    st, cal = study()
    regs = {}
    for kind, edid in SKYRIM.items():
        reg, ents = region_entries(st, edid)
        regs[kind] = (reg, ents)
    want = [{"entries": e + [{"src": WAVES, "chance": 1, "layer": "bed", "ours": False}]} for _, e in regs.values()]
    src = M.fetch_sources(want)
    out = {"about": __doc__.split("\n\n")[0], "kinds": {}}
    for kind, (reg, ents) in regs.items():
        mtype = (reg.get("music") or "Skyrim.esm:MUSTownTest").split(":")[1] if kind != "town" else "MUSTownTest"
        mus, tracks = music_lufs(cal, mtype)
        heard = round(mus + C.MUSIC_CATEGORY_DB, 1)
        c = {"entries": ents, "music": None}
        st_ = stems(c, src)
        sp = split(st_, src, ents)
        row = {"region": reg["edid"], "music_type": mtype, "music_file_lufs": mus, "tracks": dict(tracks),
               "music_heard": heard, "bed_heard": sp["bed"], "bed_gap": None if sp["bed"] is None else round(heard - sp["bed"], 1),
               "call_heard": sp["call"], "call_gap": None if sp["call"] is None else round(heard - sp["call"], 1),
               "calls": sp["calls"]}
        if kind == "coast":
            st2 = stems({"entries": ents + [{"src": WAVES, "chance": 1, "layer": "bed", "ours": False}], "music": None}, src)
            b2 = split(st2, src, ents + [{"src": WAVES, "chance": 1}])["bed"]
            row["bed_on_the_beach"], row["bed_gap_on_the_beach"] = b2, round(heard - b2, 1)
        out["kinds"][kind] = row
        print(kind, row["music_heard"], row["bed_heard"], row["bed_gap"], row["call_gap"], flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    return out


def stems(c: dict, src: dict) -> dict:
    """combos.stems without the music (Skyrim's side), seeded the same way."""
    return {k: v for k, v in C.stems({**c, "music": c.get("music") or "__none__"}, src, "skyrim-gap", with_music=False, our_levels=False).items()}


def rule() -> dict:
    """kind -> (minimum bed gap, minimum call gap)."""
    k = json.loads(OUT.read_text())["kinds"]
    return {kind: (round(r["bed_gap"] - TOL_BED, 1), round(r["call_gap"] - TOL_CALL, 1)) for kind, r in k.items()}


def kind_of(region: str) -> str:
    cls = {k: v[0] for k, v in json.loads(M.S.ATMOS.read_text())["regions"].items()}[region]
    return KIND_OF_CLASS[cls]


def levels_of(m: dict) -> tuple:
    """(music, bed, loudest call, its sound) of a mix from its manifest's layers: the loops' levels summed in power (each
    plays throughout, so the sum is their level together), and the loudest one-shot."""
    import math
    mus = next(l["lufs_in_mix"] for l in m["layers"] if l["layer"] == "music")
    loops = [l["lufs_in_mix"] for l in m["layers"] if l["layer"] != "music" and l["loop"] and l["lufs_in_mix"] is not None]
    calls = [l for l in m["layers"] if l["layer"] != "music" and not l["loop"] and l["lufs_in_mix"] is not None]
    bed = round(10 * math.log10(sum(10 ** (v / 10) for v in loops)), 1) if loops else None
    top = max(calls, key=lambda l: l["lufs_in_mix"]) if calls else None
    return mus, bed, top and top["lufs_in_mix"], top and top["src"]


def check(man: dict) -> list[dict]:
    """One row per mix: its gaps against the rule for its region's kind (a city or town mix by the town's)."""
    R = rule()
    rows = []
    for name, m in sorted(man.items()):
        kind = "town" if m["kind"] in ("city", "town") else kind_of(m["region"])
        mus, bed, call, csrc = levels_of(m)
        bg = None if bed is None else round(mus - bed, 1)
        cg = None if call is None else round(mus - call, 1)
        ok = (bg is None or bg >= R[kind][0]) and (cg is None or cg >= R[kind][1] or m["kind"] == "combat")
        rows.append({"mix": name, "kind": kind, "bed_gap": bg, "call_gap": cg, "min_bed_gap": R[kind][0], "min_call_gap": R[kind][1],
                     "loudest_call": csrc, "music": mus, "bed": bed, "call": call, "ok": ok})
    return rows


def solve(man: dict, step: float = 0.5, cap: float = 30.0) -> tuple[dict, dict]:
    """The least change that brings every mix inside the rule: while a mix fails, the loudest layer of what fails (the
    bed's loudest loop, or the loudest call) is set `step` dB quieter everywhere it plays (one descriptor, one level, as
    Bethesda sets a sound). Read from the manifest's measured layers (`attenuated`: the mixes were made with the levels
    already set, so only the change since counts), the layers the soundscape no longer holds left out. Returns (load
    order's sound -> dB its copy adds, piece id -> its static attenuation)."""
    import math
    from tools.newworld import soundscape as S
    P, LV = S.pieces(), S.levels()
    cur = {c["name"]: {e["src"] for e in c["entries"]} for c in C.combos()}
    R = rule()
    add: dict[str, float] = {}

    def lv(m, l):
        made = m.get("levels", {}).get(l["src"], 0)     # what the mix was made with
        want = add.get(l["src"], 0)
        return l["lufs_in_mix"] - (want - made)
    # start from what is set now
    for s_, v in LV.items():
        add[s_] = v
    for pid, p in P.items():
        if p.get("layer") != "alarm":
            add[f"piece:{pid}"] = float(p.get("attenuation_db") or 0)
    for _ in range(4000):
        worst = None
        for name, m in man.items():
            if name not in cur:
                continue
            kind = "town" if m["kind"] in ("city", "town") else kind_of(m["region"])
            # the music as the pack builds it now (a mix made at another target moves by the difference)
            mus = next(l["lufs_in_mix"] for l in m["layers"] if l["layer"] == "music") + T.TARGET_LUFS - m.get("music_target", -23.0)
            lay = [l for l in m["layers"] if l["layer"] != "music" and l["src"] in cur[name] and l["lufs_in_mix"] is not None]
            loops = [l for l in lay if l["loop"]]
            calls = [l for l in lay if not l["loop"]]
            bed = 10 * math.log10(sum(10 ** (lv(m, l) / 10) for l in loops)) if loops else -99
            if mus - bed < R[kind][0] - 1e-9:
                # Skyrim's own bed of the kind (its wind) stays at Skyrim's level while another loop can give way
                own = OWN_BED.get(kind)
                worst = max(loops, key=lambda l: (l["src"] != own, lv(m, l)))["src"]
            elif m["kind"] != "combat" and calls:
                top = max(calls, key=lambda l: lv(m, l))
                if mus - lv(m, top) < R[kind][1] - 1e-9:
                    worst = top["src"]
            if worst:
                break
        if worst is None:
            break
        add[worst] = add.get(worst, 0) + step
        if add[worst] > cap:
            raise SystemExit(f"{worst} would need more than {cap} dB in {name}: a rule or a layer is wrong")
    load = {s_: a for s_, a in sorted(add.items()) if not s_.startswith("piece:") and a}
    pieces = {s_[6:]: a for s_, a in sorted(add.items()) if s_.startswith("piece:")}
    return load, pieces


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["skyrim"]:
        skyrim()
    elif a[:1] == ["solve"]:
        d = Path(a[1]) if len(a) > 1 else REPO / "out/music-explorer"
        load, pieces = solve(json.loads((d / "mix/manifest.json").read_text()))
        print(json.dumps({"sounds": load, "pieces": pieces}, indent=1))
    elif a[:1] == ["check"]:
        d = Path(a[1]) if len(a) > 1 else REPO / "out/music-explorer"
        rows = check(json.loads((d / "mix/manifest.json").read_text()))
        for r in sorted(rows, key=lambda r: (r["ok"], r["bed_gap"] or 99)):
            print(f"{'ok  ' if r['ok'] else 'FAIL'} {r['mix']:36} {r['kind']:8} bed gap {r['bed_gap']} (min {r['min_bed_gap']}) "
                  f"call gap {r['call_gap']} (min {r['min_call_gap']}) {r['loudest_call'] or ''}")
        bad = sum(not r["ok"] for r in rows)
        print(f"{len(rows) - bad} of {len(rows)} mixes inside the rule")
        sys.exit(1 if bad else 0)
    else:
        sys.exit(__doc__)
