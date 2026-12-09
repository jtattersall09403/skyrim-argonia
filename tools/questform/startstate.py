"""The state a quest is walked from, alone, on a new game: the console lines that bring the earlier quests to the
stage that starts it and give the player what it expects him to hold.

    python3 -m tools.questform.startstate <quest id or code> [--forms DIR]    (default out/questform-nw)
    python3 -m tools.questform.startstate --check     every price a quest asks against the gold the quests give
    python3 -m tools.questform.startstate <quest> --apply   typed into the running new game and read back: every stage,
                                                     item and value set must show (a line not taken is typed once more;
                                                     exit 1 naming any still not taken)

The quests it waits on are walked back from its start (`quest_stage`) or its first triggers on another quest's stage,
each brought to that stage in order with `setstage`, which also runs that stage's own results (the next quest
started, as in play). What the stages passed on the way give, which setstage does not run, is given by console: the
gold in one sum, the items, spells, powers, ranks and skills (gains only, and of a choice the first way). Each thing
a line or stage of the quest asks the player to hold that an earlier quest gives is added with `player.additem`. The walk runs from the quest's first stage to its end and stops once the next quest is
seen started; the quests started by it are printed last.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def load(forms: Path) -> dict[str, dict]:
    return {f["quest"]["id"]: f for f in (json.loads(p.read_text()) for p in sorted(forms.glob("*.json")))}


def waits_on(f: dict) -> tuple[str, int] | None:
    """(quest, stage) that starts this one: its quest_stage start, else its first trigger on another quest's stage
    from its start stage."""
    st = f["quest"]["start"]
    if st["by"] == "quest_stage":
        return st["quest"], st["quest_stage"]
    for t in f["triggers"]:
        if t["kind"] == "quest_stage" and t.get("prerequisite") == st["stage"]:
            return t["quest"], t["quest_stage"]
    return None


def chain(qid: str, by: dict[str, dict]) -> list[tuple[str, int]]:
    out, seen = [], set()
    while qid in by and (w := waits_on(by[qid])) and w[0] not in seen:
        seen.add(w[0])
        out.insert(0, w)
        qid = w[0]
    return out


def expected_items(f: dict, earlier: list[dict]) -> list[str]:
    given = {r["item"] for e in earlier for r in [x for s in e["stages"] for x in s["results"]] +
             [x for ln in e["lines"] for x in ln["results"]] if r.get("do") == "give_item"}
    given |= {r["id"] for e in earlier for r in e["refs"] if r.get("kind") == "thing"}
    first = min(s["number"] for s in f["stages"] if s["shown"]) if any(s["shown"] for s in f["stages"]) else 0
    asked = [c["item"] for ln in f["lines"] if ln["first_stage"] <= first for c in ln["conditions"]
             if c.get("is") == "item_count_at_least" and not c.get("not")]
    return [i for i in dict.fromkeys(asked) if i in given]


STOCK = {"item.gold": "f", "item.lockpick": "a"}   # Skyrim's Gold001 and Lockpick, as the console takes them


def choice_rest(f: dict) -> set[int]:
    """The stages a player passes only by one choice among several: lines said at the same stage by the same speaker
    (or answers of the same line) that set different stages are one choice, and every stage of it but the lowest is
    left out of what a start state carries (the first trade, the first kit, as one player would have)."""
    parent = {a: ln["id"] for ln in f["lines"] for a in ln["answers"]}
    groups: dict[tuple, set[int]] = {}
    for ln in f["lines"]:
        sets = {r["stage"] for r in ln["results"] if r.get("do") == "set_stage"}
        if sets:
            groups.setdefault((ln["speaker"], parent.get(ln["id"]), ln["first_stage"]), set()).update(sets)
    return {s for g in groups.values() if len(g) > 1 for s in sorted(g)[1:]}


def carried(f: dict, stage: int) -> tuple[int, dict[str, int], list[str]]:
    """What a player holds from quest form `f` brought to `stage` by setstage, which runs that stage's results only:
    the gold and the console lines of everything the stages passed before it give (items, spells, powers, ranks,
    skills), the items net of what those stages take back. Gold only gained: a price paid belongs to one way through,
    and a start state stands for a player who kept what he was given."""
    skip = choice_rest(f)
    gold, items, out = 0, {}, []
    for s in sorted(f["stages"], key=lambda s: s["number"]):
        if s["number"] >= stage or s["number"] in skip or s.get("ending", "none") != "none":
            continue
        for r in s["results"]:
            do = r.get("do")
            if do == "give_gold":
                gold += int(r["amount"])
            elif do == "give_item" and r["item"] == "item.gold":
                gold += int(r.get("count", 1))
            elif do in ("give_item", "take_item"):
                n = int(r.get("count", 1))
                items[r["item"]] = items.get(r["item"], 0) + (n if do == "give_item" else -n)
            elif do in ("teach_spell", "learn_power"):
                out.append(f"player.addspell {r['spell']}")
            elif do == "set_rank":
                out.append(f"player.addtofaction {r['faction']} {r['rank']}")
            elif do == "raise_skill":
                out.append(f"player.modav {r['skill']} {r['by']}")
    return gold, items, out


def given_gold(f: dict, stage: int) -> int:
    """The gold the stage itself gives when setstage runs it."""
    st = next((s for s in f["stages"] if s["number"] == stage), {"results": []})
    return sum(int(r["amount"]) for r in st["results"] if r.get("do") == "give_gold")


def lines(qid: str, by: dict[str, dict]) -> list[str]:
    if qid not in by:
        raise SystemExit(f"startstate: no form of {qid}")
    ch = chain(qid, by)
    out = [f"setstage {by[q]['quest']['editor_id']} {s}" for q, s in ch]
    gold, items = 0, {}
    for q, s in ch:
        g, its, more = carried(by[q], s)
        gold += g
        out += more
        for i, n in its.items():
            items[i] = items.get(i, 0) + n
    out += [f"player.additem {STOCK.get(i, i)} {n}" for i, n in items.items() if n > 0]
    if gold:
        out.append(f"player.additem f {gold}")
    for i in expected_items(by[qid], [by[q] for q, _ in ch]):
        if items.get(i, 0) <= 0:
            out.append(f"player.additem {i} 1")
    if not ch and by[qid]["quest"]["start"]["by"] == "start_quest":
        out.append(f"startquest {by[qid]['quest']['editor_id']}")
    return out


def held_gold(qid: str, by: dict[str, dict]) -> int:
    """The gold a quest's start state leaves the player with: what the earlier quests gave on the way to its start."""
    return sum(carried(by[q], s)[0] + given_gold(by[q], s) for q, s in chain(qid, by))


def check(by: dict[str, dict]) -> list[str]:
    """Every price a quest asks (a line that needs the player to hold some gold) that a player with only what the
    earlier quests and this one's own stages gave cannot meet: the walk from its start state could not take that way,
    and neither could a player who spent nothing."""
    out = []
    for qid, f in by.items():
        start = held_gold(qid, by)
        for ln in f["lines"]:
            for c in ln["conditions"]:
                if c.get("is") != "gold_at_least" or c.get("not"):
                    continue
                have = start + carried(f, ln["first_stage"] + 1)[0]
                if have < int(c["gold"]):
                    out.append(f"{qid}: {ln['id']} asks {c['gold']} gold; the quests up to it give {have}")
    return out


def next_quests(qid: str, by: dict[str, dict]) -> list[str]:
    return [q for q, f in by.items() if (w := waits_on(f)) and w[0] == qid]


# the load order the game read, as the update saves it ({plugin: [index, light]}); a bench session's copy before any
ORDERS = [Path.home() / ".argonia" / "state" / "loadorder.json", Path.home() / ".argonia" / "bench" / "loadorder.json"]
FORM_KEY = re.compile(r"^(?:([0-9A-Fa-f]{1,6}):(\S+\.es[mpl])|(\S+\.es[mpl]):([0-9A-Fa-f]{1,6}))$")
VERBS = {"setstage", "startquest", "player.additem", "player.addspell", "player.addtofaction", "player.modav",
         "player.addperk"}


def load_order(paths: list[Path] | None = None) -> dict[str, list] | None:
    for p in paths or ORDERS:
        if p.exists():
            return {k.lower(): v for k, v in json.loads(p.read_text()).items()}
    return None


def console_id(key: str, order: dict) -> str:
    """A form key (`FID:Plugin` or `Plugin:FID`) as the console takes it: the load-order form id the running game
    gives it (a light plugin's FE index and its 12 bits)."""
    m = FORM_KEY.match(key)
    fid, plugin = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
    got = order.get(plugin.lower())
    if got is None:
        raise KeyError(f"{key}: {plugin} is not in the game's load order")
    idx, light = got
    n = int(fid, 16)
    return f"FE{idx:03X}{n & 0xFFF:03X}" if light else f"{idx:02X}{n & 0xFFFFFF:06X}"


def console(lines_: list[str], order: dict) -> list[str]:
    """The start state's lines as typed into the console: every form key turned into its load-order form id."""
    return [" ".join(console_id(t, order) if FORM_KEY.match(t) else t for t in ln.split()) for ln in lines_]


def syntax_faults(lines_: list[str]) -> list[str]:
    """Each line the console would refuse: an unknown verb, or an argument that is neither an editor id, a number nor
    a load-order form id (a plugin's name in it, a colon)."""
    out = []
    for ln in lines_:
        verb, *args = ln.split()
        if verb not in VERBS:
            out.append(f"{ln!r}: {verb} is no console verb a start state uses")
        out += [f"{ln!r}: {a} is not console syntax (a form id with its plugin's name)" for a in args
                if ":" in a or re.search(r"\.es[mpl]$", a, re.I) or not re.fullmatch(r"[A-Za-z0-9_.\-]+", a)]
    return out


SET = re.compile(r"^setstage (\S+) (\d+)$", re.I)
ADD = re.compile(r"^player\.additem (\S+) (\d+)$", re.I)
MOD = re.compile(r"^player\.modav (\S+) (-?\d+)$", re.I)
ITEM_ID = {"f": "0000000F", "a": "0000000A"}   # Gold001 and Lockpick, as the console's short ids give them


def expected(lines_: list[str]) -> tuple[dict[str, int], dict[str, int], dict[str, int]]:
    """What the lines set: each quest's stage (at least it), each item's count added, each actor value's change."""
    st, it, av = {}, {}, {}
    for ln in lines_:
        if m := SET.match(ln):
            st[m[1]] = max(st.get(m[1], 0), int(m[2]))
        elif m := ADD.match(ln):
            k = ITEM_ID.get(m[1].lower(), m[1].upper().zfill(8))
            it[k] = it.get(k, 0) + int(m[2])
        elif m := MOD.match(ln):
            av[m[1]] = av.get(m[1], 0) + int(m[2])
    return st, it, av


def missed(lines_: list[str], before: dict, after: dict) -> list[str]:
    """The lines whose effect the game does not show: a stage below the one set, an item count not grown by what was
    added, an actor value not moved by its change. `before`/`after`: the hand state's read-back ({stages, items, avs})."""
    st, it, av = expected(lines_)
    out = []
    for ln in lines_:
        if (m := SET.match(ln)) and (after.get("stages") or {}).get(m[1], -1) < int(m[2]):
            out.append(ln)
        elif m := ADD.match(ln):
            k = ITEM_ID.get(m[1].lower(), m[1].upper().zfill(8))
            if (after.get("items") or {}).get(k, -1) - max((before.get("items") or {}).get(k, 0), 0) < it[k]:
                out.append(ln)
        elif m := MOD.match(ln):
            if (after.get("avs") or {}).get(m[1], -1) - (before.get("avs") or {}).get(m[1], 0) < av[m[1]]:
                out.append(ln)
    return out


def _hand(label: str, args: list[str], run) -> dict:
    """One hand.sh call; the game's state line it wrote beside its still."""
    out = run(["tools/ingame/hand.sh", label, *args])
    still = (out or "").strip().splitlines()[-1] if out else ""
    try:
        return json.loads(Path(still).with_suffix(".json").read_text()).get("state") or {}
    except (OSError, ValueError):
        return {}


def apply(lines_: list[str], run=None) -> list[str]:
    """The start state typed into the game line by line, then read back (ArgoniaHandState's stages, items and actor
    values); a line whose effect does not show is typed once more, and the lines still not taken are returned. A mod's
    window taking the typing cuts a line silently: nothing is used until the read-back is whole."""
    import subprocess
    run = run or (lambda cmd: subprocess.run(cmd, cwd=Path(__file__).resolve().parents[2], capture_output=True,
                                             text=True).stdout)
    st, it, av = expected(lines_)
    ask = "|".join(x for x in (st and "stages=" + ",".join(st), it and "items=" + ",".join(it),
                               av and "avs=" + ",".join(av)) if x)
    before = _hand("startstate-before", ["-Cmd", ask, "-Wait"], run) if ask else {}
    for n, ln in enumerate(lines_):
        run(["tools/ingame/hand.sh", f"startstate-{n}", "-Console", ln])
    after = _hand("startstate-after", ["-Cmd", ask, "-Wait"], run) if ask else {}
    if ask and "stages" not in after:
        raise SystemExit("startstate: the hand plugin on the play machine reads no stages back yet (it comes with the "
                         "next update): check each setstage with `getstage` in the console before walking")
    bad = missed(lines_, before, after)
    if bad:
        for n, ln in enumerate(bad):
            run(["tools/ingame/hand.sh", f"startstate-again-{n}", "-Console", ln])
        after = _hand("startstate-again", ["-Cmd", ask, "-Wait"], run)
        bad = missed(lines_, before, after)
    return bad


def resolve(name: str, by: dict) -> str:
    if name in by:
        return name
    hit = [q for q, f in by.items() if f["quest"]["editor_id"].lower() == f"arg_{name.lower()}" or q.endswith("." + name.lower())]
    if len(hit) != 1:
        raise SystemExit(f"startstate: {name!r} is no quest of the forms")
    return hit[0]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.questform.startstate", description=__doc__.split("\n\n")[0])
    ap.add_argument("quest", nargs="?")
    ap.add_argument("--forms", default="out/questform-nw")
    ap.add_argument("--check", action="store_true", help="every quest's prices against the gold the quests give")
    ap.add_argument("--apply", action="store_true", help="type the lines into the running game (a new game) by hand.sh, "
                    "read back every stage, item and value set, type a line not taken once more; exit 1 naming any "
                    "line still not taken")
    o = ap.parse_args(argv)
    by = load(Path(o.forms))
    order = load_order()
    if o.check:
        faults = check(by)
        typed = []
        if order is None:
            typed.append("no load order of the game (~/.argonia/state/loadorder.json, written by the update)")
        else:
            for q in by:
                try:
                    typed += [f"{q}: {x}" for x in syntax_faults(console(lines(q, by), order))]
                except KeyError as e:
                    typed.append(f"{q}: {e.args[0]}")
        for x in faults:
            print("  NO  start state: " + x)
        for x in typed:
            print("  NO  start state console: " + x)
        print(f"start states: {len(by)} quests, {len(faults)} prices out of reach, {len(typed)} lines the console refuses")
        return 1 if faults or typed else 0
    if not o.quest:
        ap.error("a quest, or --check")
    q = resolve(o.quest, by)
    print(f"# {q}: a new game, then")
    if order is None:
        raise SystemExit("startstate: no load order of the game (~/.argonia/state/loadorder.json): the update writes it")
    typed = console(lines(q, by), order)
    for ln in typed:
        print(ln)
    if o.apply:
        bad = apply(typed)
        if bad:
            print("START STATE NOT WHOLE: the game does not show these lines taken, even typed twice: " + "; ".join(bad)
                  + ". Do not walk the quest from it: start a new game and apply it again.")
            return 1
        print("start state read back whole: every stage, item and value set shows in the game")
    nxt = next_quests(q, by)
    print("# the walk ends once " + (", ".join(nxt) + " is seen started" if nxt else "its ending is reached"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
