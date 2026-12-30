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
