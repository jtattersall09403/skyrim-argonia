"""A place's rooms as Skyrim keeps its towns' (docs/research/skyrim/routines-and-locks.md): who owns each room, whether
it is public, the lock on its way-in door by the household's wealth, and the key every member carries.

Skyrim.esm's towns (Riverwood, Whiterun, Riften, Ivarstead, measured by `ArgoniaPlugin lockstudy`):
- a home is owned by its household's faction, not a public area, and its door's inner side carries a lock (level 0 in
  Riverwood and Whiterun's plain homes, Apprentice in Ivarstead and Riften's poorer homes, Adept in Riften's better
  ones, Expert at Black-Briar Manor) whose key every member of the household carries;
- a shop is owned by its shop's faction, not public, locked Adept (13 of 15), its key with every person who works it;
- an inn, a temple (a spell-trader's hall),  a jail, a barracks or a guard house is owned and public, with no lock on its door;
  a spell-trader's own household home stays a private home (an inn stays public though its keeper lives there) (Falion's House, Arcadia's Cauldron);
- an unlocked home's way-in door has no owner (21 of the 25 open private homes, Korir's and Lemkil's).
"""
from __future__ import annotations

HOME_LEVEL = {"W1": None, "W2": "Novice", "W3": "Apprentice", "W4": "Adept", "W5": "Expert"}
SHOP_LEVEL = "Adept"
LEVELS = {"Novice": 1, "Apprentice": 25, "Adept": 50, "Expert": 75}
WEALTH_RANK = {"W1": 1, "W2": 2, "W3": 3, "W4": 4, "W5": 5}
TRADERS = {"merchant", "smith", "apothecary", "fence"}
PUBLIC_WORK = {"innkeeper", "spell-trader"}   # an inn; a healer's or priest's hall, as Skyrim's temples


def kinds(people: list[dict], households: dict[str, dict], persons: dict[str, dict]) -> dict[str, dict]:
    """Each room's kind from who lives and works in it: {space: {kind: home|shop|public, household, holders, wealth}}.
    `people` are the place's people.jsonl rows (role, home, work); `households` {id: {home_space}}; `persons` {id:
    {household_id, wealth}}. A room nobody lives or works in has no kind and is left as it stands."""
    out: dict[str, dict] = {}
    by_home: dict[str, str] = {}
    for hid, h in households.items():
        if h.get("home_space") and h["home_space"] != "exterior":
            by_home[h["home_space"]] = hid
    for space, hid in sorted(by_home.items()):
        members = [pid for pid, p in persons.items() if p.get("household_id") == hid]
        if not members:
            continue
        roles = {r.get("role") for r in people if r.get("id") in members}
        best = max((persons[m].get("wealth") or "W2" for m in members), key=lambda w: WEALTH_RANK.get(w, 2))
        out[space] = {"kind": "public" if roles and roles <= {"guard"} else "home", "household": hid,
                      "holders": sorted(members), "wealth": best}
    for r in people:
        space = (r.get("work") or {}).get("space")
        if not space or space == "exterior":
            continue
        role = r.get("role")
        if role == "innkeeper" or (role in PUBLIC_WORK and out.get(space, {}).get("kind") != "home"):  # a spell-trader's own home stays private (Falion's)
            room = out.setdefault(space, {"household": None, "holders": [], "wealth": None})
            room["kind"] = "public"
        elif role in TRADERS:
            room = out.setdefault(space, {"kind": "shop", "household": None, "holders": [], "wealth": None})
            if room["kind"] == "home":
                room["kind"] = "shop"
            if room["kind"] == "shop" and r["id"] not in room["holders"]:
                room["holders"] = sorted(room["holders"] + [r["id"]])
            room.setdefault("trader", r["id"])
    return out


# The share of homes Skyrim keeps locked, by kind of place (people-in-places.md section 1, finding 5; town-life.md
# rule 34): a city's 48%, a town's 21%, a village's or farm's 0 to 30%; a camp's huts as a village's.
LOCKED_SHARE = {"city": 0.48, "hold-capital": 0.35, "town": 0.21}
LOCKED_SHARE_ELSE = 0.15


def open_homes(rooms: dict[str, dict], kind: str | None) -> set[str]:
    """The homes left unlocked so the kind's share stays locked: the poorest first (the richest keep their locks),
    ties by the room's name. Returns their spaces."""
    homes = sorted((sp for sp, r in rooms.items() if r.get("kind") == "home"),
                   key=lambda sp: (WEALTH_RANK.get(rooms[sp].get("wealth") or "W2", 2), sp))
    locked = round(LOCKED_SHARE.get(kind or "", LOCKED_SHARE_ELSE) * len(homes))
    return set(homes[:len(homes) - locked])


def level(room: dict) -> str | None:
    """The lock on a room's way in: none for a public room, Adept for a shop, a home's by its richest member."""
    if room["kind"] == "public":
        return None
    if room["kind"] == "shop":
        return SHOP_LEVEL
    return HOME_LEVEL.get(room.get("wealth") or "W2")


def way_in(refs: list[dict], space: str) -> list[dict]:
    """The doors of a room that lead outside (the inner side of its way in, where Skyrim keeps the lock)."""
    return [r for r in refs if r.get("space") == space and ((r.get("door") or {}).get("to_space") == "exterior")]
