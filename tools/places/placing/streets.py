"""Every outdoor space of a place filled in one run, from one short list.

    python -m tools.places.placing streets <place> [<space> ...] [--out DIR] [--jobs N] [--people] [--again]
    python -m tools.places.placing streets <place> <space> ... --ground      a picture of what is underfoot in each: what
                                                                             may bear a thing, and what is kept, by whom

The list is newworld/places/<place>/outdoors.json: `defaults` (palette, fronts), then a row a space: its zones, why it is
as it is, and its sets by word. A word may carry `@<pitch>` (the pitch it fills) and the row says no position. Houses are
not listed: `fronts` finds them and who lives there (fronts.py). `bare` with a reason is a space left as it is.

Spaces that touch are never filled at once: each is given the strokes of its neighbours filled before it, so nothing of
two spaces meets. What comes out: one ops.json for the place, and summary.json with each space's verdict and counts.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
NEAR = 12.0        # metres between two spaces filled at the same time


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def spaces(place: str, table: dict | None = None) -> list:
    """The list's rows as whole descriptions (outdoors.py), each set word written out."""
    d = table or json.loads((ROOT / "newworld/places" / place / "outdoors.json").read_text())
    base, out = d.get("defaults") or {}, []
    for row in d["spaces"]:
        r = {**base, **row}
        if r.get("bare"):
            continue
        r.setdefault("space", (r.get("zones") or ["?"])[0].lower())
        r["name"] = r["space"]
        r.setdefault("household", {"seed": f"{place}, {r['space']}"})
        things, seen = [], {}
        for t in r.pop("sets", []):
            t = dict(t) if isinstance(t, dict) else dict(set=t)
            word, _, pitch = t["set"].partition("@")
            t["set"] = word.strip()
            if pitch:
                t["fills"] = pitch.strip()
            seen[t["set"]] = seen.get(t["set"], 0) + 1
            t.setdefault("id", re.sub(r"\W+", "", t["set"]) + (str(seen[t["set"]]) if seen[t["set"]] > 1 else ""))
            t.setdefault("optional", not t.get("must"))
            t.pop("must", None)
            things.append(t)
        for t in r.get("things") or []:
            t = dict(t)
            t.setdefault("id", re.sub(r"\W+", "", t["set"]))
            things.append(t)
        r["things"] = things
        out.append(r)
    names = [r["space"] for r in out]
    if len(set(names)) != len(names):
        raise SystemExit(f"streets: two spaces of one name: {sorted(n for n in names if names.count(n) > 1)}")
    return out


def key_of(place: str, row: dict) -> str:
    """What a space's placing was made from: its whole description with its houses' fronts, and the sets and pieces it
    names. A space whose key stands is not placed again (`--again` does, after a change of the code)."""
    from . import compose, outdoors
    lay = outdoors.with_stock(outdoors.with_fronts(row, place), place)
    sets = compose.sets()
    own = {t["set"]: sets.get(t["set"]) for t in lay["things"] if t.get("set")}
    text = json.dumps(own, sort_keys=True)
    roles = {k: v for k, v in compose.palette(lay["palette"]).items() if f'"{k}"' in text}
    return hashlib.sha1(json.dumps([lay, own, roles], sort_keys=True).encode()).hexdigest()[:16]


def unlisted(place: str, zones: dict, table: dict) -> list:
    """The kit's zones no row names, filled or bare: a space nobody decided on."""
    from tools.places import variant
    other = [json.loads(f.read_text()) for d in variant.place_folders() if d.name != place and (f := d / "outdoors.json").exists()]
    named = {z for t in [table, *other] for r in t["spaces"] for z in r.get("zones") or []}      # one survey may hold several places
    return sorted(set(zones) - named)


def repeated(table: dict, most: float = 0.2) -> dict:
    """The sets that stand in more than a fifth of a place's spaces (of three at least): what stands in a space says
    whose it is, and the same bench or casks everywhere say nothing."""
    rows = [r for r in table["spaces"] if not r.get("bare")]
    n: dict = {}
    for r in rows:
        for k in {(q if isinstance(q, str) else q.get("set") or "").split("@")[0] for q in [*(r.get("sets") or []), *(r.get("things") or [])]} - {""}:
            n[k] = n.get(k, 0) + 1
    return {k: v for k, v in sorted(n.items(), key=lambda q: -q[1]) if v > max(3, most * len(rows))}


def stamp(d: Path, key: str, answered: bool) -> None:
    """A space's key, written only when its run gave an answer: a run that broke leaves an older run's answer beside it,
    which must not pass for this one's."""
    if answered:
        (d / "key").write_text(key)
    else:
        (d / "key").unlink(missing_ok=True)


def fill(place: str, only: list, out: Path, jobs: int, people: bool, again: bool = False) -> dict:
    from tools.places import layout

    from . import outdoors
    table = json.loads((ROOT / "newworld/places" / place / "outdoors.json").read_text())
    zones = outdoors.zones_of(Path(layout.kit_site(place)["dir"]))
    left = unlisted(place, zones, table)
    rows = [r for r in spaces(place, table) if not only or r["space"] in only]
    out.mkdir(parents=True, exist_ok=True)
    area = {r["space"]: outdoors.outline_of(r, zones) for r in rows}
    todo, running, done, t0 = [], {}, {}, time.time()
    keys = {r["space"]: key_of(place, r) for r in rows}
    for r in rows:
        f, k = out / slug(r["space"]) / "solved.json", out / slug(r["space"]) / "key"
        full = json.loads(f.read_text()) if not again and f.exists() and k.exists() and k.read_text() == keys[r["space"]] else {}
        if full.get("verdict") == "clear":
            done[r["space"]] = dict(verdict="clear", counts=full["counts"], cpu=full["seconds"]["cpu"], walking=full["walking"]["status"], stood=True)
        else:
            todo.append(r)
    while todo or running:
        for r in list(todo):
            if len(running) >= jobs:
                break
            if any(area[r["space"]].distance(area[k]) < NEAR for k in running):
                continue
            todo.remove(r)
            d = out / slug(r["space"])
            d.mkdir(exist_ok=True)
            (d / "layout.json").write_text(json.dumps(r, indent=1))
            by = [str(out / slug(k) / "ops.json") for k in done if area[k].distance(area[r["space"]]) < 2 * NEAR and (out / slug(k) / "ops.json").exists()]
            cmd = [str(Path.home() / ".argonia/bin/heavy"), sys.executable, "-m", "tools.places.placing.run", place, "exterior", str(d / "layout.json"), str(d),
                   f"--beside={','.join(by)}"]
            running[r["space"]] = (subprocess.Popen(cmd, cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT)}, stdout=(d / "log.txt").open("w"),
                                                    stderr=subprocess.STDOUT), time.time())
        pid, _ = os.wait()
        for k, (p, at) in list(running.items()):
            if p.pid == pid or p.poll() is not None:
                running.pop(k)
                f = out / slug(k) / "solved.json"
                full = json.loads(f.read_text()) if f.exists() and f.stat().st_mtime >= at else {}
                done[k] = dict(verdict=full.get("verdict", "failed"), counts=full.get("counts"), seconds=round(time.time() - at),
                               cpu=(full.get("seconds") or {}).get("cpu"), walking=(full.get("walking") or {}).get("status"))
                stamp(out / slug(k), keys[k], bool(full))
                print(f"{k}: {done[k]}", flush=True)
    ops = [o for r in rows for f in [out / slug(r["space"]) / "ops.json"] if done[r["space"]]["verdict"] == "clear" for o in json.loads(f.read_text())]
    (out / "ops.json").write_text(json.dumps(ops, indent=1))
    if people:       # each seller stood behind the stall as it was placed
        posts = [q for r in rows if done[r["space"]]["verdict"] == "clear" for q in json.loads((out / slug(r["space"]) / "solved.json").read_text()).get("posts") or []]
        print("stood behind their stalls:", ", ".join(outdoors.stand(place, posts)) or "nobody moved")
    got = dict(place=place, spaces=done, unlisted=left, repeated=repeated(table), strokes=len(ops), wall=round(time.time() - t0))
    (out / "summary.json").write_text(json.dumps(got, indent=1))
    return got


def picture(place: str, row: dict, f: Path) -> dict:
    """What is underfoot over a space, a colour a kind of ground with its name: why a thing finds no room there."""
    import numpy as np
    from PIL import Image, ImageDraw

    from . import outdoors
    g = outdoors.read(outdoors.gather(place, row)).ground
    known = np.isfinite(g.z)
    size = np.bincount(g.name[known], minlength=len(g.names)) * g.cell ** 2
    hue = np.random.default_rng(3).integers(60, 230, (len(g.names), 3)).astype(np.uint8)
    im = np.where(known[..., None], hue[g.name], 0).astype(np.uint8)
    im[known & (g.kind == outdoors.KEPT)] //= 2        # dark: kept; bright: a thing may stand there
    im = Image.fromarray(im.swapaxes(0, 1)[::-1])
    k = max(1, int(1100 / max(im.size)))
    im = im.resize((im.width * k, im.height * k), 0)
    d = ImageDraw.Draw(im)
    for n, i in enumerate(np.argsort(-size)[:22]):
        if size[i] < 0.2:
            break
        d.rectangle((4, 4 + 14 * n, 16, 15 + 14 * n), fill=tuple(int(v) for v in hue[i]))
        d.text((20, 4 + 14 * n), f"{g.names[i]} {size[i]:.0f} m2", fill="white")
    f.parent.mkdir(parents=True, exist_ok=True)
    im.save(f)
    return {g.names[i]: round(float(size[i]), 1) for i in np.argsort(-size) if size[i] >= 0.2}


def main(argv: list) -> int:
    def of(k, d):
        return argv[argv.index(k) + 1] if k in argv else d
    out, jobs = Path(of("--out", str(ROOT / "out/places/outdoors"))), int(of("--jobs", "3"))
    words = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in ("--out", "--jobs"))]
    if "--ground" in argv:
        for r in spaces(words[0]):
            if r["space"] in words[1:]:
                f = out / words[0] / slug(r["space"]) / "ground.png"
                print(r["space"], json.dumps(picture(words[0], r, f)), f)
        return 0
    got = fill(words[0], words[1:], out / words[0] if "--out" not in argv else out, jobs, "--people" in argv, "--again" in argv)
    bad = [k for k, v in got["spaces"].items() if v["verdict"] != "clear"]
    print(f"{len(got['spaces'])} spaces, {got['strokes']} strokes, {got['wall']} s; not clear: {bad or 'none'}; zones no row names: {got['unlisted'] or 'none'}; "
          f"the same set in over a fifth of the spaces: {got['repeated'] or 'none'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
