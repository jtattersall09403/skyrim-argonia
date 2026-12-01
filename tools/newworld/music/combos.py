"""The full mixes of the music explorer: for each combination of region (or city or town with its own piece) and
condition the game can play, the region's soundscape (soundscape_mix.entries: the same layers the records are built
from) with the piece of music the music records put there, mixed offline as a player standing in the open hears it.

    python3 -m tools.newworld.music.combos plan                list each mix and whether it is current
    python3 -m tools.newworld.music.combos render <out dir>    render what is missing or changed into <out>/mix/, one
                                                               file at a time (resumable), the manifest beside them

Which mixes: every region's day and night (exploring music), every city's and every town piece's day and night (its
region's soundscape), and for the regions the six drafted places stand in (RARE) day and night in rain and a day
fight (a battle piece). Not rendered, and said so on the page: the other periods (dawn, morning, evening, dusk; the
Listen page on the studio has them without music), rain for the other regions, fights elsewhere, the boss pieces.

The model: MIX_SECONDS of stereo at 44.1 kHz. The music piece starts at 0 at the level the soundtrack pack builds
every slot to (soundtrack.TARGET_LUFS). The soundscape is soundscape_mix's: a looping descriptor plays throughout; a one-shot is rolled once a
second against its chance (each layer heard at least once); our sounds are set to their target loudness through their
high-pass, as the pack builds them; the load order's sounds play at their authors' level less the descriptor's static
attenuation. Then the engine's sound categories (Skyrim.esm SNCT, read by `ArgoniaPlugin soundcal`): every sound's
volume is the product of its category's static multiplier and its parents', and of the menu slider's default where the
category is on the menu. Music (AudioCategoryMUS) is 0.7 x 0.5 (slider) x 0.9 (master) = 0.315, -10.0 dB; the region
sounds (AudioCategoryAMB, AMBr and MuteSubmerged, under SFX) are 0.9 (SFX) x 0.9 (master) = 0.81, -1.8 dB; so music
sits 8.2 dB lower against the soundscape than its file alone says. One fixed gain (PAGE_GAIN_DB) on every mix brings
the page to a listening level without changing any balance. Each mix is kept as two stems, the soundscape
(`mix/<name>.bed.mp4`) and the music (`mix/music/<slot>.mp4`, shared by every mix that plays the piece), so the page can
set the music's level against the soundscape (music/explorer.py). No
reverb, no distance or direction model beyond a one-shot's random pan, no weather sounds of the weather record (thunder),
no silence between music tracks. The soundscape stems hold Skyrim's and the mods' sounds: they live under out/, never in git.
"""
from __future__ import annotations

import hashlib
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools.newworld import soundscape as S  # noqa: E402
from tools.newworld import soundscape_mix as M  # noqa: E402
from tools.newworld.music import soundtrack as T  # noqa: E402

VERSION, MIX_VERSION = "5", "2"
# the page holds at most 256 MiB: each mix is two stems the page mixes itself (its music level is the listener's slider),
# the soundscape (one a mix) and the music (one a piece, shared); 120 s at 64 kbit/s is about 0.94 MB a stem.
# AAC-LC (an .mp4 file: the page host serves .mp4, not .m4a) plays in Safari and Chrome from a plain audio element; measured on three quiet mixes against the
# 112 kbit/s MP3 it keeps 63-74 % of the energy above 8 kHz where MP3 at 64 kbit/s keeps 40 % (Opus kept more but is
# not sure to play in Safari on an iPad)
ENCODE, EXT, MIME = ["-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart"], ".mp4", "audio/mp4"
MIX_SECONDS, SR = 120, 44100
PAGE_GAIN_DB = 1.5   # the loudest one-shot (the mud-flat crackle) peaks at 0.3 dBTP at +5: kept under -3
MUSIC_CATEGORY_DB = -10.03   # AudioCategoryMUS 0.7 x default slider 0.5 x _AudioCategoryMaster 0.9
AMBIENT_CATEGORY_DB = -1.83  # AudioCategoryAMB/AMBr 1.0 x AudioCategorySFX 0.9 (slider 1.0) x _AudioCategoryMaster 0.9
AT = {"day": 13.0, "night": 1.0}   # the moment each mix is heard at: a descriptor with its own hours plays if they hold it
RARE = ["murkwood", "valley-of-storms", "barsaebica"]   # the regions of the six drafted places of Act I
CACHE = Path.home() / ".argonia/cache/explorer-mix"


def regs():
    return {json_l["id"]: json_l for json_l in map(json.loads, (REPO / "newworld/story/data/db/region.jsonl").read_text().splitlines())}


def combos() -> list[dict]:
    rec = json.loads((REPO / "newworld/sources/music/records.json").read_text())
    cls = {k: v[0] for k, v in json.loads(S.ATMOS.read_text())["regions"].items()}
    regions = sorted(json.loads(S.REGIONS_FILE.read_text())["regions"])
    places = [json.loads(l) for l in (REPO / "newworld/story/data/db/place.jsonl").read_text().splitlines()]
    out = []

    def add(name, region, period, rain, music, kind, title, label):
        out.append({"name": name, "region": region, "period": period, "rain": rain, "music": music, "kind": kind,
                    "title": title, "condition": label})
    for i, r in enumerate(regions):
        day = rec["day"][cls[r]][i % len(rec["day"][cls[r]])]
        night = rec["night"][i % len(rec["night"])]
        add(f"{r}-day", r, "day", False, day, "explore", None, "Day, fair weather")
        add(f"{r}-night", r, "night", False, night, "explore", None, "Night, fair weather")
        if r in RARE:
            add(f"{r}-day-rain", r, "day", True, day, "explore", None, "Day, rain or storm")
            add(f"{r}-night-rain", r, "night", True, night, "explore", None, "Night, rain or storm")
            add(f"{r}-day-fight", r, "day", False, rec["combat"][i % len(rec["combat"])], "combat", None, "Day, in a fight")
    for p in places:
        if p["place_kind_id"] == "city" and p["id"] in rec["cities"]:
            for per in ("day", "night"):
                add(f"{p['id']}-{per}", p["region_id"], per, False, rec["cities"][p["id"]], "city", p["name"],
                    f"{per.title()}, fair weather")
    for r, slot in rec["towns"].items():
        for per in ("day", "night"):
            add(f"town-{r}-{per}", r, per, False, slot, "town", "The region's towns", f"{per.title()}, fair weather")
    for c in out:
        c["entries"] = M.entries(c["region"], c["period"], c["rain"], at=AT[c["period"]])
    # render order: the drafted places' regions first, then the cities and towns, then the other regions
    return sorted(out, key=lambda c: 0 if c["region"] in RARE and c["kind"] in ("explore", "combat") else 1 if c["kind"] in ("city", "town") else 2)


def mix_key(c: dict, files: dict) -> str:
    """What decides the mixed signal itself (its layers, files, levels and draws): the lossless mix is kept under it."""
    P = S.pieces()
    parts = {"v": MIX_VERSION, "s": MIX_SECONDS, "h": [MUSIC_CATEGORY_DB, AMBIENT_CATEGORY_DB, T.TARGET_LUFS], "c": {k: c[k] for k in ("entries", "music")},
             "files": {e["src"]: files.get(e["src"]) for e in c["entries"]},
             "levels": {e["src"]: S.levels()[e["src"]] for e in c["entries"] if e["src"] in S.levels()},
             "kept": {e["src"]: [P[e["src"][6:]].get(k) for k in ("kept", "target_lufs", "highpass_hz", "attenuation_db")]
                      for e in c["entries"] if e["src"].startswith("piece:")}}
    return hashlib.sha1(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:16]


def key(c: dict, files: dict) -> str:
    """The page's file: the mix, the page gain and the encoding (a change of gain or format only re-encodes)."""
    return hashlib.sha1(json.dumps([VERSION, mix_key(c, files), ENCODE, PAGE_GAIN_DB]).encode()).hexdigest()[:16]


def pcm(path: Path):
    import numpy as np
    raw = subprocess.run([T.FFMPEG, "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def ours(pid: str):
    """Our sound as the pack builds it: mono, cut at its high-pass, set to its target loudness (soundtrack.gain_to)."""
    import numpy as np
    p = S.pieces()[pid]
    npy = CACHE / "ours" / f"{pid}-{p.get('kept')}-{p['target_lufs']}-{p.get('highpass_hz')}.npy"
    if npy.exists():
        return np.load(npy)
    src = M.CACHE / "ours" / f"{pid}-{p.get('kept')}.mp3"
    npy.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        T.gain_to(src, Path(t) / "g.wav", p["target_lufs"], highpass=p.get("highpass_hz"))
        a = pcm(Path(t) / "g.wav")
    np.save(npy, a)
    return a


def music(slot: str):
    """A music slot as the pack builds it (TARGET_LUFS integrated), from the made piece in the bucket."""
    import numpy as np
    npy = CACHE / "music" / f"{slot}{T.TARGET_LUFS}.npy"
    if npy.exists():
        return np.load(npy)
    npy.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        src, wav = Path(t) / "m.mp3", Path(t) / "m.wav"
        subprocess.run(["aws", "s3", "cp", f"{M.BUCKET}/nw/music/ours/{slot}.mp3", str(src), "--region", "eu-west-2",
                        "--only-show-errors"], check=True)
        T.gain_to(src, wav, T.TARGET_LUFS, channels=2)
        a = pcm(wav)
    np.save(npy, a)
    return a


def stems(c: dict, src: dict, k: str, with_music: bool = True, our_levels: bool = True) -> dict:
    """Each layer's stem (one per entry, plus the music) at its game level, before the headroom gain."""
    import numpy as np
    rng = random.Random(k)
    n = MIX_SECONDS * SR
    out = {}
    LV = S.levels() if our_levels else {}   # our copies' added attenuation; Skyrim's own side (music/gap.py) plays its records as they are
    if with_music:
        m = music(c["music"])[:n]
        a = np.zeros((n, 2), np.float32)
        a[:len(m)] = m
        out["music:" + c["music"]] = a * np.float32(10 ** (MUSIC_CATEGORY_DB / 20))
    for e in c["entries"]:
        s = e["src"]
        if s not in src or not src[s]["files"]:
            out[s] = None   # no file: listed as missing
            continue
        stem = np.zeros((n, 2), np.float32)

        def clip():
            if s.startswith("piece:"):   # our piece at its target, less its descriptor's static attenuation, as the game plays it
                return ours(s[6:]) * (10 ** (-float(S.pieces()[s[6:]].get("attenuation_db") or 0) / 20))
            f = rng.choice(src[s]["files"])[0]
            return M.decode(M.CACHE / "src" / f) * (10 ** (-(float(src[s]["attenuation_db"]) + LV.get(s, 0)) / 20))
        if src[s]["loop"] or e["chance"] >= 1:
            x = clip()
            if len(x):
                stem += np.tile(x, (n // len(x) + 1, 1))[:n]
        else:
            times = [t for t in range(MIX_SECONDS - 2) if rng.random() < e["chance"]] or [rng.randrange(2, MIX_SECONDS - 10)]
            for t in times:
                x, at, pan = clip(), int((t + rng.random()) * SR), rng.uniform(-0.6, 0.6)
                end = min(n, at + len(x))
                stem[at:end] += x[: end - at] * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
        out[s] = stem * np.float32(10 ** (AMBIENT_CATEGORY_DB / 20))
    return out


def level(a) -> float | None:
    """Integrated loudness (LUFS) of a stem as it sits in the mix (ebur128 gates out its silences)."""
    import numpy as np
    from scipy.signal import lfilter
    if a is None or not np.any(a):
        return None
    # ITU-R BS.1770-4 at 44.1 kHz: K-weighting (shelf, then high-pass), 400 ms blocks on a 100 ms hop, -70 and -10 gates
    x = lfilter([1.53090959, -2.65116903, 1.16916686], [1.0, -1.66375011, 0.71265753], a, axis=0)
    x = lfilter([1.0, -2.0, 1.0], [1.0, -1.98998199, 0.99000384], x, axis=0)
    p = (x.astype(np.float64) ** 2).sum(axis=1)
    c = np.concatenate([[0], np.cumsum(p)])
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    z = (c[blk::hop][: (len(p) - blk) // hop + 1] - c[0:len(p) - blk + 1:hop][: (len(p) - blk) // hop + 1]) / blk
    L = -0.691 + 10 * np.log10(np.maximum(z, 1e-20))
    z = z[L > -70]
    if not len(z):
        return None
    rel = -0.691 + 10 * np.log10(z.mean()) - 10
    z = z[-0.691 + 10 * np.log10(z) > rel]
    return round(-0.691 + 10 * np.log10(z.mean()), 1)


FADE_S = 3


def faded(a):
    import numpy as np
    fade = int(FADE_S * SR)
    a = a.copy()
    a[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)[:, None]
    return a


def mixed(c: dict, src: dict, mk: str):
    """The soundscape stem (every layer but the music, summed) at the game's levels, before the page gain, with every
    layer's level (the music's too): kept once as lossless FLAC (24 bit) and JSON under CACHE/mix/<mix key>, so a change
    of page gain, bitrate or format re-encodes without mixing again."""
    import numpy as np
    flac, js = CACHE / "mix" / f"{mk}.bed.flac", CACHE / "mix" / f"{mk}.json"
    if flac.exists() and js.exists():
        return pcm(flac), json.loads(js.read_text())
    st = stems(c, src, mk)
    bed = faded(sum(v for s, v in st.items() if v is not None and not s.startswith("music:")))
    ent = {e["src"]: e for e in c["entries"]}
    layers = []
    for s, v in st.items():
        e = ent.get(s, {})
        layers.append({"src": s, "layer": e.get("layer", "music"), "ours": e.get("ours", False), "chance": e.get("chance"),
                       "loop": bool(src.get(s, {}).get("loop")) if s in src else s.startswith("music:"),
                       "attenuation_db": src.get(s, {}).get("attenuation_db"), "target_lufs": src.get(s, {}).get("target_lufs"),
                       "lufs": level(v), "missing": v is None})
    flac.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([T.FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "flac",
                    "-sample_fmt", "s32", str(flac)], input=np.clip(bed, -1, 1).astype(np.float32).tobytes(), check=True)
    js.write_text(json.dumps(layers))
    return bed, layers


def encode(a, dst: Path) -> float:
    """A stem at the page gain through the encoder; its peak sample in dBFS."""
    import numpy as np
    a = a * np.float32(10 ** (PAGE_GAIN_DB / 20))
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([T.FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", *ENCODE,
                    str(dst)], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
    return round(20 * float(np.log10(float(np.abs(a).max()) or 1e-9)), 2)


def music_stem(slot: str, out: Path) -> Path:
    """One music piece's stem, shared by every mix that plays it: the piece as the pack builds it at the music
    category's level, MIX_SECONDS long with the same fade, keyed by what decides it."""
    import numpy as np
    k = hashlib.sha1(json.dumps([VERSION, slot, T.TARGET_LUFS, MUSIC_CATEGORY_DB, MIX_SECONDS, ENCODE, PAGE_GAIN_DB]).encode()).hexdigest()[:12]
    dst = out / "mix" / "music" / f"{slot}{EXT}"
    stamp = dst.with_suffix(".key")
    if dst.exists() and stamp.exists() and stamp.read_text() == k:
        return dst
    n = MIX_SECONDS * SR
    m = music(slot)[:n]
    a = np.zeros((n, 2), np.float32)
    a[:len(m)] = m
    encode(faded(a * np.float32(10 ** (MUSIC_CATEGORY_DB / 20))), dst)
    stamp.write_text(k)
    return dst


def render(c: dict, src: dict, mk: str, k: str, dst: Path) -> dict:
    """The page's soundscape stem: the kept stem at the page gain through the encoder, measured; the music is its own stem."""
    import math
    bed, layers = mixed(c, src, mk)
    peak = encode(bed, dst)
    layers = [{**{x: v for x, v in l.items() if x != "lufs"},
               "lufs_in_mix": None if l["lufs"] is None else round(l["lufs"] + PAGE_GAIN_DB, 1)} for l in layers]
    lv = {**{e["src"]: S.levels()[e["src"]] for e in c["entries"] if e["src"] in S.levels()},
          **{e["src"]: float(S.pieces()[e["src"][6:]].get("attenuation_db") or 0) for e in c["entries"] if e["src"].startswith("piece:")}}
    loops = [l["lufs_in_mix"] for l in layers if l["layer"] != "music" and l["loop"] and l["lufs_in_mix"] is not None]
    return {"key": k, **{x: c[x] for x in ("region", "period", "rain", "music", "kind", "title", "condition")},
            "music_target": T.TARGET_LUFS, "levels": lv, "bed_file": dst.name, "music_file": f"music/{c['music']}{EXT}",
            "music_lufs_in_mix": next(l["lufs_in_mix"] for l in layers if l["layer"] == "music"),
            "bed_lufs_in_mix": round(10 * math.log10(sum(10 ** (v / 10) for v in loops)), 1) if loops else None,
            "peak_sample": peak, "layers": layers}


def run(out: Path, dry: bool = False) -> list[tuple[str, bool]]:
    cs = combos()
    src = M.fetch_sources(cs)
    files = {s: v["files"] for s, v in src.items()}
    man_path = out / "mix" / "manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {}
    res = []
    for c in cs:
        k = key(c, files)
        f = out / "mix" / f"{c['name']}.bed{EXT}"
        cur = man.get(c["name"], {}).get("key") == k and f.exists() and (out / "mix" / "music" / f"{c['music']}{EXT}").exists()
        res.append((c["name"], cur))
        if dry or cur:
            continue
        music_stem(c["music"], out)
        man[c["name"]] = render(c, src, mix_key(c, files), k, f)
        man_path.write_text(json.dumps(man, indent=1))
        print(c["name"], man[c["name"]]["music_lufs_in_mix"], man[c["name"]]["bed_lufs_in_mix"], flush=True)
    if not dry:
        for name in set(man) - {c["name"] for c in cs}:
            man.pop(name)
        man_path.write_text(json.dumps(man, indent=1))
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["plan"]:
        r = run(Path(a[1]) if len(a) > 1 else REPO / "out/music-explorer", dry=True)
        for n, cur in r:
            print(f"{n:40} {'current' if cur else 'to render'}")
        print(len(r), "mixes")
    elif a[:1] == ["render"] and len(a) == 2:
        r = run(Path(a[1]))
        print(len(r), "mixes")
    else:
        sys.exit(__doc__)
