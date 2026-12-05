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
import sys
from collections import Counter
from pathlib import Path

TOL = 0.01
OWED = "scales_owed.jsonl"
_BY_ID: dict[str, dict] = {}
_BY_BASE: dict[str, Counter] = {}


def _index(bundles: Path | None = None) -> None:
    """Every source bundle's exterior and room refs, by id and by base (once a run)."""
    if _BY_ID:
        return
    from tools.places.draft import io
    root = bundles or io.BUNDLES
    for bdir in sorted(root.iterdir()) if root.exists() else []:
        if not bdir.name.startswith("src."):
            continue
        for f in (bdir / "spaces").glob("*/refs.jsonl"):
            for r in io.read_jsonl(f):
                s = round(float(r.get("scale") or 1.0), 4)
                if r.get("id"):
                    _BY_ID.setdefault(r["id"], {"scale": s, "bundle": bdir.name, "base": r.get("base")})
                if r.get("base"):
                    _BY_BASE.setdefault(r["base"], Counter())[s] += 1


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
    return f"scale {fault.split()[1]}"


def owed(pdir: Path) -> set[str]:
    f = pdir / OWED
    return {json.loads(ln)["key"] for ln in f.read_text().splitlines() if ln.strip()} if f.exists() else set()


def ratchet(found: list[str], pdir: Path) -> list[str]:
    o = owed(pdir)
    if o:
        print(f"  scales (14e): {sum(key_of(f) in o for f in found)} owed finding(s) left in {OWED}")
    return [f for f in found if key_of(f) not in o]


def place_faults(place_id: str, places: Path | None = None, bundles: Path | None = None) -> list[str]:
    from tools.places.draft import io
    pdir = (places or io.PLACES) / place_id
    refs = []
    for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        refs += io.read_jsonl(f)
    return faults(refs, bundles)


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
    ids = args or sorted(p.name for p in io.PLACES.iterdir() if (p / "place.json").exists() and "@" not in p.name)
    for pid in ids:
        if base:
            print(json.dumps({"place": pid, "owed": baseline(pid)}))
        else:
            print(json.dumps({"place": pid, "faults": place_faults(pid)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
