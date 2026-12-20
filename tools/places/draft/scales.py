"""Every piece keeps its source's scale: `draft check` step 14e, and the scale a hand-placed base is given.

    python3 -m tools.places.draft.scales [place_id ...]              # each place's pieces off their source's scale
    python3 -m tools.places.draft.scales --baseline [place_id ...]   # write today's findings as owed (scales_owed.jsonl)

- A carried piece (a ref with `src`, the source ref it came from, of the same base) stands at that source ref's scale: a house at 1.0
  whose source stands it at 1.3 is a house shrunk to 77%, its door and frame (carried at the source's offsets) left
  too big, too high and off its wall.
- A building added by hand (a `draft.add` row or a look `place`, no `src`) stands at the scale its base is placed at
  in the sources (a finding outside their range): `source_scale` gives that scale when every source placement of the base agrees, and the `place` op
  and `draft add` use it when no scale is named.

A ratchet as edges.py: findings owed when the row came in are listed in scales_owed.jsonl; only a new one fails.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
import hashlib
import os
from pathlib import Path

TOL = 0.01
OWED = "scales_owed.jsonl"
_BY_ID: dict[str, dict] = {}
_BY_BASE: dict[str, Counter] = {}
_READ: set = set()   # the bundle roots already read this run (an empty index is read once, not at every call)


def _index(bundles: Path | None = None) -> None:
    """Every source bundle's exterior and room refs, by id and by base (once a run)."""
    from tools.places.draft import io
    root = bundles or io.BUNDLES
    if _BY_ID or str(root) in _READ:
        return
    _READ.add(str(root))
    files = [f for bdir in (sorted(root.iterdir()) if root.exists() else []) if bdir.name.startswith("src.")
             for f in sorted((bdir / "spaces").glob("*/refs.jsonl"))]
    # the index is kept on disk, keyed by every refs file's size and time: a run that changed none reads it whole
    key = hashlib.sha256(json.dumps([(str(f), f.stat().st_size, f.stat().st_mtime_ns) for f in files]).encode()).hexdigest()[:16]
    cache = Path(os.environ.get("ARGONIA_CACHE", Path.home() / ".argonia/cache")) / f"scales-{key}.json"
    try:
        got = json.loads(cache.read_text())
        _BY_ID.update(got["id"])
        _BY_BASE.update({b: Counter({float(k): n for k, n in c.items()}) for b, c in got["base"].items()})
        return
    except (OSError, ValueError, KeyError):
        pass
    for f in files:
        bdir = f.parents[2]
        if True:
            for r in io.read_jsonl(f):
                s = round(float(r.get("scale") or 1.0), 4)
                if r.get("id"):
                    _BY_ID.setdefault(r["id"], {"scale": s, "bundle": bdir.name, "base": r.get("base")})
                if r.get("base"):
                    _BY_BASE.setdefault(r["base"], Counter())[s] += 1
    try:
        cache.parent.mkdir(parents=True, exist_ok=True)
        for old in cache.parent.glob("scales-*.json"):
            old.unlink(missing_ok=True)
        tmp = cache.with_suffix(".tmp")
        tmp.write_text(json.dumps({"id": _BY_ID, "base": _BY_BASE}))
        tmp.replace(cache)
    except OSError:
        pass


def source_scale(base: str, bundles: Path | None = None) -> float | None:
    """The scale the sources place this base at, when every placement agrees; None when unplaced or mixed."""
    _index(bundles)
    c = _BY_BASE.get(base)
    return next(iter(c)) if c and len(c) == 1 else None


def faults(refs: list[dict], bundles: Path | None = None) -> list[str]:
    _index(bundles)
    out = []
    for r in refs:
        if r.get("removed"):
            continue
        s = float(r.get("scale") or 1.0)
        src = _BY_ID.get(r.get("src") or "")
        if src is not None and src.get("base") == r.get("base"):   # a swapped piece is scaled to its new base
            if abs(s - src["scale"]) > TOL:
                out.append(f"piece {r['id']} ({r.get('base')}): scale {s:g}, its source ref {r['src']} stands at "
                           f"{src['scale']:g}")
            continue
        if r.get("kind") == "building" and not r.get("src"):
            c = _BY_BASE.get(r.get("base") or "")
            if c and (s < min(c) - TOL or s > max(c) + TOL):
                seen = ", ".join(f"{k:g} x{n}" for k, n in sorted(c.items()))
                out.append(f"piece {r['id']} ({r.get('base')}): added building at scale {s:g}, the sources place its "
                           f"base at {seen}")
    return out


def key_of(fault: str) -> str:
    m = re.match(r"^piece (.+?) \(", fault)            # an id may hold spaces (Black Marsh.esm:1BEB4D)
    return f"scale {m.group(1) if m else fault.split()[1]}"


def owed(pdir: Path) -> set[str]:
    f = pdir / OWED
    return {json.loads(ln)["key"] for ln in f.read_text().splitlines() if ln.strip()} if f.exists() else set()


def accepted_split(found: list[str], pdir: Path) -> tuple[list[str], list[str]]:
    """(failing, problems): a scale the drafter chose and accepted after looking (place.json `draft.accepted_checks`
    rows of check `scales`, each naming its piece and the still it was judged from: `python -m tools.places accept`), as
    an owner's call on a thing's size or a piece used for another thing than its source's (a dock piling made a sign
    post), no longer fails; a row that is invalid or names no finding now (stale) is a problem."""
    from tools.places import accept
    from tools.places.check import WHY_WORDS
    try:
        rows = [r for r in ((json.loads((pdir / "place.json").read_text()).get("draft") or {}).get("accepted_checks") or [])
                if r.get("check") == "scales"]
    except (OSError, ValueError):
        rows = []
    out, problems = list(found), []
    for r in rows:
        ids, why = [str(i) for i in (r.get("ids") or [])], str(r.get("why") or "").strip()
        bad = accept.still_fault(r) or ("" if ids and len(why.split()) >= WHY_WORDS else "no ids or a reason under a sentence")
        if bad:
            problems.append(f"accepted entry scales {ids} is invalid: {bad}")
            continue
        hit = [f for f in out if key_of(f) in {f"scale {i}" for i in ids}]
        if not hit:
            problems.append(f"stale accepted entry scales {ids}: no scale finding names them now; delete it")
        out = [f for f in out if f not in hit]
    return out, problems


def ratchet(found: list[str], pdir: Path) -> list[str]:
    found, problems = accepted_split(found, pdir)
    o = owed(pdir)

    def held(f: str) -> bool:   # a row keyed before ids with spaces were read whole ("scale King") still holds its finding
        return key_of(f) in o or f"scale {f.split()[1]}" in o
    if o:
        print(f"  scales (14e): {sum(held(f) for f in found)} owed finding(s) left in {OWED}")
    return [f for f in found if not held(f)] + problems


def place_faults(place_id: str, places: Path | None = None, bundles: Path | None = None) -> list[str]:
    from tools.places.draft import io
    pdir = (places or io.PLACES) / place_id
    refs, space_of = [], {}
    for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        rows = io.read_jsonl(f)
        refs += rows
        space_of.update({r.get("id"): f.parent.name for r in rows})
    return [f for f in faults(refs, bundles) if not _makers_door(place_id, f, refs, space_of, places, bundles)]


def _makers_door(place_id: str, fault: str, refs: list[dict], space_of: dict, places, bundles) -> bool:
    """A door `restoredoor` set at its maker's scale in the frame it now stands in (King of the Murkmire's plank door
    at 1.075 in its mud hut doorway, round a door whose own source set it at 1.0): in scale (place-doors)."""
    rid = re.match(r"^piece (.+?) \(", fault)
    r = next((x for x in refs if x.get("id") == (rid.group(1) if rid else None)), None)
    if r is None or r.get("kind") != "door":
        return False
    from tools.places.draft import doors
    prefs, bases, _ = doors.place_inputs(place_id, places, bundles, space=space_of.get(r["id"], "exterior"))
    d = next((x for x in prefs if x.get("id") in (r["id"], r.get("src"))), None)
    return bool(d and doors.at_makers_seat(d, prefs, bases))


def baseline(place_id: str, places: Path | None = None) -> int:
    from tools.places.draft import io
    pdir = (places or io.PLACES) / place_id
    keys = sorted({key_of(f) for f in place_faults(place_id, places)})
    (pdir / OWED).write_text("".join(json.dumps({"key": k}) + "\n" for k in keys))
    return len(keys)


def main(argv=None) -> int:
    from tools.places.draft import io
    args = list(argv if argv is not None else sys.argv[1:])
    base = "--baseline" in args
    args = [a for a in args if a != "--baseline"]
    from tools.places import variant   # the one lister of the game's places
    ids = args or variant.game_places(io.PLACES)
    for pid in ids:
        if base:
            print(json.dumps({"place": pid, "owed": baseline(pid)}))
        else:
            print(json.dumps({"place": pid, "faults": place_faults(pid)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
