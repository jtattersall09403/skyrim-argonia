#!/usr/bin/env python3
"""The work-in-progress gallery: lanes drop images in ~/.argonia/state/gallery/<lane>/ with captions.jsonl
(one JSON line per image: file, at, title, note). `gallery.py build --out DIR` writes DIR/index.html (newest
first, a lane filter, click to enlarge, no external requests) and copies the images to DIR/img/<lane>/, then
prints the files as JSON rows {"as", "path"} for the lead's publish_files call: only images new since the last
build (and index.html) unless --all. The owner asked to see the work unfolding (chat, 2026-12-23)."""
import argparse
import html
import json
import os
import shutil
import sys

ROOT = os.path.expanduser("~/.argonia/state/gallery")
SEEN = ".published.json"


def collect(root):
    items = []
    if not os.path.isdir(root):
        return items
    for lane in sorted(os.listdir(root)):
        cap = os.path.join(root, lane, "captions.jsonl")
        if not os.path.isfile(cap):
            continue
        for line in open(cap, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            src = os.path.join(root, lane, os.path.basename(str(row.get("file", ""))))
            if os.path.isfile(src):
                items.append({"lane": lane, "file": os.path.basename(src), "src": src, "at": str(row.get("at", "")),
                              "title": str(row.get("title", "")), "note": str(row.get("note", ""))})
    items.sort(key=lambda r: r["at"], reverse=True)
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
    items = collect(root)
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
