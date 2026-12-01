"""Preview mixes of the soundscape, made from the same spec the game's records are built from
(newworld/sources/soundscape/regions.json, sound_beds.json, soundscape/pieces.json; docs/design/soundscape.md
"Listening"). One mix per region and period, rain variants for a few wet regions, and one alarm-call example per voice.

    python3 -m tools.newworld.soundscape_mix render [--out DIR]   render what changed (default ~/.argonia/listen); then
                                                                  the Listen page (index.html) and the music beside it
    python3 -m tools.newworld.soundscape_mix plan                 list each mix, its key and whether it is current

Every mix is keyed by what goes into it (its entries, their files' sizes, our pieces' kept takes, the tool's version);
a mix whose key is unchanged is not rendered again. Rendering is deterministic (a seed from the key).

The mixes hold Skyrim's and the mods' own sounds, so they are kept on our own machine and served only by the place
studio's Listen page (owner-only), never published (decision 0003). The load order's files are read from the game
by `ArgoniaPlugin soundfiles` into a local cache.

How a mix is made: 50 seconds, stereo 44.1 kHz, MP3 at 96 kbit/s. A looping descriptor plays throughout; a one-shot
is rolled once a second against its region chance, and each one-shot layer sounds at least once so it can be heard
in a short preview. Our pieces are set to their target loudness (soundscape.py LEVELS); the load order's sounds play
at their authors' level less the descriptor's static attenuation. Pleasant weather unless the mix is a rain variant
(then the entries flagged Rainy).
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import subprocess
import sys
from pathlib import Path

from tools.newworld import soundscape as S

REPO = S.REPO
VERSION = "2"
SECONDS, SR = 50, 44100
CACHE = Path.home() / ".argonia/cache/listen"
OUT = Path(os.environ.get("ARGONIA_LISTEN", Path.home() / ".argonia/listen"))
DATA = Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home() / "games/skyrimse")) / "Data"
PLUGINS = ["Skyrim.esm", "Update.esm", "Black Marsh.esm", "Tropical Skyrim.esp", "Tropical Skyrim -- Birds.esp", "King of the Murkmire.esp"]
BUCKET = "s3://argonia-private-050977237313"
RAIN = ["tulmek-washes", "murkwood", "nushara-bayou", "kotherra-mangroves"]
ALARM = {"wetland": ("tulmek-washes", "day"), "canopy": ("arnesian-jungle", "day"), "coast": ("hatandros-bight", "day"),
         "highland": ("chixathe-mesa", "day"), "night": ("ultherus-swamp", "night"), "aerial": ("murkwood", "day")}
ALARM_AT = 25.0
HUSH_FADE = 4.0   # seconds over which the hushed layers fade out after the call (the slow envelope in game)


def hours_of(window: str) -> tuple[float, float] | None:
    """A descriptor's own GetCurrentTime window from the study's text (`LessThan19 GreaterThan11`), else None."""
    import re
    lo = re.search(r"GreaterThan(?:OrEqualTo)?([\d.]+)", window or "")
    hi = re.search(r"LessThan(?:OrEqualTo)?([\d.]+)", window or "")
    return (float(lo.group(1)), float(hi.group(1))) if lo and hi else None


def in_span(h: float, a: float, b: float) -> bool:
    return a <= h < b if a < b else (h >= a or h < b)


def overlaps(own: tuple[float, float], period: str) -> bool:
    """The descriptor's own window (Skyrim's `>= a AND <= b`, or `>= a` with `<= b` across midnight) meets the period."""
    a, b = own
    pa, pb = S.PERIODS[period]
    hours = [pa + i * 0.25 for i in range(int(((pb - pa) % 24 or 24) * 4))]
    return any(in_span(h % 24, a, b) for h in hours)


def entries(region: str, period: str, rain: bool = False, at: float | None = None) -> list[dict]:
    """The sounds that can play in the region at that period: (source, chance, loop, kind) as the spec gives them. With
    `at` (an hour), a descriptor with its own hours plays only if they hold that hour: one moment, as a player hears it
    (Skyrim's night crickets are seven half-hour loops, one at a time)."""
    doc = json.loads(S.REGIONS_FILE.read_text())
    beds = json.loads(S.BEDS_FILE.read_text())["beds"]
    P = S.pieces()
    out, seen = [], set()
    for lay in doc["regions"][region]["layers"]:
        if period not in lay["periods"]:
            continue
        kind, name = lay["source"].split(":", 1)
        if kind == "piece":
            p = P[name]
            if not p.get("pending") and name not in seen:
                seen.add(name)
                out.append({"src": f"piece:{name}", "chance": p["chance"], "layer": lay["layer"], "ours": True})
            continue
        for e in beds[name][: lay.get("take")]:
            flags = S.weather(e["flags"], lay.get("weather"))
            if ("Rainy" if rain else "Pleasant") not in flags:
                continue
            own = hours_of(e["hours"])
            if own and not lay.get("retime") and not (in_span(at % 24, *own) if at is not None else overlaps(own, period)):
                continue
            if e["sound"] in seen:
                continue
            seen.add(e["sound"])
            out.append({"src": e["sound"], "chance": round(e["chance"] * lay.get("chance_scale", 1), 5), "layer": lay["layer"],
                        "ours": False, **({"hush": True} if lay.get("hush") else {})})
    return out


def mixes() -> list[dict]:
    regions = sorted(json.loads(S.REGIONS_FILE.read_text())["regions"])
    out = [{"name": f"{r}-{p}", "region": r, "period": p, "rain": False, "alarm": None} for r in regions for p in S.ORDER]
    out += [{"name": f"{r}-day-rain", "region": r, "period": "day", "rain": True, "alarm": None} for r in RAIN]
    out += [{"name": f"alarm-{v}", "region": r, "period": p, "rain": False, "alarm": v} for v, (r, p) in ALARM.items()]
    for m in out:
        m["entries"] = entries(m["region"], m["period"], m["rain"])
    return out


def key(m: dict, files: dict) -> str:
    """What decides the sound of a mix: its entries, each source's files and sizes, the alarm piece, the tool."""
    P = S.pieces()
    parts = {"v": VERSION, "s": SECONDS, "entries": m["entries"], "alarm": m["alarm"],
             "files": {e["src"]: files.get(e["src"]) for e in m["entries"]},
             "levels": {e["src"]: S.levels()[e["src"]] for e in m["entries"] if e["src"] in S.levels()},
             "kept": {e["src"]: P[e["src"][6:]].get("kept") for e in m["entries"] if e["src"].startswith("piece:")}}
    if m["alarm"]:
        parts["kept"]["alarm"] = P[f"alarm-{m['alarm']}"].get("kept")
    return hashlib.sha1(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:16]


# ---- sources

def fetch_sources(ms: list[dict]) -> dict:
    """src -> {files: [(path, size)], loop, attenuation_db}: the load order's via soundfiles, ours from the bucket."""
    want = sorted({e["src"] for m in ms for e in m["entries"] if not e["ours"]})
    idx_path = CACHE / "src/index.json"
    idx = json.loads(idx_path.read_text()) if idx_path.exists() else {}
    if set(want) - set(idx):
        env = dict(os.environ, DOTNET_ROOT=str(Path.home() / ".dotnet"), PATH=f"{Path.home() / '.dotnet'}:{os.environ['PATH']}")
        bin_ = REPO / "out/tools/ArgoniaPlugin"
        if not (bin_ / "ArgoniaPlugin.dll").exists():
            subprocess.run(["dotnet", "build", "-c", "Release", "-o", str(bin_), str(REPO / "tools/ArgoniaPlugin"), "-v", "q", "-nologo"],
                           check=True, env=env, capture_output=True)
        subprocess.run(["dotnet", str(bin_ / "ArgoniaPlugin.dll"), "soundfiles", str(CACHE / "src"), str(DATA), *PLUGINS, "--", *want],
                       check=True, env=env)
        idx = json.loads(idx_path.read_text())
    out = {}
    for s in want:
        d = idx.get(s) or {}
        out[s] = {"files": [(f, (CACHE / "src" / f).stat().st_size) for f in d.get("files", []) if (CACHE / "src" / f).exists()],
                  "loop": d.get("loop", "None") != "None", "attenuation_db": d.get("attenuation_db", 0) or 0}
    P = S.pieces()
    for p in P.values():
        if p.get("pending"):
            continue
        f = CACHE / "ours" / f"{p['id']}-{p.get('kept')}.mp3"
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["aws", "s3", "cp", f"{BUCKET}/nw/sound/ours/{p['id']}.mp3", str(f), "--region", "eu-west-2", "--only-show-errors"], check=True)
        out[f"piece:{p['id']}"] = {"files": [(str(f), f.stat().st_size)], "loop": p["loop"], "attenuation_db": p.get("attenuation_db", 0),
                                   "target_lufs": p["target_lufs"]}
    return out


def decode(path: Path, target_lufs: float | None = None):
    """A file as float32 stereo at 44.1 kHz (numpy), our pieces set to their target loudness; cached beside the source."""
    import numpy as np
    npy = Path(str(path) + (f".{target_lufs}" if target_lufs is not None else "") + ".npy")
    if npy.exists():
        return np.load(npy)
    af = ["-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11"] if target_lufs is not None else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), *af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    np.save(npy, a)
    return a


def render(m: dict, src: dict, k: str, dst: Path) -> None:
    import numpy as np
    rng = random.Random(k)
    n = SECONDS * SR
    mix = np.zeros((n, 2), dtype=np.float32)

    def clip(s: str):
        info = src[s]
        f = rng.choice(info["files"])[0]
        path = Path(f) if s.startswith("piece:") else CACHE / "src" / f
        a = decode(path, info.get("target_lufs"))
        return a * (10 ** (-(float(info["attenuation_db"]) + S.levels().get(s, 0)) / 20))

    def lay(a, at: int, pan: float):
        end = min(n, at + len(a))
        if end > at:
            g = np.array([min(1.0, 1 - pan), min(1.0, 1 + pan)], dtype=np.float32)
            mix[at:end] += a[: end - at] * g

    # the hush: with an alarm, the hushed layers (frogs, insects) fade out over HUSH_FADE seconds from the call and stay
    # quiet to the end of the preview (in game they come back on the slow envelope after the hush's seconds)
    at = int(ALARM_AT * SR)
    hushed = np.ones((n, 1), dtype=np.float32)
    if m["alarm"]:
        f = int(HUSH_FADE * SR)
        hushed[at:at + f, 0] = np.linspace(1, 0, f, dtype=np.float32)
        hushed[at + f:] = 0
    for e in m["entries"]:
        s = e["src"]
        if s not in src or not src[s]["files"]:
            continue
        before = mix.copy() if e.get("hush") else None
        if src[s]["loop"] or e["chance"] >= 1:
            a = clip(s)
            if len(a) == 0:
                continue
            mix += np.tile(a, (n // len(a) + 1, 1))[:n]
        else:
            times = [t for t in range(SECONDS - 2) if rng.random() < e["chance"] and not (e.get("hush") and m["alarm"] and t >= ALARM_AT)]
            if not times:
                times = [rng.randrange(2, SECONDS - 6 if not (e.get("hush") and m["alarm"]) else int(ALARM_AT) - 4)]   # each layer once at least
            for t in times:
                lay(clip(s), int((t + rng.random()) * SR), rng.uniform(-0.6, 0.6))
        if before is not None:
            mix[:] = before + (mix - before) * hushed
    if m["alarm"]:
        a = clip(f"piece:alarm-{m['alarm']}") if f"piece:alarm-{m['alarm']}" in src else None
        if a is not None:
            lay(a, at, 0.0 if m["alarm"] == "aerial" else 0.35)   # the aerial call spread wide, the mobbing at the predator's side
    fade = int(1.5 * SR)
    ramp = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
    mix[:fade] *= ramp
    mix[-fade:] *= ramp[::-1]
    peak = float(np.abs(mix).max() or 1)
    if peak > 0.97:
        mix *= 0.97 / peak
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libmp3lame",
                    "-b:a", "96k", str(dst)], input=mix.astype(np.float32).tobytes(), check=True)


def run(out: Path, dry: bool = False) -> list[tuple[str, str, bool]]:
    ms = mixes()
    src = fetch_sources(ms)
    man_path = out / "manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {}
    files = {s: v["files"] for s, v in src.items()}
    res = []
    for m in ms:
        k = key(m, files)
        cur = man.get(m["name"], {}).get("key") == k and (out / "mix" / f"{m['name']}.mp3").exists()
        res.append((m["name"], k, cur))
        if dry or cur:
            continue
        render(m, src, k, out / "mix" / f"{m['name']}.mp3")
        man[m["name"]] = {"key": k, "region": m["region"], "period": m["period"], "rain": m["rain"], "alarm": m["alarm"],
                          "layers": [{"layer": e["layer"], "src": e["src"], "ours": e["ours"], "chance": e["chance"]} for e in m["entries"]]}
        man_path.write_text(json.dumps(man, indent=1))
    if not dry:
        music(out)
        from tools.newworld import listen_page
        (out / "index.html").write_text(listen_page.page(man))
    return res


def music(out: Path) -> None:
    """Each region's exploring pieces and its cities' and towns' pieces beside the mixes (ours), to play under them."""
    rec = json.loads((REPO / "newworld/sources/music/records.json").read_text())
    slots = {s for v in rec["day"].values() for s in v} | set(rec["night"]) | set(rec["cities"].values()) | set(rec["towns"].values())
    for s in sorted(slots):
        f = out / "music" / f"{s}.mp3"
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["aws", "s3", "cp", f"{BUCKET}/nw/music/ours/{s}.mp3", str(f), "--region", "eu-west-2", "--only-show-errors"], check=True)


def main() -> None:
    a = sys.argv[1:]
    out = Path(a[a.index("--out") + 1]) if "--out" in a else OUT
    if a[:1] == ["plan"]:
        for name, k, cur in run(out, dry=True):
            print(f"{name:36} {k} {'current' if cur else 'to render'}")
    elif a[:1] == ["render"]:
        res = run(out)
        print(f"{len(res)} mixes, {sum(1 for r in res if not r[2])} rendered -> {out}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
