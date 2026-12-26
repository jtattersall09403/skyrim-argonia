"""What a room its builder left barer than Skyrim's rooms of its kind has more of (decision 0034), and how much: the lists and the
figures. Where it goes on the walls is `walls`; the goods on tops he said nothing of are given here."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKYRIM = HERE.parents[2] / "newworld/sources/life/skyrim_rooms.json"
LOW, MIDDLE = 0, 1


@lru_cache
def said() -> dict:
    return json.loads((HERE / "fuller.json").read_text())


@lru_cache
def measured() -> dict:
    return json.loads(SKYRIM.read_text())["kinds"]


def of_kind(kind: str, wealth: int, words: str = "") -> tuple[str, str]:
    """(the kind of our lists, the kind of Skyrim's rooms it is read against)."""
    if any(w in words for w in ("book", "librar", "archive", "scriptor", "copyist", "scribe")) and kind in ("shop", "office", "books"):
        return "books", said()["kinds"]["books"] if kind != "shop" else "general store"
    if kind == "office" and re.search(r"\b(hearing|court|council|audience)", words):      # where people sit before somebody, not where goods are kept
        kind = "hall"
    if kind in ("home", "lodge") and wealth >= 4:
        return "rich", said()["rich"]
    ours = said()["same"].get(kind, kind)
    return ours if ours in said()["stand"] else "home", said()["kinds"].get(kind, "home")


KIN = re.compile(r"\b[\w-]+(?:'s|s')\s+(?=(?:widow(?:er)?|wife|husband|son|daughter|child|children|mother|father|sister|brother|partner|orphan|heir)\b)")


def words(kind: str, culture: str, wealth: int, trade: str = "") -> tuple[list, list, list]:
    """(what may stand there, what may hang on the walls, what may hang from the roof over a table), the most fitting first: what
    the work done there needs, by the trade of whoever lives or works there, before what any room of its kind has (in a store after it). A guard's
    widow is no guard: the trade of whoever a person is kin to is not theirs."""
    trade = KIN.sub("", trade)
    of, his = said()["stand"][kind], [t for t in said()["trades"] if trade and re.search(rf"\b({t['of']})", trade)][:2]
    stand = [w for t in his for w in t["stand"]]
    hangs = said()["hang"]
    hang = hangs[kind] if kind in hangs and kind != "rich" else hangs.get(culture) or hangs["rich" if wealth >= 3 else ""]
    own = of.get(culture) or of[""]
    if kind in ("store", "hold", "cellar"):        # full of what is stored there; its clerk's shelves come after
        stand, own = own, stand
    return (list(dict.fromkeys([*stand, *own])), list(dict.fromkeys([*(w for t in his for w in t.get("hang", ())), *hang])),
            [w for t in his for w in t.get("over", ())])


def to_hang(room, wall: float, aim: dict) -> int:
    """How many things more hang in the middle of its kind."""
    return max(0, round(aim["hung_10m_wall"][MIDDLE] * wall / 10) - sum(t.piece["kind"] in ("hung", "over") for t in room.things.values()))


def tops(room, rows: list, kind: str, empty: set) -> list:
    """A goods row for each table, shelf and drawers nobody said anything of, his and those added; a seat, a bed, a lid and what a
    builder said stays empty keep nothing."""
    said_of = {(r.get("put") or {}).get("on") for r in rows}
    by = {r["id"]: r for r in rows}
    out = []
    for i, t in room.things.items():
        r = by.get(i)
        lid = t.piece["kind"] == "container" and not any(w in str(r and r.get("piece")) for w in ("drawers", "cupboard", "dresser", "barrel"))
        if r is None or i in said_of | empty or lid or not t.piece.get("tops") or t.piece["kind"] not in ("table", "shelf", "container", "hung") or t.piece["size"][0] < (0.25 if t.piece["kind"] == "shelf" else 0.5):
            continue
        what = said()["goods"][kind]
        if what == "for sale" and not r.get("more"):
            what = "for sale" if t.piece["kind"] == "shelf" else "household"
        if what == "household" and re.search(r"\b(book|scroll|map)", str(r.get("piece"))):       # made for books: they stand in it
            what = "papers"
        out.append(dict(id=f"{i}-holds", goods=what, role="goods", put={"on": i}, why="", more=True))
    return out


def below(got: dict, aim: dict) -> tuple[list, list]:
    """(what is under the middle of its kind, what is under the barest tenth of it), in words, for the room as it was placed."""
    ask = (("floor_bare", -1, "floor covered", lambda v: f"{1 - v:.0%}"), ("wall_used", 1, "of the walls used", lambda v: f"{v:.0%}"), ("furniture_10m2", 1, "pieces of furniture to 10 m2", str),
           ("small_10m2", 1, "small things to 10 m2", str), ("hung_10m_wall", 1, "things hung to 10 m of wall", str), ("tops_bare", -1, "of its tops with something on them", lambda v: f"{1 - v:.0%}"))
    under, bare = [], []
    for k, way, name, show in ask:
        low, mid = (aim[k][0], aim[k][1]) if way > 0 else (aim[k][2], aim[k][1])
        if (got[k] - mid) * way < 0:
            under.append(f"{show(got[k])} {name}, Skyrim's {show(mid)}")
        if (got[k] - low) * way < 0:
            bare.append(f"{show(got[k])} {name}, Skyrim's barest {show(low)}")
    return under, bare
