"""Make every pending piece from its stored brief: the city and town music (newworld/sources/music/pieces.json) and our
soundscape sounds (newworld/sources/soundscape/pieces.json). Idempotent and resumable: every take and its fal request
id are kept in the manifest before anything else happens, a kept take clears `pending`, and a rerun does only what is
still pending.

    python3 tools/newworld/fal_pending.py plan              the fal requests still owed, as JSON (endpoint, submission key,
                                                            input); a session with the fal tools submits them as listed
    python3 tools/newworld/fal_pending.py take <piece> <take> <request id> <url>
                                                            fetch one result, keep it in the bucket (round6/), note it
    python3 tools/newworld/fal_pending.py pick [<piece>]    measure every take of each pending piece, keep the best by its
                                                            brief (music: at least FLOOR from each of its region's exploring
                                                            pieces, then pulse nearest the brief's BPM; sound: loudness), put
                                                            it in the slot (ours/), clear `pending`
With FAL_KEY in the environment, `run` submits the plan itself through fal's queue and takes each result.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MUSIC = REPO / "newworld/sources/music"
SOUND = REPO / "newworld/sources/soundscape"
BUCKET = "s3://argonia-private-050977237313"
ROUND = f"{BUCKET}/nw/music/round6/"
TAKES = {"city music": 2, "town music": 1, "hall music": 2, "tavern music": 2}   # a city matters most: two candidates,
# picked by the measures; a hall's or tavern's type holds several tracks, as Skyrim's MUSCastle and MUSTavern do: each
# piece picked from its own two takes
FLOOR = 0.2   # the least distance (music/measure.py) from every exploring piece of its region for a place piece to count as distinct
MANIFEST = MUSIC / "manifest.json"


def s3(*a):
    return subprocess.run(["aws", "s3", *a, "--region", "eu-west-2", "--only-show-errors"], capture_output=True, text=True)


def load():
    return json.loads((MUSIC / "pieces.json").read_text()), json.loads((SOUND / "pieces.json").read_text()), json.loads(MANIFEST.read_text())


def style(mp, p):
    """The shared style, its production sentence replaced by the piece's own `production` where it has one (a band in a
    small room is close and dry, not the score's spacious reverb)."""
    s = mp["style"]
    if p.get("production"):
        s = s[:s.index("Production:")] + p["production"]
    return s


def owed():
    """(piece, take, endpoint, input) still to request: pending pieces whose takes are not all in the manifest."""
    mp, sp, man = load()
    out = []
    for p in mp["pieces"]:
        if p.get("pending"):
            for t in range(1, TAKES[p["role"]] + 1):
                if f"t{t}" not in man["takes"].get(p["id"], {}):
                    out.append((p["id"], f"t{t}", "google/lyria-3.5", {"prompt": p["axes"] + " " + style(mp, p)}))
    for p in sp["pieces"]:
        if p.get("pending") and "t1" not in man["takes"].get(p["id"], {}):
            out.append((p["id"], "t1", sp["endpoint"], {"text": p["prompt"], "duration_seconds": p["seconds"], "loop": p["loop"],
                                                       "prompt_influence": 0.5, "output_format": "mp3_44100_192"}))
    return out


def take(piece, tk, rid, url):
    mp, sp, man = load()
    man["takes"].setdefault(piece, {})[tk] = rid
    MANIFEST.write_text(json.dumps(man, indent=2) + "\n")
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / f"{piece}-{tk}.mp3"
        urllib.request.urlretrieve(url, f)
        if s3("cp", str(f), ROUND + f.name).returncode:
            sys.exit("upload failed")


CACHE = Path.home() / ".argonia/cache/fal_pending_measures.json"   # a file's measures by its bucket key: a rerun measures nothing twice


def measure(f, key):
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    if key not in cache:
        py = Path.home() / ".argonia/nwvenv/bin/python"
        r = subprocess.run([str(py), str(REPO / "tools/newworld/music/measure.py"), str(f)], capture_output=True, text=True, check=True)
        cache[key] = json.loads(r.stdout)
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(cache))
    return cache[key]


def pick(only=None):
    sys.path.insert(0, str(REPO / "tools/newworld/music"))
    from measure import distance
    mp, sp, man = load()
    rec = json.loads((MUSIC / "records.json").read_text())
    cls = {k: v[0] for k, v in json.loads((REPO / "newworld/sources/atmosphere/regions.json").read_text())["regions"].items()}
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for doc, path, music in ((mp, MUSIC / "pieces.json", True), (sp, SOUND / "pieces.json", False)):
            for p in doc["pieces"]:
                if not p.get("pending") or (only and p["id"] != only):
                    continue
                tks = sorted(man["takes"].get(p["id"], {}))
                need = TAKES[p["role"]] if music else 1
                if len(tks) < need:
                    print(f"{p['id']}: {len(tks)}/{need} takes, still owed"); continue
                ms = {}
                for tk in tks:
                    f = t / f"{p['id']}-{tk}.mp3"
                    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
                    if ROUND + f.name not in cache and s3("cp", ROUND + f.name, str(f)).returncode:
                        print(f"{p['id']} {tk}: not in the bucket"); continue
                    ms[tk] = measure(f, ROUND + f.name)
                if not ms:
                    continue
                if music and p["role"] in ("hall music", "tavern music"):
                    best = hall_pick(p, ms, tks, t)
                    dest = f"{BUCKET}/nw/music/ours/{p['id']}.mp3"
                elif music:
                    ex = []
                    for s in rec["day"][cls[p["region"]]]:
                        g, key = t / f"{s}.mp3", f"{BUCKET}/nw/music/ours/{s}.mp3"
                        cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
                        if key not in cache and not g.exists():
                            s3("cp", key, str(g))
                        ex.append(measure(g, key))
                    bpm = float(re.search(r"(\d+) BPM", p["axes"]).group(1))
                    def score(m):  # distinct from the region's pieces (at least FLOOR), then the pulse nearest the brief's
                        off = min(abs(m["pulse_bpm"] - bpm * k) / bpm for k in (0.5, 1, 2))
                        near = min(distance(m, e) for e in ex)
                        return (near < FLOOR, round(off, 1), -near)
                    best = min(ms, key=lambda k: score(ms[k]))
                    p["kept"] = best
                    p["measured"] = {k: v for k, v in ms[best].items() if k not in ("file", "profile")}
                    p["measured"]["nearest_region_piece"] = round(min(distance(ms[best], e) for e in ex), 3)
                    dest = f"{BUCKET}/nw/music/ours/{p['id']}.mp3"
                else:
                    best = max(ms, key=lambda k: ms[k]["lufs"])
                    p["kept"] = best
                    p["measured"] = {k: v for k, v in ms[best].items() if k not in ("file", "profile", "loudness_by_tenth_db")}
                    dest = f"{BUCKET}/nw/sound/ours/{p['id']}.mp3"
                if s3("cp", ROUND + f"{p['id']}-{best}.mp3", dest).returncode:
                    sys.exit(f"cannot keep {p['id']}")
                p.pop("pending", None)
                path.write_text(json.dumps(doc, indent=2 if music else 1, ensure_ascii=False) + "\n")
                print(f"{p['id']}: kept {best} {p['measured'].get('pulse_bpm', '')} BPM, {p['measured']['lufs']} LUFS")


def hall_pick(p, ms, tks, t):
    """A hall or tavern piece's take: the one that stands to its town's piece as Skyrim's halls or taverns stand to
    theirs (music/hall.py fit --kind): a take with no failing trait first, then the smallest score."""
    town, key = t / f"{p['town_piece']}.mp3", f"{BUCKET}/nw/music/ours/{p['town_piece']}.mp3"
    if not town.exists() and s3("cp", key, str(town)).returncode:
        sys.exit(f"{p['id']}: its town piece {key} is not in the bucket")
    py = Path.home() / ".argonia/venv/bin/python"   # hall.py needs scipy
    fits = {}
    for tk in tks:
        f = t / f"{p['id']}-{tk}.mp3"
        if not f.exists() and s3("cp", ROUND + f.name, str(f)).returncode:   # measured before: the cache skipped the fetch
            sys.exit(f"{p['id']} {tk}: not in the bucket")
        r = subprocess.run([str(py), "-m", "tools.newworld.music.hall", "fit", "--kind", p["role"].split()[0], str(f), str(town)], cwd=REPO,
                           capture_output=True, text=True)
        fits[tk] = json.loads(r.stdout)
        print(f"{p['id']} {tk}: score {fits[tk]['score']}, fails {fits[tk]['fails'] or 'none'}")
    best = min(fits, key=lambda k: (len(fits[k]["fails"]), fits[k]["score"]))
    p["kept"] = best
    p["measured"] = {k: v for k, v in ms[best].items() if k not in ("file", "profile")}
    p["measured"]["hall_fit"] = fits[best]
    return best


def run():
    key = os.environ["FAL_KEY"]
    for piece, tk, ep, inp in owed():
        req = urllib.request.Request(f"https://queue.fal.run/{ep}", json.dumps(inp).encode(),
                                     {"Authorization": f"Key {key}", "Content-Type": "application/json"})
        sub = json.loads(urllib.request.urlopen(req).read())
        while True:
            st = json.loads(urllib.request.urlopen(urllib.request.Request(sub["status_url"], headers={"Authorization": f"Key {key}"})).read())
            if st["status"] == "COMPLETED":
                break
            time.sleep(5)
        res = json.loads(urllib.request.urlopen(urllib.request.Request(sub["response_url"], headers={"Authorization": f"Key {key}"})).read())
        take(piece, tk, sub["request_id"], res["audio"]["url"])
    pick()


if __name__ == "__main__":
    c = sys.argv[1:] or ["plan"]
    if c[0] == "plan":
        print(json.dumps([{"piece": p, "take": t, "endpoint_id": e, "submission_key": f"o108-{p}-{t}", "input": i} for p, t, e, i in owed()], indent=1))
    elif c[0] == "take" and len(c) == 5:
        take(*c[1:])
    elif c[0] == "pick":
        pick(c[1] if len(c) > 1 else None)
    elif c[0] == "run":
        run()
    else:
        sys.exit(__doc__)
