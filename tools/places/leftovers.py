"""A room copied from a source cell carries none of the source's story: no actor, no dead body, no blood or gore decal,
no quest note, unless a row of ours asks for it.

    python -m tools.places leftovers [<place> ...]     every room of each place (all places when none is named):
                                                       what its copy drops, and every leftover a row of ours keeps
                                                       with no reason; exit 1 on the latter

A source cell is a scene of its mod's story (a raided hut with its villagers dead in their blood, a naga, the note
that sends the hero on): what made it that story is not ours. `why` names a leftover from its base: an actor (an NPC,
a levelled NPC, a creature), a dead body or remains (corpse, body part, gore), a blood or gore decal (a texture set),
a note, letter, journal or orders (a book that carries a quest). The copy (draft_bundle.copy_space for the studio and
the look; build.py for the plugin) drops every source leftover that no row of ours names; a row of ours that places or
keeps one needs its own `why`.
"""
from __future__ import annotations

import json
import re
import sys

ACTOR_TYPES = {"NPC_", "Npc", "LVLN", "LeveledNpc", "LeveledCharacter", "CREA", "Creature", "ACHR"}
DEAD = re.compile(r"corpse|deadbody|dead_?body|bodypart|body_?part|gore|gibs?\b|guts|severed|deadnpc", re.I)
BLOOD = re.compile(r"blood|gore|guts", re.I)
NOTE = re.compile(r"note|letter|journal|diary|orders|missive|bounty", re.I)
# the game's library books (Book3ValuableCharwichKoniingeLettersBookI, Book3ValuableSaarthalNotes): titles a shelf holds,
# never a quest's note, whatever words their titles carry
LIBRARY = re.compile(r"(DLC\d)?Book\d", re.I)


def why(row: dict, base: dict | None) -> str | None:
    """What story leftover of a source this row is, or None."""
    b = base or {}
    t, edid, model = str(b.get("type") or row.get("base_type") or ""), str(b.get("edid") or row.get("base_edid") or ""), \
        str(b.get("model") or "")
    words = f"{edid} {model}"
    if row.get("kind") == "actor" or t in ACTOR_TYPES:
        return "a source actor"
    if t in ("TextureSet", "TXST") and BLOOD.search(edid):
        return "a blood or gore decal"
    if DEAD.search(words):
        return "a dead body or remains"
    if t in ("Book", "BOOK") and NOTE.search(edid) and not LIBRARY.match(edid):
        return "a source note"
    return None


def split(srows: list[dict], ours: list[dict], bases: dict) -> tuple[list[dict], list[dict]]:
    """(the source rows the copy keeps, the leftovers it drops: [{id, edid, why}]). A source row a row of ours names
    (by `src`) is kept for that row: ours asks for it, or removes it itself."""
    named = {r["src"] for r in ours if r.get("src")}
    keep, drop = [], []
    for r in srows:
        w = why(r, bases.get(r.get("base")))
        if w and r["id"] not in named:
            drop.append({"id": r["id"], "edid": (bases.get(r.get("base")) or {}).get("edid") or r.get("edid"), "why": w})
        else:
            keep.append(r)
    return keep, drop


_BASES: dict = {}


def bases_of(bundle) -> dict:
    """A bundle's bases by key, read once per file change."""
    f = bundle / "bases.jsonl"
    k = (str(f), f.stat().st_mtime_ns if f.exists() else None)
    if k in _BASES:
        return _BASES[k]
    out = _BASES[k] = {}
    if f.exists():
        for ln in f.read_text().splitlines():
            if ln.strip():
                x = json.loads(ln)
                out[x["key"]] = x
    return out


def audit(place_id: str, places=None, bundles=None) -> dict:
    """{dropped: [{space, id, edid, why}], kept: [...]}: what the copies of the place's rooms drop, and each leftover a
    row of ours places or keeps with no `why`."""
    from tools.places import draft_bundle
    from tools.places.seat import PLACES
    places = places or PLACES
    bundles = bundles or draft_bundle.BUNDLES
    pdir = places / place_id
    place = json.loads((pdir / "place.json").read_text())
    src = bundles / f"src.{place['source_id']}"
    cat = draft_bundle.catalogue()
    out = {"dropped": [], "kept": []}
    for sdir in sorted(p for p in (pdir / "spaces").iterdir() if p.is_dir()):
        info = json.loads((sdir / "space.json").read_text()) if (sdir / "space.json").exists() else {}
        rows = draft_bundle.jsonl(sdir / "refs.jsonl") if (sdir / "refs.jsonl").exists() else []
        from collections import ChainMap
        bases = ChainMap({}, cat)
        if sdir.name != "exterior" and info.get("copy_of"):
            csrc = draft_bundle.copy_src(info, src)
            bases = ChainMap(bases_of(csrc), cat)
            f = csrc / "spaces" / info["copy_of"].split("/", 1)[1] / "refs.jsonl"
            srows = draft_bundle.jsonl(f) if f.exists() else []
            _keep, drop = split(srows, rows, bases)
            out["dropped"] += [dict(d, space=sdir.name) for d in drop]
        for r in rows:
            if r.get("removed"):
                continue
            w = why(r, bases.get(r.get("base")))
            if w and not r.get("why"):
                out["kept"].append({"space": sdir.name, "id": r["id"], "edid": (bases.get(r.get("base")) or {}).get("edid"),
                                    "why": w})
    return out


def faults(place_id: str, places=None, bundles=None) -> list[str]:
    """The draft check's: a leftover a row of ours keeps in a room with no reason of its own."""
    return [f"{k['space']}/{k['id']} ({k['edid']}): {k['why']} left in the room with no reason of ours"
            for k in audit(place_id, places, bundles)["kept"]]


def main(argv: list[str]) -> int:
    from tools.places.seat import PLACES
    from tools.places import variant
    ids = argv or variant.game_places(PLACES)
    bad = 0
    for pid in ids:
        try:
            a = audit(pid)
        except (OSError, KeyError, ValueError) as e:
            print(json.dumps({"place": pid, "error": str(e)[:200]}))
            continue
        bad += len(a["kept"])
        from collections import Counter
        print(json.dumps({"place": pid, "dropped_by_copy": len(a["dropped"]), "kept_without_reason": len(a["kept"]),
                          "by_kind": dict(Counter(d["why"] for d in a["dropped"])),
                          "dropped": a["dropped"][:40], "kept": a["kept"]}))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
