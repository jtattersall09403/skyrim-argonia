"""Each drafted place's recent stills for the progress dashboard and the Atlas: the latest good and bad ones from the
game, and one view of the whole place from the air.

    python3 -m tools.newworld.stills build --out DIR      # pick, resize to web size, write DIR/<place>/*.jpg and DIR/manifest.json
    python3 -m tools.newworld.stills picks                # what would be picked, as JSON (no images)
    python3 -m tools.newworld.stills aerial PLACE [--from se|sw|ne|nw|...] [--trees] [--high] [--distance k]   # a candidate view from the air (studio)
    python3 -m tools.newworld.stills approve PLACE --note "what the reader said"   # the candidate, read cold, is used

What is picked (only stills somebody judged; never one nobody read):
- Good: a walk-ledger row (newworld/places/<place>/walk-faults.jsonl, tools/ingame/faults.py) whose state is `seen`,
  that is a cure seen from its spot in the game, on a proven walk (a walks.jsonl record with the plugin and tree
  hashes); the still of that `seen` event. Up to three, newest first.
- Bad: a row whose state is `open` or `reopened`; the still of its last event that has one. Up to three distinct
  stills, newest first.
- From the air: the studio's oblique overview of the place (`look <place> overview --plain --no-canopy`), cut to the
  oblique panel; used only once a `reader` agent has read it cold and `approve` recorded it in
  newworld/stills/aerials.json with the image's sha256. A newer candidate replaces it only by a new approve.
In-game stills are read from ~/.argonia/state/ingame-check (ARGONIA_INGAME_CHECK), the approved aerials from
~/.argonia/state/stills/aerial (ARGONIA_AERIALS). Images are never committed (decision 0003); only aerials.json is.
`key()` is the picks without image bytes: the Atlas's state hashes it (tools/newworld/atlas_state.py).
Stdlib only, but for the resize (PIL, which `build` loads, else runs itself under ~/.argonia/venv).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACES = Path("newworld/places")
DB_PLACE = Path("newworld/story/data/db/place.jsonl")
AERIALS = Path("newworld/stills/aerials.json")
STILLS = Path(os.environ.get("ARGONIA_INGAME_CHECK", Path.home() / ".argonia" / "state" / "ingame-check"))
AERIAL_DIR = Path(os.environ.get("ARGONIA_AERIALS", Path.home() / ".argonia" / "state" / "stills" / "aerial"))
VENV = Path.home() / ".argonia" / "venv" / "bin" / "python"
PER = 3                 # good and bad stills a place shows
WEB_W = 1280            # web width, px
MAX_BYTES = 200_000     # each web image under this
TILE = re.compile(r"r\dc\d")


# ---- reading ---------------------------------------------------------------------------------------------------

def _rows(path: Path, committed: bool = False) -> list[dict]:
    """A jsonl file's rows: as the working tree holds it, or as committed at HEAD (what the Atlas's state reads)."""
    if committed:
        root = next((p for p in path.parents if (p / ".git").exists()), None)
        r = root and subprocess.run(["git", "show", f"HEAD:{path.relative_to(root).as_posix()}"], cwd=root,
                                    capture_output=True, text=True)
        text = r.stdout if r and r.returncode == 0 else ""
    else:
        text = path.read_text() if path.exists() else ""
    return [json.loads(ln) for ln in text.splitlines() if ln.strip()]


def places(root: Path = ROOT) -> list[str]:
    """The drafted places: a place folder with its place file and draft ledger."""
    d = root / PLACES
    return sorted(p.name for p in d.iterdir() if "@" not in p.name and (p / "place.json").exists()
                  and (p / "ledger.jsonl").exists()) if d.is_dir() else []


def names(root: Path = ROOT) -> dict[str, str]:
    return {r["id"]: r.get("name") or r["id"] for r in _rows(root / DB_PLACE)}


def proven(root: Path = ROOT, committed: bool = False) -> list[tuple[int, int]]:
    """Still-number spans of the walks whose build is proven (plugin and tree hashes recorded, not void)."""
    out = []
    for w in _rows(root / PLACES / "walks.jsonl", committed):
        if w.get("plugin_hash") and w.get("tree_hash") and not w.get("void") and w.get("stills"):
            a, _, b = str(w["stills"]).partition("-")
            out.append((int(a), int(b or a)))
    return out


def spot(name: str, stills: Path = STILLS) -> dict | None:
    """A still's spot from the json beside it: position, compass heading, pitch, taken, inside or out."""
    j = stills / f"{name}.json"
    if not j.exists() or not (stills / f"{name}.jpg").exists():
        return None
    d = json.loads(j.read_text())
    st = d.get("state") or {}
    f = st.get("facing") or {}
    return {"pos": st.get("pos"), "heading": f.get("z"), "pitch": f.get("x"), "taken": d.get("taken") or "",
            "outside": bool(st.get("worldspace")) and not st.get("inside")}


def plain(what: str) -> str:
    """A ledger row's text in plain words: the still numbers, tile names and the inspector's tag taken out."""
    s = re.sub(r"\s*\((inspector|reading)[^)]*\)\s*$", "", what.strip())
    ref = r"\d{3}(?:-[A-Z]\d+)?(?:\s*(?:r\dc\d)(?:\s*[-/]\s*r\dc\d)*)?"
    refs = rf"{ref}(?:\s*(?:,|/|-|vs|and)\s*{ref})*"
    s = re.sub(rf"^(?:also\s+)?{refs}\s*:\s*", "", s)                      # a leading list of stills and tiles
    s = re.sub(r"\s*\([^()]*(?:r\dc\d|\b\d{3}\b|reading)[^()]*\)", "", s)   # (868), (also 416 r1c1: ...), (people reading of 870)
    s = re.sub(rf";?\s*{refs}\s*:\s*", "; ", s)                             # a second list inside the text
    s = re.sub(r"\s{2,}", " ", s).strip(" ;,")
    return (s[:1].upper() + s[1:]) if s else s


def _live(row: dict) -> list[dict]:
    return [e for e in row.get("log", []) if not e.get("void")]


def pick(place: str, root: Path = ROOT, stills: Path = STILLS, spans=None, committed: bool = False) -> dict:
    """{good: [...], bad: [...]} for one place, newest first, each with its rows, still, caption facts and spot."""
    spans = proven(root, committed) if spans is None else spans
    rows = _rows(root / PLACES / place / "walk-faults.jsonl", committed)
    good, bad = {}, {}
    for r in rows:
        live = _live(r)
        state = live[-1]["state"] if live else "open"
        if state == "seen":
            ev = live[-1]
            n = ev.get("still")
            if n is None or not any(a <= n <= b for a, b in spans):
                continue
            name = ev.get("name") or r["name"]
            into, what = good, plain(r["what"])
        elif state in ("open", "reopened"):
            ev = next((e for e in reversed(live) if e.get("still") is not None), None)
            name = (ev or {}).get("name") or r["name"]
            into, what = bad, plain((ev or {}).get("what") or r["what"])
        else:
            continue
        sp = spot(name, stills)
        if sp is None:
            continue
        got = into.setdefault(name, {"still": name, "rows": [], "what": [], "state": state, **sp})
        got["rows"].append(r["id"])
        got["what"].append(what)
    order = lambda d: sorted(d.values(), key=lambda x: (x["taken"], x["still"]), reverse=True)[:PER]
    return {"good": order(good), "bad": order(bad)}


def aerials(root: Path = ROOT) -> dict:
    p = root / AERIALS
    return json.loads(p.read_text()) if p.exists() else {}


def key(root: Path = ROOT, stills: Path = STILLS) -> str:
    """What the pages show of the stills, from the committed ledgers, without image bytes: the Atlas's state hashes
    this."""
    spans = proven(root, committed=True)
    got = {p: {k: [(x["still"], x["rows"], x["state"]) for x in v] for k, v in pick(p, root, stills, spans, True).items()}
           for p in places(root)}
    return json.dumps({"picks": got, "aerials": aerials(root)}, sort_keys=True)


# ---- the web images and the manifest -----------------------------------------------------------------------------

def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def web_image(src: Path, dst: Path, width: int = WEB_W, limit: int = MAX_BYTES, game: bool = False) -> tuple[int, int, int]:
    """src resized to at most `width` px wide as a jpg under `limit` bytes; (w, h, bytes). A still from the game is cut
    to its 16:9 frame: the strip of numbers the capture writes under it is for the ledger, not the reader."""
    from PIL import Image
    im = Image.open(src).convert("RGB")
    if game and im.height > round(im.width * 9 / 16):
        im = im.crop((0, 0, im.width, round(im.width * 9 / 16)))
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    for q in (84, 78, 72, 66, 60, 54, 48):
        im.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
        if dst.stat().st_size < limit:
            break
    else:
        im.resize((im.width * 3 // 4, im.height * 3 // 4), Image.LANCZOS).save(dst, "JPEG", quality=60, optimize=True)
    return im.width, im.height, dst.stat().st_size


def day(iso: str) -> str:
    try:
        t = datetime.datetime.fromisoformat(iso[:19])
    except ValueError:
        return iso[:10]
    return f"{t.day} {t.strftime('%B %Y')}"


def caption(title: str, x: dict, role: str) -> str:
    what = "; ".join(dict.fromkeys(x["what"]))
    head = "Fixed, and seen fixed in the game" if role == "good" else (
        "Still to fix, seen again after a fix" if x["state"] == "reopened" else "Still to fix")
    return f"{head}: {what.rstrip('.')}. In the game, {day(x['taken'])}."


def build(out: Path, root: Path = ROOT, stills: Path = STILLS, aerial_dir: Path = AERIAL_DIR) -> dict:
    """Pick, write the web images under out/<place>/ and out/manifest.json; returns the manifest."""
    spans, titles, air = proven(root), names(root), aerials(root)
    man = {"made": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "places": []}
    for p in places(root):
        title = titles.get(p, p)
        entry = {"place": p, "title": title, "aerial": None, "good": [], "bad": []}
        a = air.get(p)
        src = aerial_dir / f"{p}.jpg"
        if a and src.exists() and _sha(src) == a.get("sha256"):
            rel = f"{p}/aerial.jpg"
            w, h, n = web_image(src, out / rel)
            entry["aerial"] = {"file": rel, "w": w, "h": h, "bytes": n, "kind": "studio", "from": a.get("from"),
                               "caption": f"{title} from the air, seen from the {WORDS.get(a.get('from'), a.get('from'))} "
                                          f"in the studio's drawing of the place as committed on {day(a['made'])}. "
                                          "The studio draws the ground and buildings; the game's own light and "
                                          "weather are not in it." + (f" It also shows a fault still to fix: {a['fault']}"
                                                                      if a.get("fault") else "")}
        for role, xs in pick(p, root, stills, spans).items():
            for x in xs:
                rel = f"{p}/{x['still']}.jpg"
                w, h, n = web_image(stills / f"{x['still']}.jpg", out / rel, game=True)
                entry[role].append({"file": rel, "w": w, "h": h, "bytes": n, "kind": "in game", "rows": x["rows"],
                                    "state": x["state"], "taken": x["taken"], "caption": caption(title, x, role),
                                    "pos": x["pos"], "heading": x["heading"], "pitch": x["pitch"],
                                    "outside": x["outside"], "still": x["still"]})
        man["places"].append(entry)
    out.mkdir(parents=True, exist_ok=True)
    (out / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    return man


WORDS = {"n": "north", "s": "south", "e": "east", "w": "west", "ne": "north-east", "nw": "north-west",
         "se": "south-east", "sw": "south-west"}


# ---- the view from the air ---------------------------------------------------------------------------------------

def aerial(place: str, side: str = "se", trees: bool = False, high: bool = False, distance: float = 1.0,
           root: Path = ROOT, aerial_dir: Path = AERIAL_DIR) -> Path:
    """Render the studio's oblique overview, cut to its oblique panel without the commit stamp, as a candidate: the
    tree crowns over the place cut away (the canopy cut), unless `trees` keeps them where the cut slices a building."""
    from PIL import Image
    py = str(VENV) if VENV.exists() else sys.executable
    r = subprocess.run([py, "-m", "tools.places", "look", place, "overview", "--plain", "--from", side,
                        *([] if trees else ["--no-canopy"]), *(["--high"] if high else []),
                        *(["--distance", str(distance)] if distance != 1 else [])],
                       cwd=root, capture_output=True, text=True)
    m = re.search(r'"png":\s*"([^"]+)"', r.stdout)
    if not m:
        raise SystemExit(f"stills: the overview of {place} failed: {(r.stderr or r.stdout)[-400:]}")
    png = Path(m.group(1))
    tile = json.loads(Path(str(png) + ".json").read_text())["tiles"][0]
    im = Image.open(png).convert("RGB").crop((0, 0, tile["w"], tile["h"] - 96))   # the oblique panel; the commit stamp sits at its foot
    aerial_dir.mkdir(parents=True, exist_ok=True)
    dst = aerial_dir / f"{place}.candidate.jpg"
    im.save(dst, "JPEG", quality=90)
    (aerial_dir / f"{place}.candidate.json").write_text(json.dumps({"from": side, "trees": trees, "high": high, "distance": distance, "png": str(png)}))
    return dst


def approve(place: str, note: str, root: Path = ROOT, aerial_dir: Path = AERIAL_DIR, fault: str | None = None) -> dict:
    """The candidate, read cold by a reader, becomes the place's view from the air; recorded with its sha256."""
    cand, meta = aerial_dir / f"{place}.candidate.jpg", aerial_dir / f"{place}.candidate.json"
    if not cand.exists() or not note:
        raise SystemExit("stills: approve needs a candidate (stills aerial) and --note (what the reader said)")
    side = json.loads(meta.read_text()).get("from") if meta.exists() else None
    dst = aerial_dir / f"{place}.jpg"
    cand.replace(dst)
    meta.unlink(missing_ok=True)
    rec = aerials(root)
    rec[place] = {"sha256": _sha(dst), "from": side, "made": datetime.datetime.now(datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"), "read": note, **({"fault": fault} if fault else {})}
    p = root / AERIALS
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    return rec[place]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", required=True)
    sub.add_parser("picks")
    a = sub.add_parser("aerial")
    a.add_argument("place")
    a.add_argument("--from", dest="side", default="se")
    a.add_argument("--trees", action="store_true", help="keep the tree crowns (no canopy cut)")
    a.add_argument("--high", action="store_true", help="steeper, from higher (60 degrees, not 32)")
    a.add_argument("--distance", type=float, default=1.0, help="stand this many times as far back")
    v = sub.add_parser("approve")
    v.add_argument("place")
    v.add_argument("--note", required=True)
    v.add_argument("--fault", help="a real fault of the place the view shows, said in its caption")
    o = ap.parse_args(argv)
    if o.cmd == "build":
        try:
            import PIL  # noqa: F401
        except ImportError:
            if VENV.exists() and Path(sys.executable).resolve() != VENV.resolve():
                return subprocess.run([str(VENV), "-m", "tools.newworld.stills", *sys.argv[1:]], cwd=ROOT).returncode
            raise
        man = build(Path(o.out).expanduser())
        n = sum(len(e["good"]) + len(e["bad"]) + bool(e["aerial"]) for e in man["places"])
        print(f"wrote {n} images for {len(man['places'])} places and {Path(o.out).expanduser() / 'manifest.json'}")
    elif o.cmd == "picks":
        print(json.dumps({p: pick(p) for p in places()}, indent=1, ensure_ascii=False))
    elif o.cmd == "aerial":
        print(aerial(o.place, o.side, o.trees, o.high, o.distance))
    else:
        print(json.dumps(approve(o.place, o.note, fault=o.fault)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
