"""The measured page's tables, written into it from the index, so that its numbers can be made again.

    python -m tools.dungeon_measure.page 4        fills every table of section 4 and writes its data files
The page's words are by hand; only what stands between <!-- table:NAME --> and <!-- /table --> is replaced."""
from __future__ import annotations

import json
import re
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

from tools.dungeon_measure import count, describe, index, sites

OUT = Path(__file__).resolve().parents[2] / "docs" / "research" / "dungeon-design" / "v2"
PAGE = OUT / "skyrim-measured.md"


def table(head: list[str], rows: list[list]) -> str:
    esc = [[str(c).replace("|", "/") for c in r] for r in rows]
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in esc])


def put(name: str, text: str) -> None:
    s = PAGE.read_text()
    new, n = re.subn(rf"(<!-- table:{re.escape(name)} -->\n).*?(\n?<!-- /table -->)", lambda m: m.group(1) + text + "\n<!-- /table -->", s, flags=re.S)
    if n != 1:
        raise SystemExit(f"the page has {n} places for table {name}")
    PAGE.write_text(new)


def jsonl(name: str, rows: list[dict]) -> None:
    (OUT / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def walks() -> list[dict]:
    ix = index.load()
    by = {v["edid"]: c for c, v in ix["cells"].items()}
    notes = json.loads(Path(__file__).with_name("notes.json").read_text())
    got, words = [], []
    for name, what, cells in sites.WALKS:
        n = notes.get(name) or {}
        d = describe.rows(ix, name, what, [by[c] for c in cells], n.get("start"))
        got.append(d)
        words.append(describe.text(d, n.get("note", "")))
    head = ("# Twenty-seven vanilla dungeons, each walked from its door\n\nWritten by `python -m tools.dungeon_measure.page 4`; how to read it, "
            "and what the simulation cannot see, is in [the measured page](skyrim-measured.md), section 4.\n\n")
    (OUT / "skyrim-measured-walks.md").write_text(head + "\n".join(words))
    return got


def section4() -> None:
    ws = walks()
    rows = []
    for d in ws:
        F = [f for x in d["walk"] for f in x["foes"] if f["state"] != "dead"]
        c = Counter(f["state"] for f in F)
        e = d["end"]

        def q(a, d=d):
            return sum(len(x[a]) for x in d["walk"])
        locks = sum(1 for x in d["walk"] for v in x["ways"] if v.get("lock"))
        rows.append([d["name"], d["kind"], len(d["cells"]), f"{d['rooms']} ({d['big_rooms']})", d["passages"], len(F), f"{c['ambush']} / {c['asleep']} / {c['patrol']}",
                     f"{q('triggers')} / {q('traps')}", q("controls"), locks, e["in_m"] if e else "none marked",
                     "none marked" if not e else "no way found" if e["out_m"] is None else f"{e['out_m']}{'' if e['out_by_the_way_in'] else ', another door'}"])
    put("walks", table(["Dungeon", "Kind", "Cells", "Rooms (big)", "Passages", "Living foes", "In ambush / asleep / on patrol", "Triggers / traps with none", "Levers, chains, buttons", "Locks", "Last boss or boss chest, m in", "Shortest way out from it, m"], rows))
    ends = [d["end"] for d in ws if d["end"] and d["end"]["out_m"] is not None]
    half = sum(1 for e in ends if e["out_m"] < e["in_m"] / 2)
    other = sum(1 for e in ends if not e["out_by_the_way_in"])
    put("back", f"Of the {len(ends)} walks that end at a marked boss or boss chest, {half} have a way out less than half as long as the way in, and in {other} the shortest way out is by another door than the one the player came in by.")

    ix = index.load()
    all_ = [count.dungeon(ix, n, k, c) for n, (k, c) in sorted(sites.dungeons(ix).items())]
    jsonl("skyrim-measured-rooms.jsonl", all_)
    K = defaultdict(list)
    for r in all_:
        K[r["kind"]].append(r)
    order = ["wreck or ship", "mine", "cave", "Falmer hive", "vampire lair", "fort", "Nordic ruin", "Dwemer ruin", "other"]
    put("kinds", table(["Kind", "Counted", "Middle count of rooms", "Middle count of big rooms", "Middle count of passages", "One or two rooms", "One or two spaces in all, passages too", "One cell only"],
                       [[k, len(K[k]), *(f"{st.median(r[a] for r in K[k]):g}" for a in ("rooms", "big", "passages")), sum(r["rooms"] <= 2 for r in K[k]),
                         sum(r["rooms"] + r["passages"] <= 2 for r in K[k]), sum(len(r["cells"]) == 1 for r in K[k])] for k in order]))
    for tag, k in (("wrecks", "wreck or ship"), ("mines", "mine"), ("caves", "cave")):
        put(tag, table(["Place", "Cells", "Rooms", "of them big", "Passages", "Floor, m2", "Room markers", "Foes", "Triggers and traps", "Ore veins"],
                       [[r["name"], len(r["cells"]), r["rooms"], r["big"], r["passages"], r["m2"], r["markers"], r["foes"], r["traps"] + r["triggers"], r["ore"]]
                        for r in sorted(K[k], key=lambda r: (r["rooms"], r["passages"]))]))
    W = count.wrecks(ix)
    put("outdoor wrecks", table(["Wreck", "Hull pieces", "Loose boards", "Living people or creatures", "Chests", "Doors to an inside"],
                                [[w["location"], sum(n for h, n in w["hull"].items() if "Boards" not in h),
                                  sum(n for h, n in w["hull"].items() if "Boards" in h), w["living"], w["chests"], w["inside_doors"]] for w in W]))


def steps(r: dict) -> str:
    """A base's damage in words: six steps, or one figure."""
    from tools.dungeon_measure.traps import SAID
    if r.get("edid") in SAID:
        return SAID[r["edid"]]
    if (r.get("edid") or "").endswith("Child"):
        return "its parent port's dart"
    if "ExpSpider" in (r.get("edid") or ""):
        return "none of its own: one spider comes out"
    out = []
    for d in r["damage"]:
        v = [str(x) for x in d["steps"] if x not in (None, "")]
        if not v:
            continue
        tail = re.sub(r"^[\d.]+", "", v[0])
        if len(v) > 1 and all(re.sub(r"^[\d.]+", "", x) == tail for x in v):
            v = [re.match(r"[\d.]+", x)[0] for x in v[:-1]] + [v[-1]]
        v = [x.replace(" + leaves fire: ", ", then the fire it leaves: ") for x in v]
        out.append((f"{d['what'] if d['what'] == 'as it breaks' else 'then'}: " if len(r["damage"]) > 1 else "") + ", ".join(v) + (f" (above level {', '.join(map(str, d['above']))})" if d["above"] and len(v) > 1 else "" if "own level" in v[0] else ", the same at every level"))
    return "; ".join(out) or "none in its records or script"


def section1() -> None:
    from tools.dungeon_measure import traps
    ix = index.load()
    R = traps.rows(ix)
    jsonl("skyrim-measured-traps.jsonl", R)
    put("trap sum", ", ".join(f"{sum(1 for r in R if r['group'] == g)} {w}" for g, w in (("trigger", "trigger bases"), ("trap", "trap bases"), ("alarm", "noise trap bases")))
        + f"; {sum(1 for r in R if not r['placed_indoors'] + r['placed_outdoors'])} of them are placed nowhere.")
    live = [r for r in R if r["placed_indoors"] + r["placed_outdoors"]]

    def cols(r):
        return [r["edid"], f"{r['id']} {r['plugin'].split('.')[0]}", r["model"].split("\\")[-1] or "no mesh", ", ".join(r["scripts"]) or "none"]

    def placed(r):
        return f"{r['placed_indoors']} in {r['dungeons']}; {r['placed_outdoors']}"
    out = []
    for r in live:
        if r["group"] == "trigger":
            odd = next((traps.APART[s] for s in r["scripts"] if s in traps.APART), None)
            out.append(cols(r) + (list(traps.TRIGGERS[r["kind"]]) if not odd else [odd, "", "", ""]) + [placed(r)])
    put("triggers", table(["Base", "Id", "Mesh", "Script", "Set off by", "Who sets it off", "How it is avoided or disarmed", "Ready again", "Indoors in dungeons; outdoors"], out))
    out = []
    for r in live:
        if r["group"] == "trap":
            by = [f"{k} {n}" for k, n in r["fired_by"].items() if k != "nothing linked"]
            lone = r["fired_by"].get("nothing linked", 0)
            how = traps.HOW.get(r["kind"], "")
            how = "; ".join(x for x in [how, ", ".join(by[:5]), f"nothing linked {lone}" if lone and not how else ""] if x)
            magic = r["kind"].startswith("spell")
            out.append([r["kind"]] + cols(r) + [how or "not placed indoors", "by the spell, next table" if magic else steps(r), placed(r)])
    put("traps", table(["Kind", "Base", "Id", "Mesh", "Script", "What fires it, and how many of the placed ones", "Damage, easiest to hardest", "Indoors in dungeons; outdoors"], out))
    m = [r for r in R if r["kind"].startswith("spell")]
    n = Counter()
    for r in m:
        n.update({k: v for k, v in r["options"].items() if k in traps.CASTS})
    fam = {d["what"]: d for d in m[0]["damage"]}
    put("spells", table(["Spell", "Damage, easiest to hardest", "Placed indoors"], [[c, steps({"damage": [fam[c.replace(" ", "")]]}), n[c]] for c in traps.CASTS]))
    kinds = sorted({r["kind"] for r in live if r["group"] == "trap"})
    out = []
    for k in kinds:
        q = [r for r in live if r["kind"] == k]
        said = {"yes, the level of the place" for r in q for x in r["damage"] if x["above"]} | {"yes, the player's own level" for r in q for x in r["damage"] if "own level" in str(x["steps"][0])}
        out.append([k, *traps.TRAPS[k], " and ".join(sorted(said)) or "no", sum(r["placed_indoors"] for r in q), len(set().union(*(r["in"] for r in q)))])
    put("behaviour", table(["Kind", "Who is hurt", "How it is avoided or disarmed", "Ready again", "Damage follows the level", "Placed indoors", "Dungeons"], out))
    by = Counter()
    for r in live:
        if r["group"] == "trap" and r["kind"] not in traps.HOW:
            by.update(r["fired_by"])
    put("fired by", table(["What fires it", "Placed traps"], [[k, v] for k, v in by.most_common()]))
    lv = Counter()
    for r in live:
        for k, v in r["level"].items():
            lv[k] += v
    put("trap level", f"Of the placed traps, {sum(lv.values())} have a TrapLevel of their own (" + ", ".join(f"{n} at {k}" for k, n in sorted(lv.items())) + "); every other one uses its script's.")


def section2() -> None:
    from tools.dungeon_measure import pieces
    ix = index.load()
    R, by, far = pieces.gather(ix)
    G = pieces.gates(ix)
    poles = [v for k, v in G.items() if "GatePole" in k]
    put("gates", f"A portcullis of the PortGatePole family is built from single poles, so its {sum(p for p, _ in poles)} indoor pieces are {sum(g for _, g in poles)} gates (poles within 2.6 m of each other counted as one gate). The other {sum(p for k, (p, _) in G.items() if 'GatePole' not in k)} pieces are {sum(g for k, (_, g) in G.items() if 'GatePole' not in k)} gates.")
    jsonl("skyrim-measured-pieces.jsonl", R)
    live = [r for r in R if r["placed_indoors"] + r["placed_outdoors"]]
    out = []
    for p, k in pieces.KNOWN.items():
        q = [r for r in live if r["piece"] == p]
        if q:
            out.append([p, *k, sum(r["placed_indoors"] for r in q), len(set().union(*(r["in"] for r in q))), sum(r["placed_outdoors"] for r in q)])
    put("pieces", table(["Piece", "How it is worked", "Who else can work it", "Can it be undone", "Placed indoors", "Dungeons", "Outdoors"], out))
    put("piece bases", table(["Piece", "Base", "Id", "Record", "Mesh", "Script", "Health", "Indoors in dungeons; outdoors"],
                             [[r["piece"], r["edid"], f"{r['id']} {r['plugin'].split('.')[0]}", r["record"], r["model"].split("\\")[-1] or "no mesh", ", ".join(r["scripts"]) or "none", r["health"] if r["health"] is not None else "",
                               f"{r['placed_indoors']} in {r['dungeons']}; {r['placed_outdoors']}"] for r in live]))
    put("opened by", table(["Piece", "What sends the signal, and to how many of them", "Metres to the nearest lever, chain, button, plate or wire that works it: middle (half lie between)"],
                           [[p, ", ".join(f"{k} {n}" for k, n in by[p].most_common(7)), f"{pieces.spread(far[p])}, {len(far[p])} measured" if far[p] else "none linked"] for p in pieces.KNOWN if p in by and p in
                            ("portcullis", "secret wall", "retractable bridge", "cage door of a bridge", "folding stairs", "trap door", "rotating wall", "moving water", "Dwemer wall that rises", "bridge, stair or hall that unfolds", "platform that slides or turns", "piece that breaks and falls")]))


def section3() -> None:
    from tools.dungeon_measure import visible
    from tools.dungeon_measure.kinds import kind
    ix = index.load()
    T = visible.most_used(ix)
    R = visible.measure(ix, [b for b, _, _ in T])
    rows = []

    def mid(q, k, form="{:.1f}", spread=True):
        v = sorted(x[k] for x in q if x.get(k) is not None)
        if not v:
            return "none measured"
        lo, m, hi = v[len(v) // 4], st.median(v), v[3 * len(v) // 4]
        return form.format(m) + (f" ({form.format(lo)} to {form.format(hi)})" if spread and len(v) > 3 else "")
    data, seen = [], []
    for b, i, o in T:
        q, e = R[b], ix["bases"][b]["edid"]
        z = R["size"][b]
        rows.append([e, kind(ix["bases"][b])[1], f"{i}; {o}", " x ".join(map(str, z)) if z else "not readable", f"{mid(q, 'own_l', '{:.0f}', False)} on {mid(q, 'round_l', '{:.0f}', False)}" if any("apart" in x for x in q) else "outdoors only", mid(q, "apart")])
        if q:
            seen.append([e, mid(q, "light", "{:.2f}"), mid(q, "ambient", "{:.2f}", False), mid(q, "floor_light", "{:.2f}", False), f"{100 * st.mean(x['darker'] for x in q if 'darker' in x):.0f}%" if any("darker" in x for x in q) else "none measured",
                         mid(q, "lamp_m"), mid(q, "way_m") if kind(ix["bases"][b])[1] in visible.FLOOR else "", mid(q, "danger_m"), sum(1 for x in q if "danger_m" in x)])
        data += [{"base": e, **{k: round(v, 3) if isinstance(v, float) else v for k, v in x.items() if k != "at"}, "ref": f"{x['at'] & 0xFFFFFF:06X}"} for x in q]
    jsonl("skyrim-measured-triggers.jsonl", data)
    put("trigger looks", table(["Trigger", "Kind", "Placed in dungeons; outdoors", "Size, cm (wide x deep x high)", "Lightness, 0 to 100: its own, on its surroundings'", "Difference in colour: middle (half lie between)"], rows))
    put("trigger light", table(["Trigger", "Light where it stands: middle (half lie between)", "Of that, the even light of the cell", "Light on the middle bit of floor in the same cells", "Share of the cell's floor that is darker than its spot", "Metres to the nearest lamp", "Metres the walkable way is wide there", "Metres to the nearest trap it fires", "Of them linked to a trap"], seen))
    wire = [x for b, _, _ in T for x in R[b] if "height_cm" in x]
    put("wire height", f"The wire stands {mid(wire, 'height_cm', '{:.0f}')} cm above the floor under it, over {len(wire)} placed wires.")
    lost = R["lost"]
    put("trigger lost", "Every mesh and texture was read." if not lost else "Meshes and textures that could not be read: " + ", ".join(lost) + ".")


def section5() -> None:
    from tools.dungeon_measure import ambush
    G = ambush.gather(index.load())
    R = G["rows"]
    jsonl("skyrim-measured-ambushes.jsonl", R)

    def far(q):
        v = sorted(r["m"] for r in q if r["m"] is not None and r["woken_by"] == "walking into an unseen volume")
        return f"{st.median(v):.1f} ({v[len(v) // 4]:.1f} to {v[3 * len(v) // 4]:.1f}), {len(v)} measured" if v else "none measured"

    def most(q, k, n=4):
        return ", ".join(f"{a} {b}" for a, b in Counter(r[k] for r in q).most_common(n))
    packs = Counter(Counter((r["dungeon"], r["by"]) for r in R if r["by"]).values())
    many = sum(k * v for k, v in packs.items() if k > 1)
    put("ambush total", f"Of the {G['living']} living creatures placed indoors, {G['foes']} are hostile or wait in ambush, and {len(R)} of those ({100 * len(R) / G['foes']:.0f}%) carry an ambush script, in {len({r['dungeon'] for r in R})} dungeons and other interiors. "
        f"One trigger wakes one creature {packs[1]} times, two {packs[2]} times, three {packs[3]} times and four or more {sum(v for k, v in packs.items() if k > 3)} times, so {many} creatures wake with company. "
        f"{sum(1 for r in R if r['delay_s'])} have a delay between the trigger and the waking, of {st.median([r['delay_s'] for r in R if r['delay_s']]):g} s in the middle. {sum(G['outdoors'].values())} more wait outdoors.")
    put("ambush who", table(["Creature", "Indoors", "Dungeons", "Outdoors", "Where they wait", "What wakes them", "Metres from the edge of the waking volume to the creature: middle (half lie between)"],
                            [[w, len(q), len({r["dungeon"] for r in q}), G["outdoors"][w], most(q, "waits"), most(q, "woken_by"), far(q)]
                             for w, _ in Counter(r["who"] for r in R).most_common() for q in [[r for r in R if r["who"] == w]]]))
    put("ambush where", table(["Where they wait", "Indoors", "Dungeons", "Who", "What wakes them", "Metres from the edge of the waking volume"],
                              [[w, len(q), len({r["dungeon"] for r in q}), most(q, "who"), most(q, "woken_by", 3), far(q)] for w, _ in Counter(r["waits"] for r in R).most_common() for q in [[r for r in R if r["waits"] == w]]]))
    L = G["late"]
    put("ambush late", table(["Creature", "Not there at first", "Brought in by a linked trigger", "By a quest, a script or nothing that is linked"],
                             [[w, k, sum(1 for r in L if r["who"] == w and r["by"] == "a linked trigger"), sum(1 for r in L if r["who"] == w and r["by"] != "a linked trigger")] for w, k in Counter(r["who"] for r in L).most_common()] + [["All", len(L), sum(1 for r in L if r["by"] == "a linked trigger"), sum(1 for r in L if r["by"] != "a linked trigger")]]))


def section6() -> None:
    from tools.dungeon_measure import modded, pieces, traps
    ix = index.load("mods")
    ours = set(modded.SHORT)
    say = modded.SHORT
    U = modded.used(ix)
    put("mods used", table(["Mod", "Interiors of its own", "Pieces of the game placed there, the most used", "Pieces of its own placed there"],
                           [[say[u["plugin"]], u["interiors"], ", ".join(f"{k} {n}" for k, n in u["game"].most_common(6)) or "none", ", ".join(f"{k} {n}" for k, n in u["own"].most_common(8)) or "none"] for u in U]))
    T = [r for r in traps.rows(ix) if r["plugin"] in ours]
    placed = lambda r: f"{r['placed_indoors']} in {r['dungeons']}; {r['placed_outdoors']}"          # noqa: E731
    out = []
    for r in sorted(T, key=lambda r: (r["group"], list(say).index(r["plugin"]), r["kind"], r["edid"])):
        trig = r["group"] == "trigger"
        how = traps.TRIGGERS[r["kind"]] if trig else ("", *traps.TRAPS[r["kind"]]) if r["kind"] in traps.TRAPS else ("", "", "", "")
        by = ", ".join(f"{k} {n}" for k, n in r["fired_by"].items())
        fires = how[0] if trig else "; ".join(x for x in (traps.HOW.get(r["kind"], ""), by) if x) or "not placed indoors"
        odd = next((modded.OTHERWISE[x] for x in r["scripts"] if x in modded.OTHERWISE), None)
        if odd:
            fires, how = odd[0], ("", "the player only", "", odd[1])
        out.append([r["kind"], say[r["plugin"]], r["edid"], r["id"], r["model"].split("\\")[-1] or "no mesh", ", ".join(r["scripts"]) or "none", fires, how[1], how[2], how[3], "none of its own" if trig else steps(r) or "not readable", placed(r)])
    put("mod traps", table(["Kind", "Mod", "Base", "Id", "Mesh", "Script", "What sets it off", "Who sets it off, or who is hurt", "How it is avoided or disarmed", "Ready again", "Damage, easiest to hardest", "Indoors in dungeons; outdoors"], out))
    P = [r for r in pieces.gather(ix)[0] if r["plugin"] in ours]
    put("mod pieces", table(["Piece", "Mod", "Base", "Id", "Record", "Mesh", "Script", "How it is worked", "Can it be undone", "Indoors in dungeons; outdoors"],
                            [[r["piece"], say[r["plugin"]], r["edid"], r["id"], r["record"], r["model"].split("\\")[-1] or "no mesh", ", ".join(r["scripts"]) or "none", *next((modded.OTHERWISE[x] for x in r["scripts"] if x in modded.OTHERWISE), (pieces.KNOWN[r["piece"]][0], pieces.KNOWN[r["piece"]][2])), placed(r)]
                             for r in sorted(P, key=lambda r: (r["piece"], r["plugin"], r["edid"]))]))
    n = modded.scripted(ix)
    put("mod works", table(["Set-up", "Mod", "How it is worked", "Who is hurt", "What undoes it", "Script", "Pieces that carry it"],
                           [[what, say[p], how, hurt, undo, ", ".join(k), sum(n[p][x] for x in k)] for p, what, k, how, hurt, undo in modded.WORKS]))
    jsonl("skyrim-measured-mods.jsonl", T + P)


def section7() -> None:
    from tools.dungeon_measure import beasts
    R, _ = beasts.gather()
    B = sorted((r for r in R if beasts.boss(r)), key=lambda r: (-r["strongest"]["health"], r["race"]))
    metres = lambda r: " x ".join(f"{x:g}" for x in r["mesh_m"]) if r["mesh_m"] else "not readable"          # noqa: E731
    put("beasts", table(["Creature, strongest actor", "Mod", "Race and id", "Size class", "Width x length x height, m", "Level", "Health on the record", "Race's blow", "Race's reach, m", "Moves as the game's", "Attack list the same as"],
                        [[r["strongest"]["name"] or r["name"] or r["strongest"]["edid"], r["mod"], f"{r['race']} {r['id']}", r["size"], metres(r), r["strongest"]["level"], "from its template" if r["strongest"]["borrows"] else r["strongest"]["health"], f"{r['unarmed']:g}", f"{r['reach_m']:g}", r["creature"], r["same_as"] or ("its own" if r["attacks"] else "none")] for r in B]))
    lists = {}
    for r in B:
        lists.setdefault(json.dumps([r["unarmed"], r["attacks"]], sort_keys=True), []).append(r)
    put("beast attacks", table(["Creatures", "Moves as", "Attacks: event, multiplier times the race's blow, what else is on the record"],
                               [[", ".join(dict.fromkeys(r["strongest"]["name"] or r["race"] for r in rs)), rs[0]["creature"], "; ".join(beasts.blow(a, rs[0]["unarmed"]) for a in rs[0]["attacks"]) or "none: it fights by spells alone"] for rs in lists.values()]))
    put("beast spells", table(["Creature", "Spells, shouts and abilities on its race and actors"], [[r["strongest"]["name"] or r["race"], ", ".join(x.strip() for x in r["spells"])] for r in B if r["spells"]]))
    seen = {r["creature"]: r for r in B}
    put("beast moves", table(["Behaviour", "Bosses above that use it", "Attack events in the idle records", "Other events in the idle records"],
                             [[c, sum(r["creature"] == c for r in B), ", ".join(r["idle_attacks"]) or "none", len(r["moves"])] for c, r in sorted(seen.items())]))
    rest = {}
    for r in R:
        if not beasts.boss(r):
            rest.setdefault(r["mod"], []).append(r)
    put("beast rest", table(["Mod", "Races", "Each race, its length in metres and the health on its strongest actor"],
                            [[m, len(rs), "; ".join(f"{r['race']} ({max(r['mesh_m']):g} m, {r['strongest']['health']})" if r["mesh_m"] and r["strongest"] else f"{r['race']} (no actor uses it)" if not r["strongest"] else f"{r['race']} (size not readable, {r['strongest']['health']})" for r in rs)] for m, rs in sorted(rest.items()) if m.lower() not in beasts.SUMMONS]))
    put("beast count", f"{len(R)} races stand in {len({r['plugin'] for r in R})} plugins, {len(B)} of them big or tough enough for a boss by the rule under \"How it was measured\". {sum(bool(r['same_as']) for r in B)} of those {len(B)} have an attack list that is one of the game's own to the last number, {sum(not r['same_as'] and bool(r['attacks']) for r in B)} have a list with numbers of their own, and {sum(not r['attacks'] for r in B)} have none. All {len(R)} are in [skyrim-measured-beasts.jsonl](skyrim-measured-beasts.jsonl).")
    put("hydra", table(["Mesh of the hydra", "Width x length x height, m"], [[w, " x ".join(f"{x:g}" for x in z)] for w, z in beasts.hydra()]))
    idle = {r["creature"]: {"behaviour": r["creature"], "attack_events": r["idle_attacks"], "other_events": r["moves"]} for r in R}
    jsonl("skyrim-measured-beasts.jsonl", [{k: v for k, v in r.items() if k not in ("idle_attacks", "moves")} for r in R] + [idle[c] for c in sorted(idle)])


def section8() -> None:
    from tools.dungeon_measure import stealth
    ix = index.load()
    r = stealth.records()
    S = r["settings"]
    put("settings", table(["Setting", "Value", "Plugin that wins"], [[e, v[-1][1], v[-1][0]] for e, v in sorted(S.items()) if not e.startswith("fMove")]))
    lost = stealth.exe_only(set(S))
    put("exe settings", f"{len(lost)} settings on detection, stealth and searching stand by their names in SkyrimSE.exe and in no record. Their values are not readable from the files: " + ", ".join(f"`{x}`" for x in lost) + ".")
    say = {"NPC_Default_MT": "Weapon away", "NPC_1HM_MT": "One-handed weapon drawn", "NPC_Bow_MT": "Bow in hand", "NPC_BowDrawn_MT": "Bow drawn back", "NPC_Sneaking_MT": "Sneaking", "NPC_Sprinting_MT": "Sprinting",
           "AIControlledNPC_Sprinting_MT": "Sprinting, moved by the game", "Falmer_Default_MT": "Falmer", "DraugrDefault_MT": "Draugr", "SpiderDefault_MT": "Frostbite spider", "ChaurusDefault_MT": "Chaurus", "Wolf_Default_MT": "Wolf"}
    sp = r["speed"]["player"]
    put("speeds", table(["Movement", "Record", "Walk: base x multiplier = units a second", "Run: base x multiplier = units a second", "Walk, m/s", "Run, m/s"],
                        [[say[e], e, f"{m['forward walk']} x {sp}% = {m['forward walk'] * sp / 100:.1f}", f"{m['forward run']} x {sp}% = {m['forward run'] * sp / 100:.1f}", f"{m['forward walk'] * sp / 7000:.2f}", f"{m['forward run'] * sp / 7000:.2f}"]
                         for e in say for _, m in [r["moves"][e]]]))
    g = r["guards"]
    put("guards", f"The player's speed multiplier is {sp}. Of the {sum(g.values())} records whose name ends in Guard, " + ", ".join(f"{n} have {k}" for k, n in g.most_common()) + ".")
    where, out = stealth.noise(ix)
    rows = sorted(where.items(), key=lambda x: -sum(x[1][0].values()))
    put("noise", table(["Interior", "Dungeon and kind", "Vertical", "Horizontal"],
                       [[ix["cells"][c]["edid"], f"{d[0]}, {d[1]}" if d else ix["cells"][c]["name"] or "", n["TrapBoneAlarmVertical"], n["TrapBoneAlarmHorizontal"]] for c, (n, d) in rows]))
    tot = Counter()
    for n, _ in where.values():
        tot += n
    put("noise sum", f"{sum(tot.values())} noise traps stand in {len(where)} interiors ({tot['TrapBoneAlarmVertical']} vertical, {tot['TrapBoneAlarmHorizontal']} horizontal), and {sum(out.values())} outdoors (" + ", ".join(f"{n} in {w}" for w, n in out.most_common()) + ").")


def main(*a: str) -> None:
    for x in a or ("4",):
        globals()[f"section{x}"]()
        print("section", x, "written")


if __name__ == "__main__":
    main(*sys.argv[1:])
