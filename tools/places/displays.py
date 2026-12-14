"""What a trader shows is what the trader sells: every weapon, armour or ammunition on show at a trader's stand (a
stall, a counter, a rack within STAND of where the trader works) is a real item from that trader's own list, as
Bethesda lays Warmaiden's counter (WEAP and ARMO refs owned by the shop; of Skyrim.esm's 11 first-person weapon
models placed as statics, none is in a shop). A source's display model of gear (a 1stPerson static, a general
store's weapon set or armour rack) is a look-alike of another land's arms: it is taken out and the trader's own goods
laid in its place (place-stock, Goods on show).

    python -m tools.places.displays [<place>]    every piece on show at a trader's stand that is not of their list
                                                 (no place: every drafted place)
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys

STAND = 300.0     # units: what lies this near where a trader works is on show at their stand
GEAR_TYPES = {"WEAP", "ARMO", "AMMO", "Weapon", "Armor", "Ammo"}
GEAR_MODEL = re.compile(r"(^|/)(weapons|armor|dlc0\d/weapons|dlc0\d/armor)/|1stperson|generalstores/(weaponset|armorrack)",
                        re.I)


def wares(rows: list[dict], bases: dict, at: list[float]) -> list[dict]:
    """The gear on show within STAND of `at`: items of a gear type, and statics whose model is a weapon or armour."""
    out = []
    for r in rows:
        if not r.get("pos") or r.get("removed") or math.dist(r["pos"][:2], at[:2]) > STAND:
            continue
        b = bases.get(r.get("base")) or {}
        if b.get("type") in GEAR_TYPES or GEAR_MODEL.search(str(b.get("model") or "").replace("\\", "/")):
            out.append(r)
    return out


def faults(spaces: dict[str, list[dict]], bases: dict, traders: list[tuple[str, str, list[float], set[str]]]) -> list[str]:
    """`traders`: (name, space, work spot, the keys of what they sell). Each piece is judged at the stand of the
    trader nearest it; an item of gear is judged only where that trader sells gear (a smokehouse's gutting knife is
    a tool, not a ware), a display model of gear always."""
    bad = []
    seen: dict[str, tuple[float, tuple]] = {}
    for t in traders:
        for r in wares(spaces.get(t[1]) or [], bases, t[2]):
            d = math.dist(r["pos"][:2], t[2][:2])
            k = f"{t[1]}/{r['id']}"
            if k not in seen or d < seen[k][0]:
                seen[k] = (d, (t, r))
    for _, ((name, space, _at, sells), r) in sorted(seen.values(), key=lambda v: (v[1][0][1], v[1][1]["id"])):
        b = bases.get(r.get("base")) or {}
        what = f"{r['id']} ({b.get('edid') or r.get('base')})"
        if b.get("type") not in GEAR_TYPES:
            bad.append(f"{space}: {what} on show at {name}'s stand is a display model, not an item: lay a real "
                       f"item from {name}'s list there, owned by them (place-stock, Goods on show)")
        elif r.get("base") not in sells and any((bases.get(k) or {}).get("type") in GEAR_TYPES for k in sells):
            bad.append(f"{space}: {what} on show at {name}'s stand is not in {name}'s trader list: show what "
                       f"they sell (place-stock, Goods on show)")
    return bad


def place_faults(place_id: str, places=None, bundles=None) -> list[str]:
    from tools.places.draft import check as DC
    from tools.places.draft import io
    places, bundles = places or io.PLACES, bundles or io.BUNDLES
    pdir = places / place_id
    place = json.loads((pdir / "place.json").read_text())
    src = io.load(f"src.{place['source_id']}", bundles)
    ext = [r for r in io.read_jsonl(pdir / "spaces" / "exterior" / "refs.jsonl") if not r.get("removed")]
    spaces = DC._spaces_as_built(pdir, src, bundles, ext)
    sp = io.ROOT / "newworld" / "sources" / "stock" / "places" / f"{place_id}.json"
    lists = {t["person"]: {i["item"] for i in t.get("items", [])}
             for t in (json.loads(sp.read_text()).get("traders", []) if sp.exists() else [])}
    traders = []
    for p in io.read_jsonl(pdir / "people.jsonl"):
        w = p.get("work") or {}
        if p["id"] in lists and w.get("pos") and any(s.get("kind", "").startswith("trader-") for s in p.get("services", [])):
            traders.append((p.get("name") or p["id"], w.get("space") or "exterior", w["pos"], lists[p["id"]]))
    keys = {r.get("base") for rows in spaces.values() for r in rows if r.get("base")} | set().union(*lists.values())
    bases = io.catalogue_bases(keys)
    return faults(spaces, bases, traders)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places.displays")
    ap.add_argument("place", nargs="?")
    a = ap.parse_args(argv)
    if a.place:
        bad = place_faults(a.place)
    else:
        from tools.places.draft import io
        bad = [f"{d.name}: {b}" for d in sorted(io.PLACES.iterdir())
               if "@" not in d.name and (d / "place.json").exists() for b in place_faults(d.name)]
    for b in bad:
        print(b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
