"""How much a room wants, as counts, before anything is written for it; and whether what was written is enough, before anything is placed
(decision 0034). The amounts are the middle of Skyrim's rooms of its kind (`density`), the kinds of thing those rooms' own (`contents`),
on this room's own floor and walls. No shape is read: it answers in under a second, and `placing rooms` asks it of every room first.

    python -m tools.places.placing enough <place> --from <folder of room folders> [--rooms A,B] [--told]
    python -m tools.places.placing why <place> <room> [<room> ...]      why a placed room is under the mark, read from its last run

`--told` gives each room's counts and kinds for whoever writes it. A kind of thing the room truly does without is said in furnish.json:
"without": {"bed": "he sleeps over the shop"}."""
from __future__ import annotations

import json
import math
import statistics
import sys
from functools import lru_cache
from pathlib import Path

from . import contents, fuller

HERE = Path(__file__).parent
STATE = Path.home() / ".argonia/state"
ALWAYS = 0.9         # of Skyrim's rooms of a kind: what so many have, a room of ours has or says why not
OVER = 1.1           # of the middle: what an author writes to, since a piece or two of any list finds no place
# what is a person's to sit at, lie on or keep things in is one kind, whichever make of it the room has
SAME = {"chair or stool": "seat", "bench": "seat", "throne": "seat", "bedroll": "bed", "counter": "table", "desk": "table", "work place": "place of work"}
# the run, the building and the place's light have their own steps for these, and what lies loose is given by its goods word
NOT_ASKED = {"light", "hearth", "cooking place", "rubble or stones", "bones", "plant or mushroom", "coin or gem", "key", "potion", "armour or clothes", "cage or shackles", "place of work"}
LOOSE = {"dish, cup or cooking ware": ("household", "kitchen", "for sale", "offerings"), "food": ("kitchen", "household", "for sale", "stores", "offerings"), "bottle": ("kitchen", "household", "for sale", "stores", "offerings"),
         "book": ("papers",), "paper": ("papers",), "ingredient": ("kitchen", "for sale", "offerings", "household"), "tool": ("tools",), "weapon": ("tools", "for sale"), "ingot, ore or hide": ("tools", "stores", "for sale")}
BY_KIND = {"bed": "bed", "seat": "seat", "table": "table", "shelf": "shelf", "station": "place of work", "rug": "rug or hide on the floor"}
WORDS = (("sack", "sack"), ("barrel", "barrel"), ("cask", "barrel"), ("crate", "crate"), ("long box", "crate"), ("dunmer box", "crate"), ("basket", "basket"), ("washstand", "bucket or tub"), ("bucket", "bucket or tub"), ("trough", "bucket or tub"), ("tub", "bucket or tub"),
         ("jar", "bucket or tub"), ("firewood", "firewood"), ("chest of drawers", "wardrobe or cupboard"), ("drawers", "wardrobe or cupboard"), ("cupboard", "wardrobe or cupboard"), ("wardrobe", "wardrobe or cupboard"), ("dresser", "wardrobe or cupboard"),
         ("night table", "wardrobe or cupboard"), ("end table", "wardrobe or cupboard"), ("sideboard", "wardrobe or cupboard"), ("cabinet", "wardrobe or cupboard"), ("chest", "chest"), ("coffer", "chest"), ("trunk", "chest"), ("locker", "chest"), ("strongbox", "chest"), ("shelf", "shelf"), ("shelves", "shelf"), ("rack", "shelf"), ("bookcase", "shelf"),
         ("rug", "rug or hide on the floor"), ("mat", "rug or hide on the floor"), ("altar", "altar or shrine"), ("shrine", "altar or shrine"), ("offering", "altar or shrine"), ("votive", "altar or shrine"), ("drying", "dried goods hung up"), ("herb", "dried goods hung up"), ("resin", "dried goods hung up"),
         ("hanging fish", "dried goods hung up"), ("hanging meat", "dried goods hung up"), ("bench", "seat"), ("rope", "cart, rope or boat gear"), ("net", "cart, rope or boat gear"), ("cart", "cart, rope or boat gear"), ("weapon rack", "weapon rack"), ("table", "table"), ("desk", "table"), ("counter", "table"))
HANGS = ("panel", "star", "feather", "banner", "tapestry", "painting", "hanging", "map", "mirror", "shield")


def kinds_of(word: str, piece: dict) -> set:
    """The kinds of thing, in the words of `contents`, a piece of ours stands for."""
    out = {k for w, k in WORDS if f" {w}" in f" {word}" or f" {word}".endswith(f"{w}s")}
    if piece.get("kind") in BY_KIND:
        out.add(BY_KIND[piece["kind"]])
    if piece.get("kind") == "hung" and any(w in word for w in HANGS):
        out.add("hanging")
    return out


@lru_cache
def _read(place: str) -> dict:
    """The rooms' own floor and wall as last measured (density), where they were."""
    f = STATE / f"furnish-density-{place}.json"
    f = f if f.exists() else HERE.parents[2] / "newworld/sources/furnish" / place / "targets.json"      # a machine with no game file reads the repository's
    return json.loads(f.read_text()) if f.exists() else {}


def size(place: str, room: str, record: dict) -> tuple[float, float]:
    """(floor in square metres, wall in metres): as the room was last measured, else as its record draws it."""
    was = _read(place).get(room) or {}
    if was.get("floor_m2") and was.get("wall_m"):
        return was["floor_m2"], was["wall_m"]
    floor = wall = 0.0
    for r in record.get("rooms") or []:
        q = r.get("outline") or []
        floor += float(r.get("area") or 0)
        wall += sum(math.dist(a, b) for a, b in zip(q, [*q[1:], *q[:1]], strict=True))
    return floor, wall


def like(place: str, room: str, record: dict, furnish: dict) -> str:
    """The kind of Skyrim's rooms this one is read against, as the run settles it."""
    from . import household
    who = {}
    try:
        who = household.facts(place, room, record)
    except (SystemExit, Exception):  # noqa: BLE001 - a room its place has no record of yet is read by its own words
        who = {}
    says = str(furnish.get("about") or "").split(".")[0] if furnish.get("kind") == "office" else ""
    return fuller.of_kind(furnish.get("kind") or "home", int(who.get("wealth") or 2), f"{record.get('title') or ''} {who.get('trade') or ''} {says}".lower())[1]


@lru_cache
def middle_floor(kind: str) -> float:
    return statistics.median(r["floor_m2"] for r in json.loads(fuller.SKYRIM.read_text())["rooms"][kind].values())


def counts(kind: str, floor: float, wall: float) -> dict:
    """What a room of this kind and size has at the middle of Skyrim's."""
    m = fuller.measured()[kind]
    mid = {k: v[fuller.MIDDLE] for k, v in m.items() if isinstance(v, list)}
    return dict(covered=(1 - mid["floor_bare"]) * floor, walls=mid["wall_used"] * wall, furniture=mid["furniture_10m2"] * floor / 10, small=mid["small_10m2"] * floor / 10, hung=mid["hung_10m_wall"] * wall / 10)


def wanted(kind: str, floor: float, record: dict, furnish: dict) -> list:
    """The kinds of thing nearly every one of Skyrim's rooms of this kind has, but for what other steps give and what the
    room says it does without. A room under half the floor of Skyrim's is a part of a house, and is asked only for what so much floor has one of."""
    small = floor < 0.5 * middle_floor(kind)
    out = list(dict.fromkeys(SAME.get(k, k) for k, v in contents.read()[kind]["holds"].items() if v["rooms"] >= ALWAYS and (not small or v["of_100m2"] * floor / 100 >= 1)))
    no = {*NOT_ASKED, *(furnish.get("without") or {})}
    if (record.get("built") or {}).get("sleeps") == 0:
        no.add("bed")
    return [k for k in out if k not in no]


def written(furnish: dict, pieces: dict) -> dict:
    """What a list comes to, by its words alone: floor under it, wall behind it, pieces, tops, the kinds of thing."""
    got = dict(covered=0.0, walls=0.0, furniture=0, hung=0, tops=0.0, kinds=set())
    for r in furnish["things"]:
        put = r.get("put") or {}
        if r.get("role") == "goods":
            got["kinds"] |= {k for k, of in LOOSE.items() if r.get("goods") in of}
            continue
        p = pieces.get(r.get("piece"))
        if p is None:
            continue
        wide, deep = p.get("size", (0.8, 0.8))[:2]          # five of our words are measured only when a run opens their shape
        got["kinds"] |= kinds_of(r["piece"], p)
        if p.get("tops") or p.get("kind") in ("table", "shelf"):
            got["tops"] += wide * deep * (4 if p.get("kind") == "shelf" else 1)
        if not {"on", "over", "hung"} & set(put) and p.get("kind") != "rug":
            got["covered"] += wide * deep
            got["furniture"] += 1
        if {"against", "corner", "fills", "hung"} & set(put):
            got["walls"] += max(wide, deep) if "hung" in put else wide
        if {"hung", "over"} & set(put):
            got["hung"] += 1
    return got


# measured on Thorn's 80 finished rooms (25 December): with the run's own filling, a list at these parts of the middle came to the mark in every room but the smallest
FLOOR, WALLS = 0.85, 0.5
HIS = 0.5            # of the middle: the least of its floor that is the author's own, by the room's people; past it the command makes up what is short
MARK = 0.9           # of the middle: a placed room at this much of its floor and walls is as full as Skyrim's


def lacks(kind: str, floor: float, wall: float, record: dict, furnish: dict, pieces: dict) -> list:
    """What a list is short of before it is placed, in words; nothing where it will do."""
    want, has, no = counts(kind, floor, wall), written(furnish, pieces), furnish.get("without") or {}
    out = []
    if has["covered"] < FLOOR * want["covered"] and "floor" not in no:
        out.append(f"{has['covered']:.1f} m2 of floor under furniture: write to {OVER * want['covered']:.1f} ({kind}: Skyrim's middle {want['covered']:.1f})")
    if has["walls"] < WALLS * want["walls"] and "walls" not in no:
        out.append(f"{has['walls']:.1f} m of wall used: write to {WALLS * OVER * want['walls']:.1f} at least (Skyrim's middle {want['walls']:.1f})")
    if none := [k for k in wanted(kind, floor, record, furnish) if k not in has["kinds"]]:
        out.append(f"none of these, which nearly every {kind} of Skyrim's has: {', '.join(none)}")
    return out


def amounts_only(kind: str, floor: float, wall: float, record: dict, furnish: dict, pieces: dict) -> bool:
    """Whether a thin list has all its room is known by and wants amounts alone, which the command itself makes up on free wall (topup)."""
    return written(furnish, pieces)["covered"] >= HIS * counts(kind, floor, wall)["covered"] and not any(q.startswith("none of") for q in lacks(kind, floor, wall, record, furnish, pieces))


def short(much: dict, kind: str) -> str:
    """How far under the mark a placed room is, in square metres and metres to add; empty where it is at it."""
    want = counts(kind, much["floor_m2"], much["wall_m"])
    f = MARK * want["covered"] - (1 - much["floor_bare"]) * much["floor_m2"]
    w = MARK * want["walls"] - much["wall_used"] * much["wall_m"]
    return " and ".join(f"{v * OVER:.1f} {of}" for v, of in ((f, "m2 of floor under furniture"), (w, "m of wall used")) if v > 0.05)


def why(place: str, room: str, base: Path | None = None) -> str:
    """A room's last run in one look: how full it came out, all it wants still, and each thing left out with the reason."""
    out = (base or Path.home() / ".argonia/scratch/furnish") / place / room
    if not (out / "taken.json").exists():
        return f"{room}: " + ((out / "broke.txt").read_text().strip().splitlines()[-1] if (out / "broke.txt").exists() else "no run of it")
    got = json.loads((out / "taken.json").read_text())
    said = [f"{room}: {got['verdict']}, {got.get('like')}"]
    if (much := got.get("much")) and got.get("like"):
        c = counts(got["like"], much["floor_m2"], much["wall_m"])
        said[0] += (f": {(1 - much['floor_bare']) * much['floor_m2']:.1f} m2 of floor under furniture (Skyrim's middle {c['covered']:.1f}), {much['wall_used'] * much['wall_m']:.1f} m of wall used ({c['walls']:.1f}), "
                    f"{got.get('added', 0)} pieces of the run's own")
        said.append(f"  SHORT: add {more}" if (more := short(much, got["like"])) else "  at the mark")
    if got.get("owed"):
        said.append(f"  must stand and does not: {', '.join(got['owed'])}")
    said += [f"  {i}: {w}" for i, w in (got.get("back") or {}).items()]
    return "\n".join([*said, *(f"  {w}" for w in [*(got.get("walking") or []), *(got.get("goods_said") or [])])])


def told(kind: str, floor: float, wall: float, record: dict, furnish: dict) -> str:
    c = counts(kind, floor, wall)
    return (f"{kind}, {floor:.0f} m2 of floor, {wall:.0f} m of wall: write {OVER * c['covered']:.1f} m2 of floor under furniture, {OVER * c['walls']:.1f} m of wall used, {OVER * c['furniture']:.0f} pieces of furniture or more, "
            f"{c['hung']:.0f} things hung, {c['small']:.0f} small things; must have: {', '.join(wanted(kind, floor, record, furnish))}\n{contents.told(kind, floor)}")


def table(src: Path) -> dict:
    """The city's pieces and ours, by their words, read as files: the kit's own table and what each city's kit has made for itself."""
    out = {**json.loads((HERE / "words_dressing.json").read_text()), **json.loads((HERE / "words.json").read_text())["pieces"]}
    kit = next((p / "kits/core/furnish" for p in (src, *src.resolve().parents) if (p / "kits/core/furnish/table.json").exists()), None)
    for f in [kit / "table.json", *sorted((kit / "made").glob("*.json"))] if kit else []:
        out.update(json.loads(f.read_text())["pieces"])
    return out


def at_mark(out: Path) -> bool:
    """Whether the room's last run came to the mark, whatever else it had to mend: its list has filled it once and is not asked for more."""
    f = out / "taken.json"
    got = json.loads(f.read_text()) if f.exists() else {}
    return bool(got.get("much") and got.get("like")) and not short(got["much"], got["like"])


def unknown(src: Path, names: list) -> dict:
    """{room: what is wrong} of the lists that ask for pieces by words the kit's table and ours have not: such a piece would be left out in silence and the room
    written emptier than it stood (Thorn's rooms placed with Gideon's table lost their beds so)."""
    pieces, out = table(src), {}
    for n in names:
        rows = json.loads((src / n / "furnish.json").read_text())["things"]
        lost = sorted({str(r.get("piece")) for r in rows if r.get("role") != "goods" and not r.get("made") and r.get("piece") not in pieces})
        if lost:
            out[n] = [f"no piece is called: {', '.join(lost)}: say a word there is (`check-words`), or give the lists in the kit whose words they are (--from)"]
    return out


def of(place: str, src: Path, names: list, base: Path | None = None) -> dict:
    """{room: what its list is short of} for those that are."""
    pieces, out, stands = table(src), {}, _read(place)
    for n in names:
        if (stands.get(n) or {}).get("under") == [] and (stands[n].get("things") or 0) > 0:      # it stands at the figure: it is placed again for another cause, and never written emptier
            continue
        if at_mark((base or Path.home() / ".argonia/scratch/furnish") / place / n):
            continue
        his, record = (json.loads((src / n / q).read_text()) for q in ("furnish.json", "room.json"))
        if got := lacks(like(place, n, record, his), *size(place, n, record), record, his, pieces):
            out[n] = got
    return out


def made_up(place: str, src: Path, names: list) -> list:
    """Those of the thin lists the command brings to their count by itself."""
    pieces, out = table(src), []
    for n in names:
        his, record = (json.loads((src / n / q).read_text()) for q in ("furnish.json", "room.json"))
        if amounts_only(like(place, n, record, his), *size(place, n, record), record, his, pieces):
            out.append(n)
    return out


def main(argv: list) -> int:
    if argv[:1] == ["why"]:
        print("\n".join(why(argv[1], n) for n in argv[2:]))
        return 0
    if not argv or "--from" not in argv:
        print(__doc__)
        return 2
    place, src = argv[0], Path(argv[argv.index("--from") + 1])
    names = argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else sorted(p.name for p in src.iterdir() if (p / "room.json").exists())
    if "--told" in argv:
        for n in names:
            record, f = json.loads((src / n / "room.json").read_text()), src / n / "furnish.json"
            his = json.loads(f.read_text()) if f.exists() else {}
            print(f"{n}: {told(like(place, n, record, his), *size(place, n, record), record, his)}\n")
        return 0
    names = [n for n in names if (src / n / "furnish.json").exists()]
    got = of(place, src, names)
    for n, w in got.items():
        print(f"{n}: not enough\n" + "\n".join(f"  {q}" for q in w))
    print(f"{place}: {len(names)} lists read, {len(got)} to add to before they are placed")
    return 1 if got else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
