"""Nothing a place sets to stay put falls when its cell loads: a placed static, moveable static, furniture, container,
door, light or plant whose model carries a moving body that no constraint ties to a fixed one (tools/newart/still.py)
is dropped by the game at cell load, as Mud Mother Grove's woven disc fell under our trade signs. Loose things a player
picks up (MISC, ingredients, potions, books, weapons) fall and settle by design and are not judged. `draft check` calls
`own_faults` (the bases of ours, cured by their still copies); `python -m tools.places.draft.falls` counts every
place's every placed base, another plugin's among them.

A base of ours with such a model is a fault in the base, whatever place sets it (the art tool's still copy is the
cure, tools/newart/still.py); another plugin's base is the place's fault, cured by a still copy or another piece.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

STAYS = {"STAT", "MSTT", "FURN", "CONT", "DOOR", "LIGH", "FLOR", "TREE"}
FALLS = "carries a moving body that the game drops at cell load"
_memo: dict[str, list] = {}


def _reader():
    from tools.places.assets.resolve import default, norm
    r = default()
    return lambda model: r.read(norm(model, "meshes"))


def moving(model: str, read=None) -> list:
    """The model's falling bodies ([] when it stays put, is unread, or is not of the SE layout)."""
    if model not in _memo:
        from tools.newart import still
        data = (read or _reader())(model)
        try:
            _memo[model] = still.falls(data) if data else []
        except (ValueError, IndexError, KeyError, AttributeError):
            _memo[model] = []
    return _memo[model]


def faults(refs: list[dict], bases: dict, read=None) -> list[str]:
    out = []
    for r in refs:
        b = bases.get(r.get("base")) or {}
        if r.get("removed") or b.get("type") not in STAYS or not b.get("model"):
            continue
        if moving(b["model"], read):
            out.append(f"{r['id']} ({b.get('edid')}, {b['type']}, {b['model']}) {FALLS}")
    return out


def own_faults(refs: list[dict], read=None) -> list[str]:
    """`faults` over the refs that set a base of ours, each judged as the code has it now (its still model)."""
    from tools.places import own_bases
    mine = {b["key"]: b for b in own_bases.own_rows()}
    return faults([r for r in refs if r.get("base") in mine], mine, read)


def place_refs(pdir: Path) -> list[dict]:
    from tools.places.draft import io
    return [r for f in sorted((pdir / "spaces").glob("*/refs.jsonl")) for r in io.read_jsonl(f)]


def tally(places: Path | None = None) -> dict[str, Counter]:
    """{place: Counter(model -> placed refs that fall)} over every place's every space."""
    from tools.places.draft import io
    places = places or io.PLACES
    out = {}
    for pdir in sorted(p for p in places.iterdir() if (p / "place.json").exists()):
        refs = place_refs(pdir)
        from tools.places import own_bases
        bases = io.catalogue_bases({r["base"] for r in refs if r.get("base")})
        bases.update({b["key"]: b for b in own_bases.own_rows() if b["key"] in bases})
        c = Counter()
        for f in faults(refs, bases):
            c[f.split(" (", 1)[1].rsplit(") ", 1)[0]] += 1
        out[pdir.name] = c
    return out


def main(argv: list[str]) -> int:
    t = tally()
    for place, c in t.items():
        print(f"{place:32} {sum(c.values())}")
        for k, n in c.most_common():
            print(f"    {n:4}  {k}")
    return 1 if any(t.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
