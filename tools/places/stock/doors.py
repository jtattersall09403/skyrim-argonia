"""A place's rooms as Skyrim keeps its towns' (docs/research/skyrim/routines-and-locks.md): who owns each room, whether
it is public, the lock on its way-in door by the household's wealth, and the key every member carries.

Skyrim.esm's towns (Riverwood, Whiterun, Riften, Ivarstead, measured by `ArgoniaPlugin lockstudy`):
- a home is owned by its household's faction, not a public area, and its door's inner side carries a lock (level 0 in
  Riverwood and Whiterun's plain homes, Apprentice in Ivarstead and Riften's poorer homes, Adept in Riften's better
  ones, Expert at Black-Briar Manor) whose key every member of the household carries;
- a shop is owned by its shop's faction, not public, locked Adept (13 of 15), its key with every person who works it;
- a market hall (traders of two or more households under one roof) is public and unlocked, as an inn;
- an inn, a temple (a spell-trader's hall),  a jail, a barracks or a guard house is owned and public, with no lock on its door;
  a spell-trader's own household home stays a private home (an inn stays public though its keeper lives there) (Falion's House, Arcadia's Cauldron);
"""
from __future__ import annotations

HOME_LEVEL = {"W1": "Novice", "W2": "Novice", "W3": "Apprentice", "W4": "Adept", "W5": "Expert"}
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
                      "holders": sorted(members), "wealth": best, "hall": "leader" in roles}
    for r in people:
        space = (r.get("work") or {}).get("space")
        if not space or space == "exterior":
            continue
        role = r.get("role")
        # a spell-trader's own home stays private (Falion's); a leader's hall where the court's spell-trader works is
        # open to all, as Dragonsreach is (Skyrim.esm WhiterunDragonsreach: flags 161, PublicArea, beds in it, its
        # court wizard's post there; measured 2026-12-20 with ArgoniaPlacesBuild source)
        if role == "innkeeper" or (role in PUBLIC_WORK and (out.get(space, {}).get("kind") != "home"
                                                            or out[space].get("hall"))):
            room = out.setdefault(space, {"household": None, "holders": [], "wealth": None})
            room["kind"] = "public"
        elif role in TRADERS:
            room = out.setdefault(space, {"kind": "shop", "household": None, "holders": [], "wealth": None})
            if room["kind"] == "home":
                room["kind"] = "shop"
            if room["kind"] == "shop" and r["id"] not in room["holders"]:
                room["holders"] = sorted(room["holders"] + [r["id"]])
            room.setdefault("trader", r["id"])
    # a room where traders of two or more households keep their trades is a market hall, open to all as an inn is:
    # no one household's lock list can open it for the rest, so a private hall reads trespass to a buyer
    for space, room in out.items():
        sellers = {persons.get(r["id"], {}).get("household_id") or r["id"] for r in people
                   if (r.get("work") or {}).get("space") == space
                   and (r.get("role") in TRADERS or any(str(sv.get("kind", "")).startswith("trader") for sv in r.get("services") or []))}
        if room.get("kind") == "shop" and len(sellers) >= 2:
            room["kind"] = "public"
            room["market"] = True   # the hall's own faction owns it, every seller in it; each owns their stall's goods
    # a home its own household works in is also a place of work (a counting house with its master upstairs): the hands
    # of other households who work there by day carry its key, as a shop's hands do, so its lock opens for them
    for space, room in out.items():
        if room.get("kind") == "home" and any((r.get("work") or {}).get("space") == space
                                              for r in people if r.get("id") in room["holders"]):
            for r in people:
                if (r.get("work") or {}).get("space") == space and r.get("role") != "guard" \
                        and r["id"] not in room["holders"]:
                    room["holders"] = sorted(room["holders"] + [r["id"]])
    for r in people:   # a shop's key is with every person who works it (Skyrim's), its trader's hands as well as its own
        room = out.get((r.get("work") or {}).get("space") or "")
        if room and room["kind"] == "shop" and r.get("role") != "guard" and r["id"] not in room["holders"]:
            room["holders"] = sorted(room["holders"] + [r["id"]])
    return out


def strangers(people: list[dict], rooms: dict[str, dict]) -> list[tuple[str, str]]:
    """Each person who works in a private room (a home or a shop) whose lock list leaves them out: the room opens only
    for its list, so a player sent to them there is a trespasser. [(person name or id, space)]."""
    out = []
    for r in people:
        space = (r.get("work") or {}).get("space")
        room = rooms.get(space or "")
        if room and room.get("kind") != "public" and r.get("id") not in room.get("holders", []):
            out.append((r.get("name") or r["id"], space))
    return out


def level(room: dict) -> str | None:
    """The lock on a room's way in: none for a public room, Adept for a shop, a home's by its richest member
    (Novice for the poorest, as Alvor's): every lived-in home is locked, its lock list opening it while
    one of its household is home and awake; a home with no lock is trespass to enter at any hour."""
    if room["kind"] == "public":
        return None
    if room["kind"] == "shop":
        return SHOP_LEVEL
    return HOME_LEVEL.get(room.get("wealth") or "W2")


def way_in(refs: list[dict], space: str, parent: str = "exterior") -> list[dict]:
    """The doors of a room that lead out to where it is entered from (the inner side of its way in, where Skyrim keeps
    the lock): the street for a house, the room it opens off for a room entered from inside another (a home below a
    market's hatch)."""
    return [r for r in refs if r.get("space") == space and ((r.get("door") or {}).get("to_space") == parent)]
