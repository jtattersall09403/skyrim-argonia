#!/usr/bin/env python3
"""The work-in-progress gallery: lanes drop images in ~/.argonia/state/gallery/<lane>/ with captions.jsonl
(one JSON line per image: file, at, title, note). `gallery.py build --out DIR` writes DIR/index.html (newest
first, a lane filter, click to enlarge, no external requests) and copies the images to DIR/img/<lane>/, then
prints the files as JSON rows {"as", "path"} for the lead's publish_files call: only images new since the last
build (and index.html) unless --all. A caption line that fails to parse or names a missing file is skipped and
said on stderr, so stdout stays the JSON list. `gallery.py add <lane> <still> --title T --note N` drops one still in
the lane (a PNG saved as JPEG) and writes its caption line; a still of the look's is taken only when it was shot
`--clean` (nothing drawn on it), and `build` leaves out a stamped one. A picture from a kit's own checkout is refused: it has none of
the game's pieces in it (`--piece` for one made piece alone); rooms and yards are drawn by `placing stills`. The owner asked to see the work unfolding (chat, 2026-12-23)."""
import argparse
import datetime
import html
import json
import os
import shutil
import sys

ROOT = os.path.expanduser("~/.argonia/state/gallery")
PAGE_MOST = 400
SEEN = ".published.json"
SEARCH = ("A gallery of work-in-progress images from a game world build: studies, renders and stills of its places, rooms "
          "and building kits. The newest images come first, each with a title, the time it was made and a sentence on "
          "what it shows. A menu at the top filters the images by the lane of work that made them.")


CLEAN_HINT = "python -m tools.places look <place> at <thing> [--stand x,y[,z]] --clean --clear"


def look_refusal(path):
    """Why a still may not be shown, or None. The look marks its PNGs (tools/places/look/daemon.py: argonia-look);
    a file in its output folder without the clean mark is stamped too. Stills from anywhere else pass."""
    with open(path, "rb") as fh:
        data = fh.read()
    if b"tEXtargonia-look\x00clean" in data:
        return None
    in_look = "/out/places/look/" in os.path.realpath(path).replace(os.sep, "/")
    if b"tEXtargonia-look\x00stamped" not in data and not in_look:
        return None
    return (f"refused: {path} is a look still with its commit stamp or labels on it; the owner sees clean stills only. "
            f"Shoot it again with --clean and add that file: {CLEAN_HINT}")


# the day pictures of places stopped being taken from the modelling program; a row from before stands
SINCE = "2026-12-25"


def kit_refusal(path, piece=False):
    """Why a picture from the modelling program (Blender writes its name into each file) may not be shown, or None. It has none
    of the game's own pieces in it, so a room or a yard in it is bare: only a single made piece or a material is shown so."""
    with open(path, "rb") as fh:
        data = fh.read()
    if piece or b"Blender:" not in data:
        return None
    return (f"refused: {path} was drawn in the kit's own checkout, where the game's furniture and loose things are not: nobody is shown a bare "
            "room or yard. Draw it with its real pieces: python -m tools.places.placing stills <city> <place> --kit <checkout>. A picture "
            "of one made piece or one material alone goes in with --piece")


def add(lane, still, title, note, root=ROOT, piece=False):
    """Copy a still into the lane's folder (a PNG as JPEG, where PIL is at hand) and write its caption line."""
    why = look_refusal(still) or kit_refusal(still, piece)
    if why:
        raise ValueError(why)
    d = os.path.join(root, lane)
    os.makedirs(d, exist_ok=True)
    stem, ext = os.path.splitext(os.path.basename(still))
    image = None
    if ext.lower() == ".png":
        try:
            from PIL import Image
            image, ext = Image.open(still).convert("RGB"), ".jpg"
        except (ImportError, OSError):
            image = None
    name, n = stem + ext, 1
    while os.path.exists(os.path.join(d, name)):
        n += 1
        name = f"{stem}-{n}{ext}"
    dst = os.path.join(d, name)
    if image is None:
        shutil.copy2(still, dst)
    else:
        image.save(dst, quality=90)
    at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(os.path.join(d, "captions.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"file": name, "at": at, "title": title, "note": note, **({"piece": True} if piece else {})}) + "\n")
    return dst


def when(at):
    """The caption's time as a sortable number; one that is not a time sorts last."""
    try:
        t = datetime.datetime.fromisoformat(at.strip().replace("Z", "+00:00"))
    except ValueError:
        return 0.0
    return (t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)).timestamp()


def skip(cap, n, why):
    print(f"skipped {cap}:{n}: {why}", file=sys.stderr)


def collect(root):
    items = []
    if not os.path.isdir(root):
        return items
    for lane in sorted(os.listdir(root)):
        cap = os.path.join(root, lane, "captions.jsonl")
        if not os.path.isfile(cap):
            continue
        with open(cap, encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
        for n, line in enumerate(lines, 1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError as err:
                skip(cap, n, f"not JSON ({err})")
                continue
            if not isinstance(row, dict):
                skip(cap, n, "not a JSON object")
                continue
            src = os.path.join(root, lane, os.path.basename(str(row.get("file", ""))))
            if os.path.isfile(src) and look_refusal(src):
                skip(cap, n, look_refusal(src))
            elif os.path.isfile(src) and str(row.get("at", "")) >= SINCE and kit_refusal(src, row.get("piece")):
                skip(cap, n, kit_refusal(src))
            elif os.path.isfile(src):
                items.append({"lane": lane, "file": os.path.basename(src), "src": src, "at": str(row.get("at", "")),
                              "title": str(row.get("title", "")), "note": str(row.get("note", ""))})
            else:
                skip(cap, n, f"no file {row.get('file')!r}")
    items.sort(key=lambda r: when(r["at"]), reverse=True)
    return items


def page(items):
    e = html.escape
    lanes = sorted({r["lane"] for r in items})
    opts = "".join(f'<option value="{e(x)}">{e(x)}</option>' for x in lanes)
    cards = "".join(
        f'<figure data-lane="{e(r["lane"])}"><a href="img/{e(r["lane"])}/{e(r["file"])}" target="_blank">'
        f'<img loading="lazy" src="img/{e(r["lane"])}/{e(r["file"])}" alt="{e(r["title"])}"></a>'
        f'<figcaption><b>{e(r["title"])}</b><br><small>{e(r["lane"])} &middot; {e(r["at"])}</small>'
        f'<br>{e(r["note"])}</figcaption></figure>' for r in items)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Work in progress</title>
<meta name="claude:search" content="{e(SEARCH)}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{{font-family:system-ui,sans-serif;margin:1rem;background:#f6f5f2;color:#222}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:1rem}}
figure{{margin:0;background:#fff;padding:.5rem;border-radius:6px}}img{{width:100%;height:auto;display:block}}
figcaption{{font-size:.9rem;margin-top:.4rem}}small{{color:#666}}</style></head>
<body><h1>Work in progress</h1><p>{len(items)} images, newest first. Lane:
<select id="f"><option value="">all</option>{opts}</select></p><main>{cards}</main>
<script>document.getElementById('f').onchange=function(){{var v=this.value;
document.querySelectorAll('figure').forEach(function(x){{x.style.display=(!v||x.dataset.lane==v)?'':'none'}})}}</script>
</body></html>
"""


def published(root=ROOT):
    """The pictures the page held when it was last built."""
    p = os.path.join(root, SEEN)
    return set(json.load(open(p))) if os.path.isfile(p) else set()


def unsent(items, root=ROOT):
    """The pictures the page would show and was last built without."""
    seen = published(root)
    return [r for r in items[:PAGE_MOST] if f"img/{r['lane']}/{r['file']}" not in seen]


def build(out, root=ROOT, all_=False):
    items = collect(root)[:PAGE_MOST]  # newest first; the page's host takes at most 512 files a version
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, ".page-build"), "w").close()      # the tidy takes the folder once it is sent (tidy.py page_builds)
    seen_path = os.path.join(root, SEEN)
    seen = set() if all_ else published(root)
    rows = []
    for r in items:
        rel = f"img/{r['lane']}/{r['file']}"
        dst = os.path.join(out, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(r["src"], dst)
        if rel not in seen:
            rows.append({"as": rel, "path": os.path.abspath(dst)})
            seen.add(rel)
    shown = {f"img/{r['lane']}/{r['file']}" for r in items}
    gone = sorted(seen - shown)  # on the page before, older than the newest PAGE_MOST now: the lead's `remove`
    seen &= shown
    with open(os.path.join(out, "remove.json"), "w") as fh:
        json.dump(gone, fh)
    idx = os.path.join(out, "index.html")
    with open(idx, "w", encoding="utf-8") as fh:
        fh.write(page(items))
    if os.path.isdir(root):
        with open(seen_path, "w") as fh:
            json.dump(sorted(seen), fh)
    return [{"as": "index.html", "path": os.path.abspath(idx)}] + rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", required=True)
    b.add_argument("--root", default=ROOT)
    b.add_argument("--all", action="store_true")
    c = sub.add_parser("add")
    c.add_argument("lane")
    c.add_argument("still")
    c.add_argument("--title", required=True)
    c.add_argument("--note", required=True)
    c.add_argument("--root", default=ROOT)
    c.add_argument("--piece", action="store_true", help="one made piece or material alone, no room or yard in it")
    a = ap.parse_args(argv)
    if a.cmd == "add":
        try:
            print(add(a.lane, a.still, a.title, a.note, a.root, a.piece))
        except (ValueError, OSError) as err:
            print(err, file=sys.stderr)
            return 1
        return 0
    print(json.dumps(build(a.out, a.root, a.all)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
