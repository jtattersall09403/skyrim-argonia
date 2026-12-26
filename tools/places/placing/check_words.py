"""What a builder wrote for a place's rooms, read in seconds before any room is placed: every piece, goods word, palette and part
resolved, with the nearest there is offered, and every bed, seat and work place that could not be come to and used as the list
stands (the kit's own check, a few seconds a room). Nothing is written.

    python -m tools.places.placing check-words <place> --from <folder of room folders> [--rooms A,B]
"""
from __future__ import annotations

import difflib
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
SIDES = ("n", "e", "s", "w")
KEPT = Path.home() / ".argonia/cache/check-words"


def nearest(word: str, among, n: int = 3) -> str:
    """The words there are that say most nearly the same: those that share a word with it first, then those spelt like it."""
    own = set(word.split())
    share = sorted((w for w in among if own & set(w.split())), key=lambda w: (-len(own & set(w.split())), len(w)))
    got = list(dict.fromkeys([*share, *difflib.get_close_matches(word, list(among), n, 0.5)]))[:n]
    return f"; nearest: {', '.join(got)}" if got else ""


def room_words(furnish: dict, record: dict, parts, pieces: dict, roles: dict, goods: dict, story: dict) -> list:
    """[what is wrong with a line of furnish.json, and what to say instead], by the words alone."""
    from .furnish import told
    out, rows = [], furnish["things"]
    ids = {r["id"] for r in rows}
    places, walls = ids | set(parts), {q["use"] for q in record.get("walls") or []}
    piece = {r["id"]: pieces.get(r.get("piece")) for r in rows}
    trades = [goods["trades"].get(n) or {} for n in record.get("serves") or []]
    if record.get("outdoors"):          # the run stops at the first of them
        out += [f"{q.get('who', '?')}: no place is said for him: give `at` or `spot` in room.json" for q in record.get("people") or [] if not (q.get("at") or q.get("spot"))]
    for r in rows:
        w = r.get("put") or {}
        if r.get("role") != "goods" and r.get("piece") not in pieces and not r.get("made"):
            out.append(f"{r['id']}: no piece is called '{r.get('piece')}'{nearest(str(r.get('piece')), pieces)}")
        if not w:
            out.append(f"{r['id']}: it has no `put`")
        for k in ("against", "hung"):
            if k in w and w[k] not in SIDES and w[k] not in walls:
                out.append(f"{r['id']}: `{k}: {w[k]}` is no side (n, e, s, w)" + (f" and none of the walls {', '.join(sorted(walls))}" if walls else ""))
            elif w.get(k) in SIDES and "in" not in w:
                out.append(f"{r['id']}: `{k}: {w[k]}` wants `in`, the part of the room whose wall it is")
        for k in ("in", "at", "on", "over", "middle", "fills", "beside"):
            for n in w[k] if isinstance(w.get(k), list) else [w[k]] if isinstance(w.get(k), str) else []:
                if n not in places:
                    out.append(f"{r['id']}: the room has no part and no thing called '{n}'{nearest(n, places)}")
        if r.get("role") != "goods":
            continue
        kind, on = goods["kinds"].get(r.get("goods")), piece.get(w.get("on"))
        if kind is None:
            out.append(f"{r['id']}: '{r.get('goods')}' is no kind of goods: {', '.join(goods['kinds'])}")
            continue
        if r.get("amount", "some") not in goods["amounts"]:
            out.append(f"{r['id']}: '{r['amount']}' is no amount: {', '.join(goods['amounts'])}")
        if on is not None and on.get("lid"):
            out.append(f"{r['id']}: nothing lies on '{w['on']}', whose lid opens")
        elif on is not None and not on.get("tops") and on.get("kind") != "shelf":
            out.append(f"{r['id']}: '{w['on']}' has no flat top to lay things on")
        _, none = told(r.get("why") or "", story, roles)
        out += [f"{r['id']}: nobody holds a loose {n}: say what else lies there" for n in none]
        where = "wall" if "hung" in w else "floor" if set(w) & {"against", "corner"} else "boards" if (on or {}).get("kind") == "shelf" else "top" if on else "counter"
        said = dict(kind)
        for t in trades:
            said.update(t.get(r["goods"]) or {})
        flat = [q for v in said.get(where) or said.get("boards") or [] for q in (v if isinstance(v, list) else [v])]
        if not flat:
            out.append(f"{r['id']}: {r['goods']} do not go {dict(wall='on a wall', floor='on the floor').get(where, 'on a top')}: "
                       + f"those that do are {', '.join(k for k, v in goods['kinds'].items() if where in v)}")
        elif not r.get("items") and not any(q in roles or q.startswith("trade ") for q in flat):
            out.append(f"{r['id']}: this palette has no piece for {r['goods']} there")
    return out + nordic_items(furnish)


def nordic_items(his: dict) -> list:
    """The things a list gives by id that look Nordic: a mod's own amulet may be an ancient Nord one under a new name."""
    from . import gives
    of = {b: r["id"] for r in his["things"] for b in r.get("items") or [] if ":" in b}
    try:
        return [f"{of[b]}: '{b}' looks Nordic, and nothing we lay does: another of its kind" for b in gives.nordic(of)]
    except FileNotFoundError:        # no catalogue where the lists are only written: it is asked again before the rooms are placed
        return []


def unusable(folder: Path, record: dict, his: dict, put) -> list:
    """The beds, seats and work places of a list nobody could come to and use. The walls are the kit's boxes, a little thicker than the
    walls drawn: a line here is to be looked at, and one for a bed or a work place is always cured."""
    import numpy as np

    from . import furnish
    f = folder / "solids.json"
    if not f.exists():
        return []
    solids = [(r[:3], r[3:6], np.reshape(r[6:], (3, 3))) for r in json.loads(f.read_text())]
    return [f"{i}: {w}" for i, w in furnish.out_of_reach(folder, record, his, solids, furnish.known(put.table()["pieces"], his["things"])).items()]


def _key(folder: Path, place: str) -> str:
    """All a room's reading follows from: its own three files, the kit's table and code, ours, and who lives there."""
    from . import known
    kit = next((p / "kits/core/furnish" for p in folder.resolve().parents if (p / "kits/core/furnish/put.py").exists()), None)
    root = HERE.parents[2] / "newworld"
    said = [folder / n for n in ("furnish.json", "room.json", "solids.json")] + [root / "places" / place / "people.jsonl", root / "sources/programmes" / f"{place}.json"]
    said += [*sorted(kit.glob("*.py")), *sorted(kit.glob("*.json")), *sorted((kit / "made").glob("*.json"))] if kit else []
    h = hashlib.sha1(json.dumps(known.of(place, folder.name), sort_keys=True).encode())
    for f in [*said, *sorted(HERE.glob("*.py")), *(HERE / n for n in ("goods.json", "story.json", "words.json", "words_dressing.json"))]:
        h.update(f.read_bytes() if f.exists() else b"-")
        h.update(b"\0")
    return h.hexdigest()


def main(argv: list) -> int:
    from . import compose, furnish, household, known
    from . import table as shapes
    if not argv or "--from" not in argv:
        print(__doc__)
        return 2
    place, src = argv[0], Path(argv[argv.index("--from") + 1])
    names = argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else sorted(p.name for p in src.iterdir() if (p / "furnish.json").exists())
    goods, story = (json.loads((HERE / f).read_text()) for f in ("goods.json", "story.json"))
    said = 0
    for n in names:
        f, key = KEPT / place / f"{n}.json", _key(src / n, place)
        if f.exists() and (was := json.loads(f.read_text()))[0] == key:         # a list nobody has touched is told again, not read again
            said += len(was[1])
            if was[1]:
                print(f"{n}:\n" + "\n".join(f"  {g}" for g in was[1]))
            continue
        put = furnish.kit_put(src / n)
        his, record = (json.loads((src / n / f).read_text()) for f in ("furnish.json", "room.json"))
        record = known.record(place, n, record)
        pieces = {**{w: dict(p, tops=p.get("tops", True)) for w, p in shapes.words().items()}, **put.table()["pieces"]}
        try:
            house = household.describe(place, n, record)
            roles = {**goods["roles"], **compose.palette(house["palette"]), **(house.get("cast") or {})}
        except (SystemExit, Exception) as e:  # noqa: BLE001 - a room its place has no record of yet is read by the common roles
            roles = goods["roles"]
            print(f"{n}: read without its household ({str(e)[:90]})")
            key = ""
        got = room_words(his, record, put.Room(record, None, {}).parts, pieces, roles, goods, story)
        if not got:             # words that resolve are stood in the room: a berth no way leads to is known before the room is queued
            got = unusable(src / n, record, his, put)
        if key:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps([key, got]))
        said += len(got)
        if got:
            print(f"{n}:\n" + "\n".join(f"  {g}" for g in got))
    print(f"{place}: {len(names)} rooms read, {said} lines to cure")
    return 1 if said else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
