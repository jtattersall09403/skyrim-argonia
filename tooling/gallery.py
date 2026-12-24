#!/usr/bin/env python3
"""The work-in-progress gallery: lanes drop images in ~/.argonia/state/gallery/<lane>/ with captions.jsonl
(one JSON line per image: file, at, title, note). `gallery.py build --out DIR` writes DIR/index.html (newest
first, a lane filter, click to enlarge, no external requests) and copies the images to DIR/img/<lane>/, then
prints the files as JSON rows {"as", "path"} for the lead's publish_files call: only images new since the last
build (and index.html) unless --all. A caption line that fails to parse or names a missing file is skipped and
said on stderr, so stdout stays the JSON list. The owner asked to see the work unfolding (chat, 2026-12-23)."""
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
            if os.path.isfile(src):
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


def build(out, root=ROOT, all_=False):
    items = collect(root)[:PAGE_MOST]  # newest first; the page's host takes at most 512 files a version
    os.makedirs(out, exist_ok=True)
    seen_path = os.path.join(root, SEEN)
    seen = set(json.load(open(seen_path))) if os.path.isfile(seen_path) and not all_ else set()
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
    a = ap.parse_args(argv)
    print(json.dumps(build(a.out, a.root, a.all)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
