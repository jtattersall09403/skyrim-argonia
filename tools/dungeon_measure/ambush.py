"""How creatures are made to burst out: who waits, in what, what wakes them, and how far off the player then is."""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

from tools.dungeon_measure import explore, people, sites
from tools.dungeon_measure.kinds import kind

WHO = [(r"^DraugrMagic|^Draugr", "draugr"), (r"DragonPriest", "dragon priest"), (r"Skeleton", "skeleton"), (r"Falmer", "Falmer"), (r"ChaurusHunter", "chaurus hunter"), (r"Chaurus", "chaurus"),
       (r"Spider.*Dwarven|DwarvenSpider", "Dwemer spider"), (r"DwarvenSphere", "Dwemer sphere"), (r"DwarvenCenturion", "Dwemer centurion"), (r"Ballista", "Dwemer ballista"),
       (r"FrostbiteSpider|ExpSpider", "frostbite or bred spider"), (r"Riekling", "riekling"), (r"BoarRace", "boar"), (r"AshSpawn", "ash spawn"), (r"Gargoyle", "gargoyle"), (r"Lurker", "lurker"),
       (r"IceWraith", "ice wraith"), (r"Spriggan", "spriggan"), (r"Skeever|Wolf|Bear|Troll|Wisp|Horker|Mudcrab|Sabre|DeathHound", "beast"), (r"Hagraven", "hagraven"), (r"Atronach|Dremora", "daedra")]
_W = [(re.compile(a), t) for a, t in WHO]
PEOPLE = [(r"Ghost", "ghost of a person"), (r"Bandit|Blackblood|Sailor|Silverhand", "bandit, smuggler or hunter"), (r"Warlock|Witch|Necro|Vaermina|Cultist|Fellglow", "mage or cultist"), (r"Vampire", "vampire"),
          (r"Penitus|Katariah|Imperial|Thalmor|Guard|Soldier", "soldier or agent"), (r"Brotherhood", "Dark Brotherhood guardian")]


def who(ix: dict, base: int) -> str:
    r = people.race(ix, base)
    for x, t in _W:
        if x.search(r):
            return t
    e = (ix["bases"].get(base) or {}).get("edid") or ""
    if "Vampire" in r:
        return "vampire"
    return next((t for x, t in PEOPLE if re.search(x, e, re.I)), "other person")


def edge(p, r: dict) -> float:
    """Metres from a point to the nearest side of a trigger's volume, turned as it stands; to the middle of a thing with no volume."""
    d = [p[i] - r["pos"][i] for i in range(3)]
    if not r.get("prim"):
        return math.sqrt(sum(x * x for x in d)) / 70
    ext, shape = r["prim"]
    a = r["rot"][2]
    x, y = d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a)
    if shape == 2:                                                  # a ball
        return max(0.0, math.sqrt(sum(v * v for v in d)) - ext[0]) / 70
    return math.sqrt(sum(max(0.0, abs(v) - e) ** 2 for v, e in zip((x, y, d[2]), ext))) / 70


def waker(site, g: int) -> tuple[str, int | None]:
    """What the player does that wakes `g`, and the ref he does it to: the nearest of those that lead to it."""
    got = [a for a in site.openers(g, 30) if site.where[a] == site.where[g] or "door" in site.refs[a]]
    if not got:
        return "nothing linked", None
    got.sort(key=lambda a: edge(site.refs[g]["pos"], site.refs[a]) if site.where[a] == site.where[g] else 1e9)
    a = got[0]
    r, b = site.refs[a], site.B.get(site.refs[a]["base"]) or {}
    if r["sig"] == "ACHR":
        return "another creature waking", a
    if r.get("prim"):
        return "walking into an unseen volume", a
    t = kind(b)[1]
    say = {"tripwire": "a tripwire", "pressure plate": "a pressure plate", "weight pedestal": "lifting the prize from its pedestal", "lever": "a lever", "pull chain": "a pull chain", "bone alarm": "a bone alarm"}
    if t in say:
        return say[t], a
    if b.get("sig") in ("DOOR", "CONT"):
        return "opening a door" if b["sig"] == "DOOR" else "opening a chest or coffin", a
    if b.get("sig") in ("MISC", "BOOK", "WEAP", "ARMO"):
        return "taking a thing", a
    return {"gargoyle statue that wakes": "its own statue, signalled", "riekling barrel": "its barrel, hit or opened"}.get(t, f"a {t or b.get('name') or b.get('edid')}".lower()), a


def gather(ix: dict) -> dict:
    home = {c: n for n, (_, cs) in sites.dungeons(ix).items() for c in cs}
    groups = defaultdict(list)
    for c, rs in ix["refs"].items():
        v = ix["cells"].get(c)
        if v and sites.is_real(v) and any(r["sig"] == "ACHR" for r in rs.values()):
            groups[home.get(c, v["edid"])].append(c)
    out, late, n, foes = [], [], Counter(), 0
    for name, cells in groups.items():
        s = explore.Site(ix, cells)
        for g, r in s.refs.items():
            if r["sig"] != "ACHR" or r.get("dead"):
                continue
            n["living"] += 1
            scr = {**people.scripts(ix, r["base"]), **r.get("vmad", {})}
            mine = sorted(k for k in scr if people.AMBUSH.search(k))
            enemy = bool(mine) or people.hostile(ix, r["base"])
            foes += enemy
            if mine:
                st, where, _ = people.state(ix, s.refs, r)
                if where == "in the ice" and who(ix, r["base"]) == "chaurus hunter":      # it borrows the ice wraith's marker
                    where = "in a cocoon"
                how, a = waker(s, g)
                d = edge(r["pos"], s.refs[a]) if a and s.where[a] == s.where[g] else None
                out.append({"dungeon": name, "cell": ix["cells"][s.where[g]]["edid"], "ref": f"{g & 0xFFFFFF:06X}", "who": who(ix, r["base"]), "waits": where if st == "ambush" else "where it stands", "woken_by": how,
                            "m": round(d, 1) if d is not None else None, "delay_s": max((x for _, x in r.get("act", ())), default=0), "scripts": mine, "by": f"{a & 0xFFFFFF:06X}" if a else None})
            elif enemy:
                par = r.get("enable")
                hid = r.get("off") or par and par[0] in s.refs and bool(s.refs[par[0]].get("off")) != bool(par[1] & 1)
                if hid:
                    src = [a for x in {g, par[0] if par else g} if x in s.refs for a in s.openers(x, 30)]
                    a = min(src, key=lambda a: edge(r["pos"], s.refs[a]) if s.where[a] == s.where[g] else 1e9, default=None)
                    late.append({"dungeon": name, "cell": ix["cells"][s.where[g]]["edid"], "who": who(ix, r["base"]), "by": "a linked trigger" if a else "a quest, a script or nothing linked",
                                 "m": round(edge(r["pos"], s.refs[a]), 1) if a and s.where[a] == s.where[g] else None})
    return {"rows": out, "late": late, "living": n["living"], "foes": foes, "outdoors": Counter(who(ix, r["base"]) for r in ix["outdoors"].values()
            if r["sig"] == "ACHR" and not r.get("dead") and any(people.AMBUSH.search(k) for k in {**people.scripts(ix, r["base"]), **r.get("vmad", {})}))}
