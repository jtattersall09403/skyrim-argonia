"""Each walk's rooms in order with what is in them, as rows, and as the page's text.

    python -m tools.dungeon_measure.describe out.jsonl walks.md [name ...]"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter, defaultdict

import numpy as np

from tools.dungeon_measure import explore, index, people, rooms, sites
from tools.dungeon_measure.kinds import kind

HARM = ("trap", "alarm")
WORKS = [(r"Forge", "a forge"), (r"Alchemy", "an alchemy table"), (r"Enchanting", "an enchanting table"), (r"CookingPot|CookSpit", "a cooking pot"), (r"Throne", "a throne"),
         (r"SharpeningWheel", "a grindstone"), (r"Smelter", "a smelter"), (r"Tanning", "a tanning rack")]
ORE = re.compile(r"^(DLC\d)?Mine(Ore|Gem)", re.I)


def count(names: list[str]) -> str:
    c = Counter(names)
    return ", ".join(f"{n} {plural(k) if n > 1 else k}" if n > 1 else k for k, n in c.items())


def plural(w: str) -> str:
    head, sep, tail = w.partition(" ") if w.split(" ")[-1] in ("chain", "lid", "volume", "rail", "gem", "spikes", "trap") and " " in w and w.startswith(("mace", "spinning", "spell", "tension")) else (w, "", "")
    if head.endswith("s") or re.search(r"(Falmer|Draugr|Chaurus|Horker)$", head):
        return w
    if head.endswith("man"):
        return head[:-3] + "men" + sep + tail
    if head.endswith("f") and head != "Chief":
        return head[:-1] + "ves" + sep + tail
    return head + ("es" if head.endswith(("ch", "x", "sh")) else "s") + sep + tail


def label(ix: dict, site, g: int) -> str:
    b = site.B.get(site.refs[g]["base"]) or {}
    return kind(b)[1] or b.get("name") or b.get("edid") or "?"


def reached_by(site, g: int, depth: int = 5) -> list[int]:
    """What activating `g` ends by activating: forward along activate parents and links."""
    if not hasattr(site, "outof"):
        site.outof = defaultdict(set)
        for t, srcs in site.into.items():
            for a in srcs:
                site.outof[a].add(t)
    seen, todo, out = {g}, [(g, 0)], []
    while todo:
        x, d = todo.pop()
        for t in site.outof.get(x, ()):
            if t in seen or t not in site.refs:
                continue
            seen.add(t)
            grp = kind(site.B.get(site.refs[t]["base"]))[0]
            if (grp in ("relay", "effect", "control", "trigger") or grp == "trap") and d < depth:
                todo.append((t, d + 1))
            if grp in ("trap", "barrier", "alarm", "coffin") or site.refs[t]["sig"] == "ACHR":
                out.append(t)
    return out


def rows(ix: dict, name: str, what: str, cells: list[int], start_edge: int | None = None) -> dict:
    s = explore.Site(ix, cells)
    B, refs = s.B, s.refs
    boss = [g for g, r in refs.items() if r["sig"] == "ACHR" and any("boss" == (B.get(x) or {}).get("edid", "").lower() for x in r.get("lrt", ()))]
    ways = s.ways_in()
    # the way in: named by hand where given, else the outside door that is furthest on foot from the boss (or from all else)
    best = None
    for k, (g, _) in enumerate(ways):
        if start_edge is not None and k != start_edge:
            continue
        w = s.walk(g)
        far = max([float(w["T"][s.tri(refs[b]["pos"], s.where[b])]) for b in boss if s.where[b] in s.mesh] or [float(np.max(w["T"][np.isfinite(w["T"])]))])
        far -= 1e5 * (B[refs[g]["base"]]["edid"] or "").endswith("MinUse01")        # a door the game marks as little used is the back way
        if best is None or far > best[0]:
            best = (far, w)
    if not best:
        return {}
    w = best[1]
    T = w["T"]
    part_t: dict = {}
    for t in np.where(np.isfinite(T))[0]:
        p = s.part(int(t))
        part_t[p] = min(part_t.get(p, 1e18), float(T[t]))
    first: dict = {}
    for p, t in part_t.items():
        first[p[0]] = min(first.get(p[0], (1e18, None)), (t, p))
    order = sorted(part_t, key=lambda p: (first[p[0]][0], part_t[p]))     # a cell is finished before the next, as it is told
    at = {p: i for i, p in enumerate(order)}
    z0 = {c: float(s.C[int(np.argmin(np.where(s.cell_of == s.order_cells.index(c), T, np.inf)))][2]) for c in first}
    R = [{"n": i + 1, "cell": ix["cells"][p[0]]["edid"], "m": round(part_t[p] / 70), "room": s.cut[p[0]]["parts"][p[1]]["room"], "m2": round(s.cut[p[0]]["parts"][p[1]]["m2"]),
          "wide_m": round(s.cut[p[0]]["parts"][p[1]]["half"] * 2 / 70, 1), "level_m": round(float(s.cut[p[0]]["parts"][p[1]]["at"][2] - z0[p[0]]) / 70), "foes": [], "others": [],
          "triggers": [], "traps": [], "controls": [], "ways": [], "chests": [], "prizes": [], "works": [], "ore": 0, "coffins": 0} for i, p in enumerate(order)]

    def room(g: int) -> dict | None:
        t = s.tri(refs[g]["pos"], s.where[g])
        return R[at[s.part(t)]] if t is not None and s.part(t) in at else None
    fired = {}
    for g in refs:
        if kind(B.get(refs[g]["base"]))[0] in ("trigger", "control"):
            fired[g] = reached_by(s, g)
    set_off = {t for g, ts in fired.items() for t in ts if kind(B.get(refs[g]["base"]))[0] == "trigger" or kind(B.get(refs[t]["base"]))[0] in HARM}
    for g, r in refs.items():
        q = room(g)
        b = B.get(r["base"]) or {}
        if not q:
            continue
        e = b.get("edid") or ""
        grp, nm = kind(b)
        if r["sig"] == "ACHR":
            st, where, _ = people.state(ix, refs, r)
            src = r.get("act", ())
            far = None
            for a, _ in src:
                if a in refs and s.where[a] == s.where[g]:
                    ext = max((refs[a].get("prim") or ((0, 0, 0), 0))[0][:2])
                    far = round(max(0.0, math.dist(r["pos"], refs[a]["pos"]) - ext) / 70, 1)
            row = {"who": people.name(ix, r["base"]), "race": people.race(ix, r["base"]), "state": st, "where": where, "boss": g in boss, "off": bool(r.get("off"))}
            if st == "ambush" and src:
                row["wakes_m"] = far
                row["woken_by"] = sorted({label(ix, s, a) for a, _ in src if a in refs})
            keys = [B[k]["name"] or B[k]["edid"] for k in s.carries(r["base"]) if (B.get(k) or {}).get("sig") == "KEYM"]
            if keys:
                row["keys"] = keys
            (q["foes"] if people.hostile(ix, r["base"]) or st == "ambush" or g in boss else q["others"]).append(row)
        elif grp == "trigger":
            ts = fired[g]
            q["triggers"].append({"what": nm, "sets_off": dict(Counter(label(ix, s, t) for t in ts)),
                                  "m": round(min([math.dist(r["pos"], refs[t]["pos"]) for t in ts if s.where[t] == s.where[g]] or [0]) / 70, 1)})
        elif grp in HARM and g not in set_off:
            q["traps"].append(nm)
        elif grp == "control":
            q["controls"].append({"what": nm, "works": dict(Counter(label(ix, s, t) for t in fired[g]))})
        elif grp == "coffin":
            q["coffins"] += 1
        elif grp == "puzzle":
            q["ways"].append({"what": nm, "puzzle": True})
        elif b.get("sig") == "CONT":
            boss_chest = any("boss" in ((B.get(x) or {}).get("edid") or "").lower() for x in r.get("lrt", ())) or "boss" in e.lower()
            if boss_chest or r.get("lock"):
                q["chests"].append({"boss": boss_chest, "name": b.get("name") or e, "lock": r.get("lock", (0, 0))[0]})
        elif b.get("sig") == "KEYM":
            q["prizes"].append("key: " + (b["name"] or e))
        elif b.get("sig") in ("WEAP", "ARMO") and sites.field(b, "EITM") and b.get("name"):
            q["prizes"].append(b["name"])
        elif b.get("sig") == "BOOK" and (sites.field(b, "DATA") or b"\0")[0] & 1:
            q["prizes"].append("skill book")
        elif b.get("sig") == "MISC" and re.search(r"Claw|StoneOfBarenziah|TGCrown|Unusual", e):
            q["prizes"].append(b["name"] or e)
        elif e.startswith(("WordWallTrigger", "DLC2WordWallTrigger", "DLC1WordWallTrigger")):
            q["prizes"].append("word wall")
        elif b.get("sig") == "FURN" or "Smelter" in e:
            q["works"] += [t for p, t in WORKS if re.search(p, e) and t not in q["works"]]
        if ORE.match(e):
            q["ore"] += 1
    # doors, gates and the way each opened; the short cuts among them
    cuts = []
    for g, bar in w["bars"].items():
        r = refs[g]
        lines = [k for k, v in w["cross"].items() if g in v]
        q = room(g)
        near, off = None, None
        if lines:
            a, b2 = min(lines, key=lambda k: min(T[k[0]], T[k[1]]))
            near, off = sorted((float(T[a]), float(T[b2])))
        elif "door" not in r:
            continue
        opened = w["opened"].get(g)
        row = {"what": bar["name"], "shut": bar["shut"], "opened_by": w["how"].get(g, "never opened"), "lock": bar.get("level", 0), "key": (B.get(bar["key"]) or {}).get("name") if bar["key"] else None}
        if bar["shut"] and near is not None and off - near > 70 * 40 and opened is not None and opened >= off - 1 and not any(g == f for f in w["forced"]):
            row["short_cut_m"] = round((off - near) / 70)
            cuts.append(row)
        if q and (bar["shut"] or bar.get("level")):
            q["ways"].append(row)
    for g, t in w["ways"]:
        p = s.part(t)
        if p in at:
            r = refs[g]
            R[at[p]]["ways"].append({"what": "way in" if g == w["start"] else "outside door", "lock": r.get("lock", (0, 0))[0]})
    for g, r in refs.items():
        if "door" in r and r["door"][0] in refs and g < r["door"][0]:
            a, b2 = s.door_tri(g), s.door_tri(r["door"][0])
            if a is None or b2 is None or not (np.isfinite(T[a]) and np.isfinite(T[b2])):
                continue
            if T[a] > T[b2]:
                a, b2 = b2, a
            pa = R[at[s.part(a)]]
            back = T[b2] - T[a] > 70 * 40
            pa["ways"].append({"what": "door to " + ix["cells"][s.part(b2)[0]]["edid"], **({"short_cut_m": round((T[b2] - T[a]) / 70)} if back else {})})
            if back:
                cuts.append({"what": "door", "short_cut_m": round((T[b2] - T[a]) / 70)})
    for a, b2, t in w["drops"]:
        fall = (s.C[a][2] - s.C[b2][2]) / 70
        if fall > 2 and s.part(a) in at:
            R[at[s.part(a)]]["ways"].append({"what": f"drop of {fall:.0f} m"})
    for a, b2, t in w["gaps"]:
        dz = (s.C[b2][2] - s.C[a][2]) / 70
        if dz < -2 and s.part(a) in at:
            R[at[s.part(a)]]["ways"].append({"what": f"drop of {-dz:.0f} m where the mesh breaks"})
    # the prize that ends it: the boss's chest or, where none is marked, the boss; how far in it is, and how far out from it
    ends = [g for g, r in refs.items() if any("boss" in ((B.get(x) or {}).get("edid") or "").lower() for x in r.get("lrt", ()))
            or (B.get(r["base"]) or {}).get("sig") == "CONT" and "boss" in (B[r["base"]]["edid"] or "").lower()] or boss
    ts = [t for t in (s.tri(refs[g]["pos"], s.where[g], 400.0) for g in ends) if t is not None and np.isfinite(T[t])]
    end = None
    if ts:
        t = max(ts, key=lambda x: T[x])
        o = s.way_out(w, t)
        end = {"in_m": round(float(T[t]) / 70), "out_m": round(o[0] / 70) if o else None, "out_by_the_way_in": bool(o and o[1] == w["start"])}
    big = sum(1 for p in order if s.cut[p[0]]["parts"][p[1]]["room"] and s.cut[p[0]]["parts"][p[1]]["half"] >= 175 and s.cut[p[0]]["parts"][p[1]]["m2"] >= 40)
    return {"name": name, "kind": what, "cells": [ix["cells"][c]["edid"] for c in cells], "rooms": sum(x["room"] for x in R), "big_rooms": big, "passages": sum(not x["room"] for x in R),
            "markers": sum(1 for r in refs.values() if r["base"] == 0x1F), "unreached_m2": round(float(sum(rooms.area(s.mesh[c])[~np.isfinite(T[s.base[c]:s.base[c] + len(s.mesh[c]["T"])])].sum() for c in s.mesh))), "m2": sum(x["m2"] for x in R), "last_m": round(float(np.max(T[np.isfinite(T)])) / 70),
            "low_m": min(x["level_m"] for x in R), "high_m": max(x["level_m"] for x in R), "short_cuts": cuts, "end": end,
            "outside_doors": [round(float(T[t]) / 70) for g, t in w["ways"] if np.isfinite(T[t])], "walk": R}


# ---- the page's text
def foes(fs: list[dict]) -> str:
    g: dict = {}
    for f in fs:
        if f["state"] == "dead":
            continue
        n = f["who"] if not f["who"].endswith("Race") else f["race"][:-4]
        wake = ""
        if f["state"] == "ambush":
            wake = f"ambush, {f['where']}"
        elif f["state"] == "asleep":
            wake = "asleep"
        elif f["state"] == "patrol":
            wake = "on patrol"
        elif f["state"] == "seated":
            wake = "seated or at work"
        g.setdefault((n, f["boss"], wake, f["off"]), []).append(f)
    out = []
    for (n, boss, wake, off), v in g.items():
        t = (f"{len(v)} {plural(n)}" if len(v) > 1 else n) + (" (boss)" if boss else "")
        d = sorted(f["wakes_m"] for f in v if f.get("wakes_m") is not None)
        if d:
            wake += f", woken {d[0]:.0f} m off" if round(d[0]) == round(d[-1]) else f", woken {d[0]:.0f} to {d[-1]:.0f} m off"
        ex = [x for x in (wake, "absent until a quest or script calls them" if off else "") if x]
        k = sorted({k for f in v for k in f.get("keys", ())})
        if k:
            ex.append("carries " + ", ".join(k))
        out.append(t + (f" [{'; '.join(ex)}]" if ex else ""))
    return ", ".join(out)


def works(d: dict) -> str:
    return ", ".join(f"{n} {plural(k)}" if n > 1 else k for k, n in d.items()) or ""


def line(x: dict) -> str:
    bits = []
    if x["foes"]:
        bits.append("Foes: " + foes(x["foes"]))
        if bits[-1] == "Foes: ":
            bits.pop()
    if x["others"] and foes(x["others"]):
        bits.append("Others: " + foes(x["others"]))
    tr = Counter((t["what"], works(t["sets_off"])) for t in x["triggers"])
    for (a, b), n in tr.items():
        a = f"{n} {plural(a)}" if n > 1 else a[0].upper() + a[1:]
        bits.append(f"{a}{', each' if n > 1 else ''} setting off {b}" if b else f"{a} with nothing linked")
    if x["traps"]:
        bits.append("Also: " + count(x["traps"]))
    for (a, b), n in Counter((t["what"], works(t["works"])) for t in x["controls"]).items():
        a = f"{n} {plural(a)}" if n > 1 else a[0].upper() + a[1:]
        bits.append(f"{a} working {b}" if b else f"{a} with nothing linked")
    ways = []
    for v in x["ways"]:
        if v.get("puzzle"):
            continue
        t = v["what"]
        if v.get("key") or v.get("lock"):
            t += f" (lock {v['lock']}" + (f", {v['key']}" if v.get("key") else "") + ")"
        if v.get("shut"):
            t += f" shut, opened by: {v['opened_by']}"
        if v.get("short_cut_m"):
            t += f", **a short cut that saves {v['short_cut_m']} m**"
        ways.append(t)
    pz = Counter(v["what"] for v in x["ways"] if v.get("puzzle"))
    if pz:
        bits.append("Puzzle: " + works(dict(pz)))
    if ways:
        bits.append("Ways: " + "; ".join(f"{t} (x{n})" if n > 1 else t for t, n in Counter(ways).items()))
    loot = [("boss chest" if c["boss"] else c["name"].lower()) + (f" (lock {c['lock']})" if c["lock"] else "") for c in x["chests"]] + x["prizes"]
    if loot:
        bits.append("Prize: " + count(loot))
    ex = x["works"] + ([f"{x['ore']} ore veins" if x["ore"] > 1 else "an ore vein"] if x["ore"] else []) + ([f"{x['coffins']} coffins that can open" if x["coffins"] > 1 else "a coffin that can open"] if x["coffins"] else [])
    if ex and (bits or x["works"]):
        bits.append("Holds " + ", ".join(ex))
    return ". ".join(bits)


def text(d: dict, note: str = "") -> str:
    head = f"### {d['name']} ({d['kind']})\n\n"
    cells = f"{len(d['cells'])} cell{'s' if len(d['cells']) > 1 else ''}"
    head += (f"{cells}, {d['rooms']} rooms ({d['big_rooms']} of them big) and {d['passages']} passages, {d['m2']:,} m2 of floor{f" ({d['unreached_m2']:,} m2 more was not reached)" if d['unreached_m2'] > 20 else ""}, {d['last_m']} m walked to the last of the floor, "
             f"floors from {d['low_m']:+d} to {d['high_m']:+d} m of where each cell is entered. Outside doors at " + ", ".join(f"{m} m" for m in sorted(d["outside_doors"])) + ".\n")
    e = d.get("end")
    if e:
        head += f"\nThe last boss or boss chest stands {e['in_m']} m in. " + ("The records show no way out on foot from it." if e["out_m"] is None else
                f"With everything opened the shortest way out from it is {e['out_m']} m, by {'the way in' if e['out_by_the_way_in'] else 'another door'}.") + "\n"
    if note:
        head += "\n" + note.strip() + "\n"
    out, quiet, cell = [], [], None
    k = 0
    for x in d["walk"]:
        t = line(x)
        if x["cell"] != cell and len(d["cells"]) > 1:
            out.append(f"\n*{x['cell']}*\n")
        cell = x["cell"]
        if not t:
            quiet.append(x)
            continue
        k += 1
        pre = f"(past {len(quiet)} with nothing recorded) " if quiet else ""
        quiet = []
        out.append(f"{k}. {x['m']} m. {pre}{'Room' if x['room'] else 'Passage'}, {x['wide_m']:.0f} m wide, {x['m2']} m2, level {x['level_m']:+d} m. {t}.")
    if quiet:
        out.append(f"\nThen {len(quiet)} more with nothing recorded.")
    return head + "\n" + "\n".join(out) + "\n"


def main(jsonl: str, md: str, *want: str) -> None:
    ix = index.load()
    by = {v["edid"]: c for c, v in ix["cells"].items()}
    notes = json.loads((index.Path(__file__).with_name("notes.json")).read_text()) if index.Path(__file__).with_name("notes.json").exists() else {}
    with open(jsonl, "w") as j, open(md, "w") as m:
        for name, what, cells in sites.WALKS:
            if want and name not in want:
                continue
            d = rows(ix, name, what, [by[c] for c in cells], (notes.get(name) or {}).get("start"))
            j.write(json.dumps(d) + "\n")
            m.write(text(d, (notes.get(name) or {}).get("note", "")) + "\n")
            print(name, d["rooms"], d["big_rooms"], d["passages"], d["markers"], flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
