"""What each container of a furnished room has in it, written into the place's stock source from the furnishing's own
record of it (`<room>/taken.json`: the ref, whose it is, what its builder said is in it, its lock) and fill.json's
words. A row that is already in the source is left as it is, so a hand's row stands; the tool's own row of a container
that is gone goes with it, and `--again` writes the tool's own rows afresh. A written furnishing run does this itself
(placing/rooms.py). A locked chest whose words say who has the key gets the key, held by that person. Last, what the room's
programme gives the player (`promised`): its locked chest, and a skill book that lies nowhere in the room.

    python -m tools.places.stock.fill <place> --rooms <folder of <room>/taken.json> [--again]
    python -m tools.places.stock.fill <place> --placed     every container that stands in the place's own files with no
                                                           row yet (a street's barrels, a hand-laid room's chest)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path

from tools.places.stock import owners

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).parent
DB = ROOT / "newworld" / "story" / "data" / "db"
LOCKS = [None, "Novice", "Apprentice", "Adept", "Expert", "Master"]
SECURE = ["S1", "S2", "S2", "S3", "S4", "S5"]
MARK = "fill:words"      # the cite every row of this tool carries
NAMED_LOCK = re.compile(r"\b(Novice|Apprentice|Adept|Expert|Master) lock", re.I)


def lock_said(words: str) -> int:
    """The lock a container's words give it: the level they say, an Apprentice's for one they only call locked, else none."""
    m = NAMED_LOCK.search(words or "")
    return LOCKS.index(m[1].capitalize()) if m else 2 if re.search(r"\blocked\b|\bstrongbox\b|, locked$", words or "", re.I) else 0


def rows(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def pick(of: list, seed: str):
    return of[int(hashlib.sha1(seed.encode()).hexdigest(), 16) % len(of)]


def owner_of(words: str, room: str, folk: list[dict], place: str) -> dict:
    """Whose a container is: the person its words say, else the household that lives in the room, else its workers',
    else the watch's or the town's."""
    said = next((p for p in folk if p["name"] == words or p["name"].split()[-1] == words), None)
    home = next((p for p in folk if p.get("home") == room), None)
    if said is None and re.search(r"\bwatch\b|guard|gaoler", words or ""):
        return {"owner_faction": f"{place}.guard"}
    works = next((p for p in folk if (p.get("work") or {}).get("space") == room and p.get("cast") != "guard"), None)
    p = said or home or works
    return {"person": p["id"], "owner_household": p["household"]["id"]} if p and p.get("household") else {"owner_faction": f"{place}.town"}


OPEN_NEAR = 600.0       # units: out of doors a thing this near where a person works is that person's
LAW = re.compile(r"^EvidenceChest")   # the law's own chests: the game fills them


def whose_outside(pos: list[float], folk: list[dict], place: str) -> dict:
    """Whose a container out of doors is in a place people live in: the nearest worker's of that street, else the town's."""
    near = [(math.dist(pos[:2], p["work"]["pos"][:2]), p["id"], p) for p in folk
            if (p.get("work") or {}).get("pos") and (p["work"].get("space") or "exterior") == "exterior" and p.get("role") != "guard"]
    d, _, p = min(near, default=(9e9, "", {}))
    return {"person": p["id"], "owner_household": p["household"]["id"]} if d <= OPEN_NEAR and p.get("household") else {"owner_faction": f"{place}.town"}


def placed(place: str, doc: dict, folk: list[dict], table: dict, bases, root: Path) -> list[dict]:
    """The containers standing in the place's files with no row, as a furnishing run's `taken`: each with what it is, the
    words it was laid with and whose it is. `bases(keys)`: the catalogue's facts of the bases."""
    have = {(c["space"], c["ref"]) for c in doc.get("containers") or []}
    pdir = root / "newworld/places" / place
    stand = {f.parent.name: [r for r in rows(f) if not r.get("removed")] for f in sorted((pdir / "spaces").glob("*/refs.jsonl"))}
    facts = bases({r["base"] for rs in stand.values() for r in rs if r.get("base")})
    wild = next((d["disposition_id"] != "friendly" for d in rows(root / "newworld/story/data/db/place_danger.jsonl") if d["place_id"] == place), False)
    open_tier = next((int(p["open_tier_id"][1:]) for p in rows(root / "newworld/story/data/db/place_wealth.jsonl") if p["place_id"] == place), 1)
    out = []
    for space, rs in stand.items():
        got = {}
        for r in rs:
            b = facts.get(r.get("base")) or {}
            edid = b.get("edid") or ""
            if b.get("type") != "CONT" or (space, r["id"]) in have or LAW.search(edid):
                continue
            c = {"ref": r["id"], "piece": next((k for pat, k, _ in table["pieces"] if re.search(pat, edid, re.I)), "chest"),
                 "contents": next((w for pat, _, w in table["pieces"] if re.search(pat, edid, re.I)), "household"),
                 "why": r.get("why") or "", "lock": 0}
            if wild:
                c |= {"who": {}, "open": open_tier}
            elif space == "exterior":
                c["who"] = whose_outside(r["pos"], folk, place)
            got[r["id"]] = c
        if got:
            out.append({"room": space, "containers": got})
    return out


def said_of(asked: set, bases) -> dict:
    """{base: what the catalogue says of it}."""
    if asked and bases is None:
        from tools.places.draft import io
        bases = io.catalogue_bases
    return bases(asked) if asked else {}


def only_what_opens(place: str, ran: list, bases, stood: dict) -> None:
    """A run's own list names what it posed, and a room it posed may never have been written: only a container that stands in
    the place's files holds a row. The city's own table with a shelf under it opens for nobody either: what its builder says
    is on it lies there as goods. `stood`: {(space, ref): base} of the files."""
    asked = {b for r in ran for c in (r.get("containers") or {}).values() if (b := stood.get((r["room"], c.get("ref"))))}
    kinds = said_of(asked, bases)
    for r in ran:
        r["containers"] = {k: c for k, c in (r.get("containers") or {}).items() if (at := (r["room"], c.get("ref"))) in stood
                           and (kinds.get(stood[at]) or {}).get("type") in (None, "CONT")}


def things(why: str, contents: str, table: dict) -> tuple[list, bool]:
    """(the table's entries for a container's words, whether nothing in it is to be taken)."""
    got = [of for pat, of in table["words"] if re.search(pat, why or "", re.I)]
    if got and not got[0]:
        return [], True
    return ([e for of in got[:2] for e in of] or table["contents"].get(contents) or [])[:3], False


def row(room: str, cid: str, c: dict, who: dict, band: dict, race: str, ceiling: int, scale: dict, items: dict, table: dict) -> dict:
    seed, why, lock = f"{room}/{cid}", c.get("why") or "", int(c.get("lock") or 0) or lock_said(c.get("why") or "")
    tiers = [t["id"] for t in scale["tiers"]]
    top = ceiling if who.get("owner_faction") or band["top_tier"] == "ceiling" else min(ceiling, tiers.index(band["top_tier"]) + 1)
    store = bool(re.search(table["store"], why, re.I)) and lock == 5
    if store:                     # the city's money under one lock: the place's best, whoever has the key
        top = ceiling
    if c.get("contents") in ("stolen", "evidence") or re.search(table["seized"], why, re.I):
        top = min(top, 3)         # what the watch took off people is never the place's best
    rank = max(1, min(max(lock, 1 if who else c.get("open", 1)), top))   # what is nobody's lies at the place's open tier
    tier = scale["tiers"][rank - 1]
    give, money = bool(c.get("give")), bool(re.search(table["money"], why, re.I))
    entries, none = things(why, c.get("contents") or "", table)
    if give or store or lock >= 2 and not money and "treasure" not in entries:
        entries = ["treasure", *[e for e in entries if e != "treasure"]]
    share = scale["budget"]["owner_share"]["faction" if who.get("owner_faction") else band["id"] if who else "none"]
    left, out = tier["value_max"] * share, []
    for n, e in enumerate(entries):
        if e == "wear":
            of = [i for i in table["clothes"].get(race) or [] if tiers.index(items[i]["stock_tier_id"]) < rank and items[i]["value"] <= left] or table["clothes"][""]
            e = [of, 1, "clean, and folded away"]
        elif e == "treasure":
            r = next((r for r in range(rank, 0, -1) if any(items[i]["value"] * k <= left for i, k, _ in table["treasure"][f"T{r}"])), None)
            if r is None:
                continue
            e = pick([t for t in table["treasure"][f"T{r}"] if items[t[0]]["value"] * t[1] <= left], seed)
            e = [[e[0]], e[1], e[2]]
        item = pick(e[0], f"{seed}/{n}")
        # clothes and food are nobody's budget but the poorest tier's: a thing over what is left stays out
        base = items[item]
        if tiers.index(base["stock_tier_id"]) + 1 > rank or any(o["item"] == item for o in out):
            continue
        count = min(e[1], int(left // base["value"]) if base["value"] else e[1])
        if count < 1:
            continue
        left -= base["value"] * count
        out.append({"item": item, "count": count, "why": e[2]})
    low, high = tier["gold"] if lock else band["home"]
    gold = 0
    if not none and (money or give or c.get("contents") in ("valuables", "money")):
        gold = round((low + (high - low) * (int(hashlib.sha1(seed.encode()).hexdigest()[:4], 16) / 65535) * 0.6) / 5) * 5
    r = {"ref": c["ref"], "space": room, "kind": next((k for k in ("barrel", "urn", "sack") if k in c["piece"]), "chest"), "security": SECURE[lock] if who or lock else "S0", "tier": tier["id"],
         "gold": gold, "items": out}
    if lock:
        r["lock"] = LOCKS[lock]
    r |= {k: v for k, v in who.items() if k != "person"}
    r["why"] = f"{why or c.get('contents') or c['piece']}: best tier {tier['id']}, {'behind ' + ('a ' if lock in (1, 5) else 'an ') + LOCKS[lock] + ' lock' if lock else 'owned and unlocked' if who else 'no one owns it, and it is open'} ({r['security']})"
    r["cites"] = [MARK] + ([f"person:{who['person']}"] if who.get("person") else [])
    if lock and who.get("person") and re.search(r"\bkeys?\b|\b(his|her)\b", why):
        r["key"] = {"name": "Strongbox Key" if lock > 2 else "Chest Key", "person": who["person"], "why": "it is their own chest"}
    return r


def moved_on(kept: list[dict], stood: set) -> list[dict]:
    """The rows, each written by hand for a chest of our own placing that a later run of its room took away, given to a chest that stands in the room now: one of
    the same kind first, in place of the contents this tool had put there. With no such chest the row stays, and the stock rules tell of it."""
    gone = [c for c in kept if MARK not in (c.get("cites") or []) and c["ref"].startswith("LAY") and (c["space"], c["ref"]) not in stood and c["space"] != "exterior"]
    lent: set = set()
    for c in gone:
        free = [x for x in kept if x["space"] == c["space"] and MARK in (x.get("cites") or []) and (x["space"], x["ref"]) in stood and id(x) not in lent
                and not x.get("promise") and not x.get("give")]
        if free:
            to = min(free, key=lambda x: (x.get("kind") != c.get("kind"), x["ref"]))
            lent.add(id(to))
            c.update({k: to[k] for k in ("ref", "kind") if k in to})
    return [x for x in kept if id(x) not in lent]


def fill(place: str, taken: Path | None, again: bool = False, root: Path = ROOT, bases=None) -> tuple[dict, dict]:
    """(the place's stock source with a row for each container, what was done). No `taken`: the containers that stand in
    the place's own files (`placed`)."""
    table, scale = json.loads((HERE / "fill.json").read_text()), json.loads((root / "newworld/sources/stock/scale.json").read_text())
    items = {i["id"]: i for i in json.loads((root / "newworld/sources/stock/items.json").read_text())["items"]}
    folk = owners.housed(rows(root / "newworld/places" / place / "people.jsonl"), root / "newworld/story/data/db")
    who_is = {p["id"]: p for p in rows(root / "newworld/story/data/db/person.jsonl") if p["place_id"] == place}
    ceiling = next(int(p["ceiling_tier_id"][1:]) for p in rows(root / "newworld/story/data/db/place_wealth.jsonl") if p["place_id"] == place)
    bands = {b["id"]: b for b in scale["person_wealth_bands"]}
    doc = json.loads((root / "newworld/sources/stock/places" / f"{place}.json").read_text())
    ran = placed(place, doc, folk, table, bases, root) if taken is None else [json.loads(f.read_text()) for f in sorted(Path(taken).glob("*/taken.json"))]
    # an outdoor space (a tent in a yard) is a part of the exterior: its people are those whose bed it furnished
    stands_in = {r["id"]: r.get("layout") for f in [root / "newworld/places" / place / "spaces/exterior/refs.jsonl"] if f.exists() for r in rows(f)}
    abed = {stands_in.get((p.get("bed") or {}).get("ref")): p for p in reversed(folk)}
    stand: dict[str, set] = {"exterior": set(stands_in)} if stands_in else {}      # a run of some yards leaves the others' rows
    for t in ran:
        t["yard"], t["room"] = (None, t["room"]) if t.get("room") else (t.get("space"), "exterior")
        stand.setdefault(t["room"], set()).update(c["ref"] for c in (t.get("containers") or {}).values() if "ref" in c)
    stood = {(f.parent.name, x["id"]): x.get("base") for f in (root / "newworld/places" / place / "spaces").glob("*/refs.jsonl")
             for x in rows(f) if not x.get("removed")}
    if taken is not None:
        only_what_opens(place, ran, bases, stood)
    # a chest changed for a thing that opens for nobody (an open crate) takes this tool's row for it with it, and a hand's too where it says there is nothing in it
    def lets_go(c: dict) -> bool:
        return MARK in (c.get("cites") or []) or not c.get("items") and not c.get("gold") and not c.get("give") and not c.get("promise")
    asked = {stood[at] for c in doc.get("containers") or [] if lets_go(c) and (at := (c["space"], c["ref"])) in stood and stood[at]}
    shut = {b for b, q in said_of(asked, bases).items() if (q or {}).get("type") not in (None, "CONT")}
    closed = {at for at, b in stood.items() if b in shut}
    stood = {at: b for at, b in stood.items() if b not in shut}
    kept = [c for c in doc.get("containers") or [] if (MARK not in (c.get("cites") or []) and not (lets_go(c) and (c["space"], c["ref"]) in closed) or (c["space"], c["ref"]) in stood)
            and (taken is None or MARK not in (c.get("cites") or []) or not again or c["space"] not in stand)]
    # (what stands keeps its row: a room left to mend stands as the last run wrote it, whatever this one would have put there)
    have, n = {(c["space"], c["ref"]) for c in kept}, {"written": 0, "kept": len(kept), "empty": 0}
    for t in ran:
        for cid, c in sorted((t.get("containers") or {}).items()):
            if "piece" not in c or (t["room"], c["ref"]) in have:
                continue
            sleeper = abed.get(t["yard"]) if t["yard"] else None
            who = c["who"] if "who" in c else {"person": sleeper["id"], "owner_household": sleeper["household"]["id"]} if sleeper and sleeper.get("household") \
                else owner_of(c.get("owner") or "", t["room"] if not t["yard"] else "", folk, place)
            house = [who_is[p["id"]] for p in folk if p["id"] in who_is and (p.get("household") or {}).get("id") == who.get("owner_household")]
            band = bands[max((p["person_wealth_band_id"] for p in house if p.get("person_wealth_band_id")), default="W3")]
            race = str((who_is.get(who.get("person")) or {}).get("race_id") or "").lower().removesuffix("race")
            r = row(t["room"], f"{t['yard']}/{cid}" if t["yard"] else cid, c, who, band, race, ceiling, scale, items, table)
            kept.append(r)
            n["written"] += 1
            n["empty"] += not r["items"] and not r["gold"]
    if taken is None:
        kept = moved_on(kept, set(stood))
    doc["containers"] = kept
    f = root / "newworld/sources/programmes" / f"{place}.json"
    if f.exists():
        def again(r: dict, words: str, lock: int) -> dict:
            person = next((x.split(":", 1)[1] for x in r["cites"] if x.startswith("person:")), None)
            who = {k: r[k] for k in ("owner_household", "owner_faction", "owner_person") if k in r} | ({"person": person} if person else {})
            band = bands[(who_is.get(person) or {}).get("person_wealth_band_id") or "W3"]
            return row(r["space"], r["ref"], {"ref": r["ref"], "piece": "chest", "why": words, "lock": lock, "give": not things(words, "", table)[0]}, who, band, "",
                       ceiling, scale, items, table)
        def budget(r: dict) -> float:
            person = next((x.split(":", 1)[1] for x in r["cites"] if x.startswith("person:")), None)
            of = "faction" if "owner_faction" in r else (who_is.get(person) or {}).get("person_wealth_band_id") or "W3"
            return next(t["value_max"] for t in scale["tiers"] if t["id"] == r["tier"]) * scale["budget"]["owner_share"][of]
        n["gives"] = promised(doc, json.loads(f.read_text())["rooms"], again, budget, items)
    return doc, n


def promised(doc: dict, gives: list[dict], again, budget, items: dict) -> int:
    """The things a room's programme gives the player, put in this tool's own chests of that room: a `treasure` locks the
    best of them and says what is in it, a `skill-book` that lies nowhere in the room goes into the best one, in place of
    its ordinary goods and behind a better lock where it is worth more than they may be. A hand's row is never changed, and
    a room with no chest its book may lie in owes its gives still (tools/places/serves.py). `again(row, words, lock)`: the
    row written afresh; `budget(row)`: what its goods may be worth. How many gives this put in."""
    n = 0
    for room in gives:
        s, held = room["room"], [c for c in doc.get("containers") or [] if c["space"] == room["room"]]
        lie = {x.get("item") for x in doc.get("loose") or [] if x["space"] == s}
        for g in sorted(room.get("gives") or [], key=lambda g: g["kind"] != "treasure"):       # the lock first, then the book
            mine = sorted((c for c in held if MARK in (c.get("cites") or []) and c["kind"] == "chest"),
                          key=lambda c: (-LOCKS.index(c.get("lock")), -c["gold"], c["ref"]))
            if not mine:
                break
            best = mine[0]
            if g["kind"] == "treasure" and not g.get("open") and not any(c.get("lock") for c in held):
                new = again(best, g["what"], lock_said(g["what"]) or 2)
            elif g["kind"] == "skill-book" and g.get("item") in items and g["item"] not in lie | {i["item"] for c in held for i in c.get("items") or []}:
                worth, words = items[g["item"]]["value"], best["why"].split(": best tier")[0]
                lock, new = LOCKS.index(best.get("lock")), dict(best)
                while worth > budget(new) and lock < 4:
                    lock += 1
                    new = again(best, words, lock)
                if worth > budget(new):
                    continue
                goods = list(new["items"])
                while goods and worth + sum(items[i["item"]]["value"] * i["count"] for i in goods) > budget(new):
                    goods.pop()
                new["items"] = [*goods, {"item": g["item"], "count": 1, "why": g["what"]}]
            else:
                continue
            best |= new
            n += 1
    return n


def level(place: str, taken: Path | None, again: bool = False, root: Path = ROOT, bases=None) -> dict:
    """The place's stock source written with a row for each container of the rooms that ran."""
    path = root / "newworld/sources/stock/places" / f"{place}.json"
    if not path.exists():
        return {"written": 0, "kept": 0, "empty": 0}
    doc, n = fill(place, taken, again, root, bases)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    return n


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("place")
    of = ap.add_mutually_exclusive_group(required=True)
    of.add_argument("--rooms", type=Path)
    of.add_argument("--placed", action="store_true")
    ap.add_argument("--again", action="store_true")
    a = ap.parse_args()
    if a.placed:
        from tools.places.draft import io
        n = level(a.place, None, bases=io.catalogue_bases)
    else:
        n = level(a.place, a.rooms, a.again)
    print(f"{a.place}: {n.get('gives', 0)} gives put in, {n['written']} container rows written, {n['empty']} of them with nothing to take, {n['kept']} left as they were")


if __name__ == "__main__":
    main()
