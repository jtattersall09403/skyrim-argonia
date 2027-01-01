"""A quest's dungeon: the sheet of what the quest needs there, joined to the numbered places of the dungeon's page, its check, and the walk the
paper player takes through those places (docs/design/paper-playtest.md, "A dungeon in the quest").

    python3 -m tools.playtest needs <record.yaml> [--page <page.js>]      the sheet with where each need is met; exits 1 on any fault

The quest's record says what it needs (`dungeons`), and the dungeon's page says at which numbered place each need is met (`quest` on a stop). Neither
says the other's half, and the words that a person speaks or a thing has written on it stay in the record.

    dungeons:                                 in the record, one row for each dungeon the quest goes into
    - place: <place id>
      needs:
      - {id: eye-heals, kind: fact, what: "The Eye can heal or destroy.", before: 30, must: true}      kind: fact, thing, person or event
      - {id: tablet, kind: thing, ref: thing.x.tablet, what: ..., before: 40, must: true, safe: "why it can't be sold, lost or destroyed for good"}
      notYet:
      - {what: "What the seal is.", words: ["seal is", "made of the seal"]}                            any of these words would give it away
      differs: ["what may differ because of something the player did earlier"]
      shutsBehind: {past: mark.x, when: {flag: [flag.x, true]}}    # from that spot on nobody can go back out, only on

    quest: { "<quest id>": {                  on a stop of the page
      stage: 30,                              the quest reaches this stage here (a list when it's more than one)
      has: ["thing.x.tablet"],                the record's people and things that stand here
      enters: "<place id or room>",           arriving here is what the record's `placeEntered` waits for
      gives: [{ need: "eye-heals", how: "read", by: "thing.x.tablet", miss: "how somebody misses it here" }] } }
    side: "what shows that there's somewhere to look"     on a stop that the player can leave out; it hangs on the last main place before it

`how` is seen, said, read or done. Said and read name the topic or the thing of the record in `by`. Seen and done quote the page's own `words`, or name a person
or thing in `by`. A give with no `miss` says that nobody gets past without it, and the check holds it to that: it isn't on a side branch, and a stage of the quest waits
for its `by`, or `gate` says what in the dungeon stops them."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from tools.playtest.game import HarnessError

ROOT = Path(__file__).resolve().parents[2]
CARDS = ROOT / "newworld/sources/dungeons"
CORE = ROOT / "tools/newworld/design_pages/play/core.js"
KINDS = ("fact", "thing", "person", "event")
HOWS = ("seen", "said", "read", "done")
COMMANDS = ("try", "on", "explore", "leave")
COMMANDS_A_PLACE = 4          # what a run is allowed on top of the quest's own commands, for each numbered place
HELP = ("In here: try '<what you make of it and what you'd do>', then on (go further in), look (look about for anything you haven't noticed), "
        "explore <n> (a side way that looking showed you), leave (go back out).")
READ = """
const [core, squares, page] = process.argv.slice(1); if (squares) { globalThis.Paper = require(core); require(squares); } require(page);
const all = globalThis.DESIGNS, key = Object.keys(all)[0]; console.log(JSON.stringify(all[key]));
"""


# -- the page
def load_page(path) -> dict:
    """The page's design, as data. Its words are what the player is shown, so nothing of it is copied anywhere."""
    p = Path(path).resolve()
    if not p.exists():
        raise HarnessError(f"{path}: no such page")
    if not shutil.which("node"):
        raise HarnessError("node isn't on this machine, and a dungeon's page is read with it")
    squares = next((ROOT / c["page"]["map"] for c in map(json.loads, (f.read_text() for f in CARDS.glob("*.json"))) if c.get("page") and ROOT / c["page"]["words"] == p),
                   p.parent.parent / "paper" / p.stem / p.name)
    r = subprocess.run(["node", "-e", READ, str(CORE), str(squares) if squares.exists() else "", str(p)], capture_output=True, text=True, timeout=60)
    if r.returncode:
        raise HarnessError(f"{path}: the page can't be read: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else 'no reason given'}")
    return json.loads(r.stdout)


def page_of(place: str) -> Path | None:
    """The page that the dungeon's card names, or the one beside the full design that the card names."""
    f = CARDS / f"{place}.json"
    card = json.loads(f.read_text()) if f.exists() else {}
    if card.get("page"):
        return ROOT / card["page"]["words"]
    d = ROOT / card["design"] if card.get("design") else None
    p = d and d.parent.parent.parent / "pages" / f"{d.parent.name}.js"
    return p if p and p.exists() else None


def pages_for(q: dict, page=None) -> dict:
    """{place: design} for the record's dungeons. `page` is the file for a dungeon whose card names none yet; the ones with no page are left out."""
    out = {}
    for d in rows(q):
        f = page_of(d.get("place")) or page
        if f:
            out[d["place"]] = load_page(f)
    return out


def rows(q: dict) -> list[dict]:
    return [d for d in q.get("dungeons") or [] if isinstance(d, dict)]


def listed(x) -> list:
    return [] if x is None else x if isinstance(x, list) else [x]


def part(stop: dict, qid: str) -> dict:
    return (stop.get("quest") or {}).get(qid) or {}


def shown(stop: dict) -> str:
    return f"{stop.get('name', '')}\n{stop.get('text', '')}"


def after(stop: dict) -> str:
    return "\n".join(stop[k] for k in ("answer", "then") if stop.get(k))


def written(stop: dict) -> list[dict]:
    """What can be read at a stop: [{name, by, words}], the words as one text."""
    return [{"name": r.get("name") or "", "by": r.get("by"), "words": "\n\n".join(listed(r.get("words")))} for r in stop.get("read") or []]


def begins(design: dict, qid: str) -> dict:
    """{stage: the first number where the quest reaches it}"""
    out = {}
    for n, s in enumerate(design["stops"], 1):
        for st in listed(part(s, qid).get("stage")):
            out.setdefault(st, n)
    return out


def gives(design: dict, qid: str) -> list[tuple[int, dict, dict]]:
    return [(n, s, g) for n, s in enumerate(design["stops"], 1) for g in part(s, qid).get("gives") or []]


# -- the check
def _waited(R) -> set:
    """Every topic, person and thing that a stage of the quest waits for."""
    from tools.playtest.record import _args, _terms
    flags, out = set(), set()
    for st in R.stages.values():
        for sc in st.get("successors") or []:
            for k, a in _terms(sc.get("when")):
                args = _args(a) if a is not None else []
                if k == "flag" and args:
                    flags.add(args[0])
                elif k == "topicHeardFrom":
                    out.add(args[0])
                else:
                    out |= {x for x in args if isinstance(x, str)}
    return out | {h.get("thing") for h in R.hooks if h.get("setsFlag") in flags} | {i for i in R.rows if R.item_id(i) in out}


def _must_live(R) -> set:
    """The people whose death ends the quest in failure, so that nobody goes on without them."""
    from tools.playtest.record import _args, _terms
    return {_args(a)[0] for st in R.stages.values() for sc in st.get("failForward") or [] for k, a in _terms(sc.get("when")) if k == "npcAlive"}


def inside(R, place: str) -> list[str]:
    """The record's people and things that stand in the dungeon by themselves (what's in a chest or a pocket goes with it, and
    what has a room of its own there, such as the shore outside, stands in that room)."""
    return [r for r, p in R.rows.items() if (p.get("anchor") or {}).get("place") == place and not p["anchor"].get("room") and p.get("kind") != "marker" and not p.get("container") and not p.get("carriedBy")]


def sheet_faults(q: dict, d: dict) -> list[str]:
    """What's wrong with the sheet by itself, before there is any page."""
    stages, at, out, seen = {s.get("id") for s in q.get("stages") or []}, f"dungeon {d.get('place')}", [], set()
    if not d.get("place"):
        return ["dungeons: a row with no place"]
    if not d.get("needs"):
        out.append(f"{at}: no needs")
    for n in d.get("needs") or []:
        w = f"{at} need {n.get('id')}"
        if not n.get("id") or n["id"] in seen:
            out.append(f"{w}: no id, or an id used twice")
        seen.add(n.get("id"))
        if n.get("kind") not in KINDS:
            out.append(f"{w}: kind is one of {', '.join(KINDS)}")
        if not n.get("what"):
            out.append(f"{w}: no what (the need in one plain sentence)")
        if n.get("before") is None:
            out.append(f"{w}: no before (the stage that can't begin well without it)")
        elif stages and n["before"] not in stages:
            out.append(f"{w}: before {n['before']} is not a stage of the record")
        if n.get("kind") in ("thing", "person") and not n.get("ref"):
            out.append(f"{w}: a {n['kind']} with no ref")
        if n.get("kind") == "thing" and n.get("must") and not n.get("safe"):
            out.append(f"{w}: the quest can't go on without this thing, and safe doesn't say why it can't be sold, lost or destroyed for good")
    for y in d.get("notYet") or []:
        if not y.get("what") or not y.get("words"):
            out.append(f"{at} notYet: needs what (the thing that mustn't be told) and words (the words that would tell it)")
    return out


def page_faults(R, d: dict, design: dict) -> list[str]:
    """Where the sheet and the page disagree."""
    qid, place, stops = R.id, d["place"], design["stops"]
    at, out = f"dungeon {place}", []
    needs, starts, all_gives = {n["id"]: n for n in d.get("needs") or [] if n.get("id")}, begins(design, qid), gives(design, qid)
    waited, live, stand = _waited(R), _must_live(R), {}
    if stops and "side" in stops[0]:
        out.append(f"{at} number 1: a side branch has no main place before it")
    for n, s in enumerate(stops, 1):
        w, p = f"{at} number {n} ({s.get('name')})", part(s, qid)
        for st in listed(p.get("stage")):
            if st not in R.stages:
                out.append(f"{w}: stage {st} is not a stage of the record")
            elif "side" in s:
                out.append(f"{w}: the quest reaches stage {st} on a side branch, which the player can leave out")
        for r in p.get("has") or []:
            if r not in R.rows:
                out.append(f"{w}: has {r}, which the record doesn't place")
            stand.setdefault(r, n)
    for r in inside(R, place):
        if r not in stand:
            out.append(f"{at}: {r} stands in this dungeon in the record, and no number has it")
    for sid, st in R.stages.items():
        earlier = [x for x in R.stages.values() if x.get("place") == place and any(sc.get("to") == sid for sc in x.get("successors") or [])]
        if st.get("place") == place and earlier and sid not in starts and st.get("ending") != "failed" and not st.get("hidden"):
            out.append(f"{at}: stage {sid} begins in this dungeon, and no number says so (`stage`)")

    def sure(n, s, g):
        """None when nobody can get past without it, else what lets them."""
        if g.get("miss"):
            return f"number {n}: {g['miss']}"
        return f"number {n} is a side branch" if "side" in s else None
    for n, s, g in all_gives:
        w, by = f"{at} number {n} gives {g.get('need')}", g.get("by")
        if g.get("need") not in needs:
            out.append(f"{w}: the quest's sheet has no such need")
            continue
        how = g.get("how")
        if how not in HOWS:
            out.append(f"{w}: how is one of {', '.join(HOWS)}")
        if how == "said" and by not in R.topic:
            out.append(f"{w}: said, and by {by} is not a topic of the record")
        if how == "said" and by in R.topic and R.topic[by].get("person") not in (part(s, qid).get("has") or []):
            out.append(f"{w}: {R.topic[by].get('person')} says it, and isn't at this number (`has`)")
        if how == "read" and not (R.known(by) and R.text(by)):
            out.append(f"{w}: read, and by {by} is not a thing of the record with words on it")
        if how == "read" and g.get("words") and not any(x["by"] == by and g["words"] in x["words"] for x in written(s)):
            out.append(f"{w}: {by} doesn't say \"{g['words']}\" at this number (`read`)")
        if how in ("seen", "done"):
            if not by and not g.get("words"):
                out.append(f"{w}: {how}, with neither the page's words nor a person or thing of the record")
            if by and not R.known(by):
                out.append(f"{w}: by {by} is not in the record")
            if g.get("words") and g["words"] not in shown(s) + "\n" + after(s):
                out.append(f"{w}: the page doesn't say \"{g['words']}\" at this number")
        if by and how != "said" and by in R.rows:
            top = by
            while R.rows[top].get("container") or R.rows[top].get("carriedBy"):
                top = R.rows[top].get("container") or R.rows[top]["carriedBy"]
            if top not in (part(s, qid).get("has") or []) and top in inside(R, place):
                out.append(f"{w}: {by} isn't at this number (`has`)")
        if sure(n, s, g) is None and by and how != "seen" and by not in waited and not g.get("gate"):
            out.append(f"{w}: nothing says how it's missed, but no stage waits for {by} and no gate does (`miss`, or `gate`)")
    for i, need in needs.items():
        w, mine = f"{at} need {i}", [x for x in all_gives if x[2].get("need") == i]
        use = starts.get(need.get("before"))
        if not mine:
            out.append(f"{w}: no number on the page gives it")
            continue
        intime = [x for x in mine if use is None or x[0] <= use]
        if not intime:
            out.append(f"{w}: first met at number {mine[0][0]}, after stage {need['before']} has begun at number {use}")
            continue
        if need.get("must"):
            why = [sure(*x) for x in intime]
            if None not in why:
                out.append(f"{w}: the quest can't go on without it, and it can be missed ({'; '.join(why)})")
            firm = [x for x, y in zip(intime, why) if y is None]
            tellers = {R.topic[x[2]["by"]].get("person") if x[2].get("how") == "said" and x[2].get("by") in R.topic else need["ref"] if need.get("kind") == "person" else None for x in firm}
            if firm and None not in tellers and not tellers & live and len(tellers) < 2:
                out.append(f"{w}: the quest can't go on without it, and it's gone when {R.label(next(iter(tellers)))} is killed: give it a second place, or make the quest fail on that death")
    told = [(f"number {n}", shown(s) + "\n" + after(s)) for n, s in enumerate(stops, 1)]
    for n, s in enumerate(stops, 1):
        for x in written(s):
            told.append((f"number {n}, {x['name']}", x["words"]))
            mine = R.text(x["by"]) if R.known(x["by"]) else None
            if mine is not None and mine.split() != x["words"].split():
                out.append(f"{at} number {n}: the words of {x['by']} on the page aren't the record's (`text`)")
    here = set(stand) | {r for r, p in R.rows.items() if (p.get("container") or p.get("carriedBy")) in stand}
    told += [(r, R.text(r)) for r in sorted(here) if R.text(r)]
    told += [(t["id"], f"{t.get('intent') or ''}\n{t.get('fallback') or ''}") for t in R.topics if t.get("person") in here]
    told += [(f"the journal at stage {s}", R.stages[s].get("journalText") or "") for s in starts if s in R.stages]
    for y in d.get("notYet") or []:
        for word in y.get("words") or []:
            out += [f"{at}: {where} tells what mustn't be given away yet ({y.get('what')}): \"{word}\"" for where, text in told if word.lower() in text.lower()]
    return out


def faults(R, pages: dict | None) -> list[str]:
    out, known = [], set()
    for d in rows(R.q):
        bad = sheet_faults(R.q, d)
        out += bad
        known |= {n.get("id") for n in d.get("needs") or []}
        if d.get("place") and d["place"] not in (pages or {}):
            out.append(f"dungeon {d['place']}: no page (its card in newworld/sources/dungeons names none; give a draft with --page)")
        elif not bad:
            out += page_faults(R, d, pages[d["place"]])
    return out


def sheet(q: dict, pages: dict) -> str:
    """The needs, each with the numbers that meet it: what the writer and the designer both read."""
    out = []
    for d in rows(q):
        design = pages.get(d.get("place"))
        out += [f"# What {q.get('title') or q['id']} needs of {design['name'] if design else d.get('place')}", ""]
        before = [s for s in q.get("stages") or [] if s.get("place") != d.get("place") and (s.get("information") or {}).get("going")]
        if before:
            out += [f"The player arrives knowing (stage {before[0]['id']}): {before[0]['information']['going']}", ""]
        out += ["| Need | Kind | Needed by stage | Can the quest go on without it? | Where it's met |", "|---|---|---|---|---|"]
        for n in d.get("needs") or []:
            met = [f"{k}, {g.get('how')}" + (f", can be missed: {g['miss']}" if g.get("miss") else ", a side branch" if "side" in s else "")
                   for k, s, g in (gives(design, q["id"]) if design else []) if g.get("need") == n.get("id")]
            out.append(f"| {n.get('what')} (`{n.get('id')}`) | {n.get('kind')} | {n.get('before')} | {'No' if n.get('must') else 'Yes'} | {'<br>'.join(met) or 'nowhere yet'} |")
        out += [""] + [f"Not to be given away yet: {y.get('what')}" for y in d.get("notYet") or []] + [f"May differ: {x}" for x in d.get("differs") or []] + [""]
    return "\n".join(out)


# -- the walk
class Walk:
    """One dungeon as the game stands in it. What has happened is in g.s["dungeons"][place]; the words are the page's."""

    def __init__(self, g, place, design):
        self.g, self.place, self.stops, self.design = g, place, design["stops"], design
        self.row = next(d for d in rows(g.R.q) if d.get("place") == place)
        self.s = g.s["dungeons"].setdefault(place, {"at": 1, "in": False, "shown": [], "tried": {}, "looked": [], "left": False, "met": {}})

    @property
    def stop(self):
        return self.stops[self.s["at"] - 1]

    def has(self, ref) -> bool:
        return self.s["in"] and ref in (part(self.stop, self.g.R.id).get("has") or [])

    def past(self, ref) -> bool:
        """Whether the player has gone past the place where `ref` stands: it has been shown as it goes, or lies behind them."""
        n = next((i for i, s in enumerate(self.stops, 1) if ref in (part(s, self.g.R.id).get("has") or [])), None)
        return self.s["in"] and n is not None and (self.s["at"] > n or self.s["at"] == n and str(n) in self.s["tried"])

    def reads(self, arg) -> str | None:
        """The words of something here that only the page has: nothing of the quest's waits on it."""
        want = arg.strip().strip("'\"").lower().removeprefix("the ")
        x = next((x for x in written(self.stop) if want and want in x["name"].lower() and not self.g.R.known(x["by"])), None)
        return x and f"{x['name']}:\n{x['words']}"

    def told(self, arg) -> str | None:
        """Something that the place's own words name and the quest has no row for (a chest of potions, a bed)."""
        want = arg.strip().strip("'\"").lower().removeprefix("the ").split()
        if want and self.s["in"] and re.search(rf"\b{re.escape(want[-1])}", shown(self.stop).lower()):
            return f"The {' '.join(want)} is here. You look it over, and there's no more to it than you've been told. Nothing of your quest's is in it."
        return None

    def shut(self) -> bool:
        """Whether the way back out is gone: the player is at or past the spot that the sheet's `shutsBehind` names, and its condition holds."""
        b = self.row.get("shutsBehind") or {}
        n = next((i for i, s in enumerate(self.stops, 1) if part(s, self.g.R.id).get("enters") == b.get("past")), None) if b else None
        return n is not None and self.s["in"] and self.s["at"] >= n and self.g.holds(b.get("when"))

    def sides(self) -> list[int]:
        """The side branches that hang on the place the player stands in."""
        out, n = [], self.s["at"]
        if "side" in self.stop:
            return out
        while n < len(self.stops) and "side" in self.stops[n]:
            n += 1
            out.append(n)
        return out

    def main(self, n, step) -> int | None:
        n += step
        while 1 <= n <= len(self.stops) and "side" in self.stops[n - 1]:
            n += step
        return n if 1 <= n <= len(self.stops) else None

    def got(self, n, g) -> bool:
        s, by, how = self.g.s, g.get("by"), g.get("how")
        if how == "said":
            return any(h[0] == by for h in s["heard"])
        if how == "read":
            return by in s["read"]
        if how == "done" and by:
            return by in s["taken"] + s["opened"] + s["dead"] + s.get("yielded", []) + (s.get("struck") or []) or s["items"].get(self.g.R.item_id(by), 0) > 0
        if g.get("words"):
            return str(n) in self.s["tried"] or n in self.s["shown"] and g["words"] in shown(self.stops[n - 1])
        return n in self.s["shown"]

    def mark(self):
        for n, _, g in gives(self.design, self.g.R.id):
            if n in self.s["shown"] and g["need"] not in self.s["met"] and self.got(n, g):
                self.s["met"][g["need"]] = self.s["at"]

    def missing(self, stage=None) -> list[dict]:
        self.mark()
        return [n for n in self.row.get("needs") or [] if n["id"] not in self.s["met"] and (stage is None or n.get("before") == stage)]

    def screen(self) -> str:
        n = self.s["at"]
        if n not in self.s["shown"]:
            self.s["shown"].append(n)
        out = [f"[{self.design['name']}] {self.stop['name']}", self.stop["text"]]
        return "\n".join(out + [x for x in [self.g.here_lines()] if x] + ([] if str(n) in self.s["tried"] else ["", "Before you go on, say what you make of this place and what you'd try: try '...'"]))

    def enter(self) -> str:
        if self.s["left"] and not self.s["in"]:
            self.s["at"] = 1
        self.s["in"] = True
        return self.screen()

    def look(self) -> str:
        n, sides = self.s["at"], self.sides()
        if n not in self.s["looked"]:
            self.s["looked"].append(n)
        seen = [f"  {i}. {self.stops[k - 1]['side']}" for i, k in enumerate(sides, 1)]
        return self.screen() + ("\n\nYou look about, and notice:\n" + "\n".join(seen) + "\nTo go and see: explore <number>" if seen else "\n\nYou look about, and there's nothing that you haven't noticed.")

    def tried(self, text) -> str:
        if not text:
            return "Say it in words: try '...'"
        n = str(self.s["at"])
        self.s["tried"].setdefault(n, text)
        new = after(self.stop)
        return ("This is how it goes: " + new if new else "You get by here.") + (
            "\nAnything you want to do with the people and things named here, do with talk, use, take, read or fight. Saying it isn't doing it."
            if self.g.visible() else "") + "\nGo on when you're ready: on"

    def held(self) -> bool:
        """Something here that nobody gets past without, which the player can do now and hasn't."""
        g = self.g
        for x in part(self.stop, g.R.id).get("gives") or []:
            by = x.get("by")
            if x.get("miss") or "side" in self.stop or not by or x.get("how") == "seen" or self.got(self.s["at"], x) or g.s["ended"]:
                continue
            who = (g.R.topic.get(by) or {}).get("person")
            if x["how"] == "said" and who in g.visible() and g._alive(who) and any(t["id"] == by for t in g._open_topics(who)) or x["how"] != "said" and by in g.R.rows:
                return True
        return False

    def on(self) -> str:
        n = self.s["at"]
        if str(n) not in self.s["tried"]:
            return "Say first what you make of this place and what you'd try: try '...'"
        if self.held():
            return "The way on is still shut. There's something here that has to be done first."
        if "side" in self.stop:
            self.s["at"] = self.main(n, -1)
            return "You go back to where you turned aside.\n" + self.screen()
        nxt = self.main(n, 1)
        if nxt is None:
            return self.out(f"You come out of {self.design['name']}.")
        self.s["at"] = nxt
        return self.screen()

    def out(self, line) -> str:
        g = self.g
        self.s["in"] = False
        last = self.main(self.s["at"], 1) is None and "side" not in self.stop
        if last and not self.s["left"]:
            self.s["left"] = True
            g.s["pending"].append(self.milestone())
        return line

    def explore(self, arg) -> str:
        if self.s["at"] not in self.s["looked"]:
            return "You haven't noticed any other way. Look about first: look"
        k = arg.strip()
        if not k.isdigit() or not 1 <= int(k) <= len(self.sides()):
            return "There's no such way. Look about to see what there is: look"
        self.s["at"] = self.sides()[int(k) - 1]
        return self.screen()

    def milestone(self) -> dict:
        """The four questions on leaving, with what the page and the sheet say beside them."""
        late = {n["id"] for n in self.missing()}
        told = [f"{h}: {t}" for h, t in self.design.get("parts") or [] if h.startswith(("What the place is", "How you find out", "Who"))]
        needs = [n["what"] + (" (MISSED by this player)" if n["id"] in late else f" (met at number {self.s['met'][n['id']]})") for n in self.row.get("needs") or []]
        return {"stage": f"leaving {self.design['name']}", "kind": "dungeon", "ending": None, "title": self.design["name"], "journal": "", "objectives": [],
                "plan": {"ago": told[:2], "who": told[2:] or ["the people and creatures at the numbered places"], "learnt": needs,
                         "unknown": ["Still to be unknown: " + y["what"] for y in self.row.get("notYet") or []] or None}}

    def report(self) -> str:
        """dungeon.md: what the player met, said and missed, number by number."""
        self.mark()
        late, miss = self.missing(), {}
        for n, s, g in gives(self.design, self.g.R.id):
            miss.setdefault(n, []).append(g["need"])
        out = [f"# {self.design['name']}, as this player went through it", ""]
        out += [f"- **{n['what']}** (`{n['id']}`, needed by stage {n['before']}{', the quest cannot go on without it' if n.get('must') else ''}): "
                + (f"met at number {self.s['met'][n['id']]}" if n not in late else "MISSED") for n in self.row.get("needs") or []]
        out += ["", "| Number | Place | Looked about | What it gives the quest | What they made of it |", "|---|---|---|---|---|"]
        for n, s in enumerate(self.stops, 1):
            said = self.s["tried"].get(str(n)) or ("(seen, nothing said)" if n in self.s["shown"] else "(never seen: a side branch)" if "side" in s else "(never reached)")
            out.append(f"| {n} | {s['name']} | {'yes' if n in self.s['looked'] else 'no'} | {', '.join(miss.get(n, [])) or '-'} | {said.replace('|', '/').replace(chr(10), ' ')} |")
        return "\n".join(out) + "\n"
