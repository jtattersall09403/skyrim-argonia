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
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
NEAR = 12.0        # metres between two spaces filled at the same time


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def draft_of(place: str) -> Path | None:
    """What the builder of a taken-in place says of its spaces, where its kit left no survey (drafted.written)."""
    from tools.places import layout

    from . import drafted
    if not (ROOT / "newworld/places" / place / "place.json").exists():      # not taken in yet: outdoors.draft_of finds its kit's own folder
        return None
    site = layout.kit_site(place)
    return None if site and site["dir"] else drafted.written(place)


def spaces(place: str, table: dict | None = None) -> list:
    """The list's rows as whole descriptions (outdoors.py), each set word written out."""
    d = table or json.loads((ROOT / "newworld/places" / place / "outdoors.json").read_text())
    base, out, draft = d.get("defaults") or {}, [], draft_of(place)
    if draft:
        base = {**base, "draft": str(draft)}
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
    """What a space asked for was placed from: its whole description with its houses' fronts, and the sets and pieces it
    names. One asked for again with the same is not worked out twice (`--again` does)."""
    from . import compose, outdoors
    lay = outdoors.with_stock(outdoors.with_fronts(row, place), place)
    sets = compose.sets()
    own = {t["set"]: sets.get(t["set"]) for t in lay["things"] if t.get("set")}
    text = json.dumps(own, sort_keys=True)
    roles = {k: v for k, v in compose.palette(lay["palette"]).items() if f'"{k}"' in text}
    return hashlib.sha1(json.dumps([lay, own, roles], sort_keys=True).encode()).hexdigest()[:16]


def unlisted(place: str, zones: dict, table: dict) -> list:
    """The kit's zones no row names, and the lengths of street no row holds, filled or bare: ground no one decided on."""
    from tools.places import variant
    other = [json.loads(f.read_text()) for d in variant.place_folders() if d.name != place and (f := d / "outdoors.json").exists()]
    named = {z for t in [table, *other] for r in t["spaces"] for z in r.get("zones") or []}      # one survey may hold several places
    return sorted(set(zones) - named) + unlisted_streets(getattr(zones, "roads", {}), zones, [r for t in [table, *other] for r in t["spaces"]])


PIECE = 5.0        # metres of a street judged at once
BELT = 2.5         # its pavement each side, past the cartway
CITY = 10.0        # a road this far from every zone is a road through the country, which has no pavement to dress


def unlisted_streets(roads: dict, zones: dict, rows: list) -> list:
    """Each length of the city's streets whose pavements are, by more than half, in no row's ground, as
    `<street> <from>-<to> m`."""
    import shapely as sh

    from .outdoors import stretch
    ground = {n: sh.geometry.shape(z["geometry"]).buffer(0.3) for n, z in zones.items()}
    held = [ground[z] for r in rows for z in r.get("zones") or [] if z in ground] + [sh.Polygon(o) for r in rows for o in r.get("outlines_kit") or []]
    held += [stretch(roads[r["street"]], *(r.get("between") or (0.0, 1e4)), BELT) for r in rows if r.get("street") in roads]
    held, near, out = sh.union_all(held), sh.union_all(list(ground.values())).buffer(CITY), []
    for name, road in roads.items():
        long = sh.LineString([p[:2] for p in road["line"]]).length
        run = None
        for a in [*(PIECE * k for k in range(int(-(-long // PIECE)))), None]:
            bad = False
            if a is not None:
                b = min(a + PIECE, long)
                belt = stretch(road, a, b, BELT).difference(stretch(road, a, b, 0.0))
                bad = belt.intersects(near) and belt.intersection(held).area < belt.area / 2
            if bad:
                run = (run[0] if run else a, b)
            elif run:
                if run[1] - run[0] >= 2.0:       # a tail shorter than a step or two is its neighbour's
                    out.append(f"{name} {run[0]:.0f}-{run[1]:.0f} m")
                run = None
    return out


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


def asked(rows: list, words: list) -> list:
    """The rows these words ask for, all of them for no word; a word that is no space of the list stops the run, never fills nothing."""
    by = {r["space"].lower(): r for r in rows}
    lost = [w for w in words if w.lower() not in by]
    if lost:
        raise SystemExit(f"streets: no space called {lost}; the list has {sorted(by)}")
    return [by[w.lower()] for w in words] or rows


def strokes_of(out: Path, rows: list, clear: set) -> list:
    """The strokes of each space of this run that came out clear."""
    return [o for r in rows if r["space"] in clear for o in json.loads((out / slug(r["space"]) / "ops.json").read_text())]


def read_once(place: str) -> None:
    """What every space of the place reads alike, read before the first is placed: the place as it stands, the bases, the
    catalogue, each model's extent. The spaces' processes are parted from this one and find it read."""
    import gc

    from tools.places import draft_bundle, layout

    from . import scene
    scene.look_of(place, "exterior", layout.session_ops(place))
    draft_bundle.catalogue()
    gc.collect()
    gc.freeze()          # a process parted from this one writes on none of it, so the two hold it in one memory


def apart(argv: list, log: Path) -> int:
    """One space placed (run.py) in a process parted from this one, with all this one has read; what it says goes to `log`."""
    sys.stdout.flush()
    sys.stderr.flush()
    pid = os.fork()
    if pid:
        return pid
    code = 1
    try:
        fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
        os.dup2(fd, 1)
        os.dup2(fd, 2)
        from . import run
        code = run.main(argv)
    except SystemExit as e:
        print(e.code, file=sys.stderr)
    except BaseException:  # noqa: BLE001 - said in the space's own log, and the space counts as failed
        import traceback
        traceback.print_exc()
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(code)


def anothers(place: str, rows: list, stood: str | None = None) -> list:
    """The spaces of these rows that share their name with dressing another list set out: rows stand in the committed files under
    that name and the committed list has no such space. The run puts back what stands under its own name, so it would take all
    of that out (575 of a builder's own things at Tsonac)."""
    import subprocess
    at = f"newworld/places/{place}"

    def head(f):
        return subprocess.run(["git", "show", f"HEAD:{at}/{f}"], cwd=ROOT, capture_output=True, text=True).stdout
    laid = {json.loads(q).get("layout") for q in (head("spaces/exterior/refs.jsonl") if stood is None else stood).splitlines() if '"layout"' in q}
    ours = {r["space"] for r in spaces(place, json.loads(was))} if (was := head("outdoors.json")) else set()
    return sorted({r["space"] for r in rows} & laid - ours)


def fill(place: str, only: list, out: Path, jobs: int, people: bool, again: bool = False, why: str = "", first=()) -> dict:
    from shapely import union_all

    from tools.places import layout

    from . import outdoors
    table = json.loads((ROOT / "newworld/places" / place / "outdoors.json").read_text())
    draft = draft_of(place)
    if draft:
        from . import drafted
        city = drafted.Draft(draft)
        left = sorted({k for k, v in city.spaces.items() if v.get("use") != "water"} - {z for r in table["spaces"] for z in r.get("zones") or []})
    else:
        zones = outdoors.zones_of(Path(layout.kit_site(place)["dir"]))
        left = unlisted(place, zones, table)
    every = spaces(place, table)
    from .asked import NOT_HIS, dressed, takes_whole, things
    stand = dressed(place) if not only else set()
    edit = things()
    if not_so := takes_whole([r["space"] for r in asked(every, only)], dressed(place), why, first) if only else []:
        raise SystemExit(f"streets: {', '.join(not_so)}: dressed already, and {NOT_HIS}")
    rows = [r for r in asked(every, only) if r["space"] not in stand]      # a street once dressed stays so, unless it is asked for by name
    if kept := [r["space"] for r in every if r["space"] in stand]:
        print(f"{place}: {len(kept)} dressed streets and spaces stay as they are; naming one changes it", flush=True)
    if theirs := anothers(place, rows):
        raise SystemExit(f"streets: {theirs} stand dressed already by another list of the same name, which this run would take out: give each "
                         "row a `space` name of its own, and what stands there is kept and dressed round")
    out.mkdir(parents=True, exist_ok=True)
    area = {r["space"]: union_all([city.zone(q) for q in city.rows(r["zones"])]) if draft else outdoors.outline_of(r, zones) for r in every}
    stood = {r["space"] for r in every} - {r["space"] for r in rows}        # filled by an earlier run, not asked for now: this run's spaces see what stands there
    todo, running, done, t0 = [], {}, {}, time.time()
    keys = {r["space"]: key_of(place, r) for r in rows}
    for r in rows:
        f, k = out / slug(r["space"]) / "solved.json", out / slug(r["space"]) / "key"
        full = json.loads(f.read_text()) if not again and not edit and f.exists() and k.exists() and k.read_text() == keys[r["space"]] else {}
        if full.get("verdict") == "clear":
            done[r["space"]] = dict(verdict="clear", counts=full["counts"], cpu=full["seconds"]["cpu"], walking=full["walking"]["status"], stood=True)
        else:
            todo.append(r)
    if len(todo) > 1:
        read_once(place)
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
            by = [str(out / slug(k) / "ops.json") for k in [*done, *sorted(stood)] if area[k].distance(area[r["space"]]) < 2 * NEAR and (out / slug(k) / "ops.json").exists()]
            running[r["space"]] = (apart([place, "exterior", str(d / "layout.json"), str(d), f"--beside={','.join(by)}"], d / "log.txt"), time.time())
        pid, _ = os.wait()
        for k, (p, at) in list(running.items()):
            if p == pid:
                running.pop(k)
                f = out / slug(k) / "solved.json"
                full = json.loads(f.read_text()) if f.exists() and f.stat().st_mtime >= at else {}
                done[k] = dict(verdict=full.get("verdict", "failed"), counts=full.get("counts"), seconds=round(time.time() - at),
                               cpu=(full.get("seconds") or {}).get("cpu"), walking=(full.get("walking") or {}).get("status"))
                stamp(out / slug(k), keys[k], bool(full))
                print(f"{k}: {done[k]}", flush=True)
    ops = strokes_of(out, rows, {k for k, v in done.items() if v["verdict"] == "clear"})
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
    out, jobs = Path(of("--out", str(ROOT / "out/places/outdoors"))), int(of("--jobs", "2"))
    words = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in ("--out", "--jobs", "--things", "--why", "--first"))]
    if of("--things", ""):
        import os

        from .asked import THINGS
        os.environ[THINGS] = of("--things", "")
    if "--ground" in argv:
        for r in asked(spaces(words[0]), words[1:]):
            f = out / words[0] / slug(r["space"]) / "ground.png"
            print(r["space"], json.dumps(picture(words[0], r, f)), f)
        return 0
    got = fill(words[0], words[1:], out / words[0] if "--out" not in argv else out, jobs, "--people" in argv, "--again" in argv, of("--why", ""), of("--first", "").split(","))
    bad = [k for k, v in got["spaces"].items() if v["verdict"] != "clear"]
    print(f"{len(got['spaces'])} spaces, {got['strokes']} strokes, {got['wall']} s; not clear: {bad or 'none'}; ground no row holds: {got['unlisted'] or 'none'}; "
          f"the same set in over a fifth of the spaces: {got['repeated'] or 'none'}")
    return 1 if bad or got["unlisted"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
