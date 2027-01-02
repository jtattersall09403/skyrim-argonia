"""The quest form's structural checks: what the schema alone cannot say (docs/design/quest-form.md, "The rules").

`check(form)` returns every failure as (rule, one line). The schema runs first; a form that breaks it gets no
structural check (its shape is not known). Stages are by "done", as the engine has them: setting a stage already done
does nothing, and a quest's stage as a line's window reads it is the highest stage done (`stage-order` keeps every
stage set above the stage it is set from). Windows:
- a line is open while the quest's stage is from its first stage to its last;
- a trigger is open while its prerequisite stage is done, the stage it sets is not and the quest's stage is below its
  `until` (the graph below takes it as open at every such stage from its prerequisite on, an over-reach that `reach`
  in the paper game and `late-trigger`'s walk over what is done do not make);
- an objective is active at a stage it is shown at and is not completed at.

Every refusal of the builder (tools/ArgoniaPlugin/QuestForm.cs) that a form alone can show is a rule here, so a form
that passes `check` (and `check_set`) builds.
"""
from __future__ import annotations

import json
import math
import re
from collections import defaultdict
from pathlib import Path

from tools.questform import validate

# A switch on or off happens "away from the player": the switched reference stands in another interior cell than
# the speaker or thing that causes it, or across the interior/exterior line from it, or, both outdoors, at least this
# many units from it (docs/research/skyrim/quest-form-engine-facts.md).
AWAY_UNITS = 18000.0
# The engine's limits on result rows, as the builder counts them: all of a quest's stage rows together, and one line.
MAX_STAGE_RESULTS = 128
MAX_LINE_RESULTS = 128
# Regard is Skyrim's relationship rank, kept between these by the engine (ARG_Effects ChangeRegard).
REGARD_MIN, REGARD_MAX = -4, 4
# The ways of a quest the late-trigger walk follows at most (each a set of stages done); a quest with more is not walked.
MAX_WAYS = 50000

# What only the quest's place can supply (a spot, its own door): every other rule is still judged while these wait.
WAITS_ON_PLACE = {"not-placed", "door-new", "block-owed"}
# What the form can say and the builder can't make yet (docs/design/blocks.md, "Designed, not built"): a quest that uses one waits
# for it, as it waits for a place. A word leaves this table in the commit that proves its block in the game.
NOT_BUILT = {"speaker_at": "a line said at one spot only", "kind_count_at_least": "any item of a kind", "take_kind": "any item of a kind",
             "move_player": "the player moved behind a fade", "errands": "a person's errand", "uses": "a thing worked again and again",
             "counted": "an arrival that is only counted", "if_number": "a reading that is counted"}

RULES = ("schema", "vocabulary", "unique-ids", "stages-exist", "refs-exist", "placement", "not-placed", "lock", "owner", "contents",
         "item-id", "journal-text", "text-ascii",
         "way-out", "reachable", "objective-target-on", "asked-is-target", "completes-on-target", "hand-in", "held-take",
         "line-window", "switch-cause", "away", "must-live-fails", "must-live-window", "main-message", "death-hostile",
         "result-limits", "speaks-first-leads", "leads", "arrival", "same-thing", "stage-order", "trigger", "speaks-first", "answer", "prompt",
         "speaker", "hostile", "created", "line-said", "regard-range", "objective-left", "late-trigger", "check-label",
         "spell", "enemy", "perk", "map-marker", "bounty", "room", "recipe", "actor-dialogue", "prompt-self", "door-new", "sought-waits", "block-owed", "moves-about")

# A check on a prompt, as Skyrim shows it: in brackets, "(Persuade)" for Speech, the skill's name for any other,
# "(<n> gold)" for gold; never a threshold.
SKILL_LABEL = {"Speech": "Persuade", "OneHanded": "One-handed", "TwoHanded": "Two-handed", "HeavyArmor": "Heavy Armor",
               "LightArmor": "Light Armor"}
SPEECH_LABELS = ("Persuade", "Intimidate")
_SKILLS = ("Speech", "Sneak", "Lockpicking", "Pickpocket", "Alchemy", "OneHanded", "TwoHanded", "Archery", "Block",
           "HeavyArmor", "LightArmor", "Smithing", "Enchanting", "Alteration", "Conjuration", "Destruction", "Illusion",
           "Restoration")
_SKILL_WORDS = {w.lower(): s for s in _SKILLS for w in (s, SKILL_LABEL.get(s, s))} | \
    {w.lower(): "Speech" for w in SPEECH_LABELS}


def checks(conditions) -> list[tuple[str, object]]:
    """A line's checks the player can fail in front of the speaker: ("skill", skill) and ("gold", amount)."""
    out = []
    for c in conditions:
        if c.get("not"):
            continue
        if c["is"] == "skill_at_least":
            out.append(("skill", c["skill"]))
        elif c["is"] == "gold_at_least":
            out.append(("gold", c["gold"]))
    return out


def label_of(check) -> str:
    kind, v = check
    return f"{v} gold" if kind == "gold" else SKILL_LABEL.get(v, v)


def prompt_labels(prompt: str | None) -> list[tuple[str, object, str]]:
    """The check labels a prompt carries, as (kind, value, the words in brackets): ("skill", skill), ("gold", n), or
    ("threshold", skill) for a skill with a number; any other bracketed words are not a label."""
    out = []
    for inner in re.findall(r"\(([^()]*)\)", prompt or ""):
        w = inner.strip()
        m = re.fullmatch(r"(\d+) gold", w, re.IGNORECASE)
        if m:
            out.append(("gold", int(m.group(1)), w))
        elif w.lower() in _SKILL_WORDS:
            out.append(("skill", _SKILL_WORDS[w.lower()], w))
        else:
            m = re.fullmatch(r"([A-Za-z -]+?)\s+\d+", w)
            if m and m.group(1).lower() in _SKILL_WORDS:
                out.append(("threshold", _SKILL_WORDS[m.group(1).lower()], w))
    return out


def labelled(prompt: str, wanted) -> str:
    """The prompt with the label of every check in `wanted` it does not already carry, appended in brackets."""
    have = {(k, v) for k, v, _ in prompt_labels(prompt)}
    add = [label_of(c) for c in wanted if c not in have]
    return " ".join([prompt] + [f"({a})" for a in add])
# The rules over a set of forms played together (check_set).
SET_RULES = ("set-start", "set-stages", "result-limits")


def _schema(form) -> list[tuple[str, str]]:
    out = []
    for e in validate.errors(form):
        rule = "vocabulary" if (".conditions[" in e or ".results[" in e) else "schema"
        out.append((rule, e))
    return out


def _stage_sets(results) -> list[int]:
    """The stages a block of results sets: its set_stage rows, and each button of a choice."""
    return [r["stage"] for r in results if r["do"] in ("set_stage", "take_made_potion")] + \
        [b["stage"] for r in results if r["do"] == "choice" for b in r["buttons"]]


def start_on(form: dict, others: list[dict] | None) -> set[str] | None:
    """The refs on as the quest begins because the stages that start it switched them on: a stage of another form
    that is its `quest_stage` start or holds a `start_quest` result for it, its switches read in order; a ref counts
    when every such stage leaves it on. None when the quest is started by another quest and no starting stage is
    among `others` (the quest cannot be judged alone); an empty set for a quest a new game starts."""
    q = form["quest"]
    if q["start"]["by"] in ("game", "actor_dialogue"):
        return set()
    stages = []
    for f in others or []:
        for s in f["stages"]:
            if (q["start"]["by"] == "quest_stage" and f["quest"]["id"] == q["start"]["quest"]
                    and s["number"] == q["start"]["quest_stage"]) or any(
                    r["do"] == "start_quest" and r["quest"] == q["id"] for r in s["results"]):
                stages.append(s)
    if not stages:
        return None
    ons = []
    for s in stages:
        on: dict[str, bool] = {}
        for r in s["results"]:
            if r["do"] in ("switch_on", "switch_off"):
                on[r["ref"]] = r["do"] == "switch_on"
        ons.append({ref for ref, v in on.items() if v})
    return set.intersection(*ons)


class Form:
    def __init__(self, f: dict, start_on: set[str] | None = frozenset()):
        self.f = f
        self.start_on = start_on        # refs on as the quest begins (start_on()); None: its starter is not known
        self.qid = f["quest"]["id"]
        self.stages = {s["number"]: s for s in f["stages"]}
        self.numbers = sorted(self.stages)
        self.refs = {r["id"]: r for r in f["refs"]}
        self.lines = f["lines"]
        self.triggers = [t for t in f["triggers"] if "sets" in t]   # a cast that sets a number moves no stage
        # a sequence's wrong strike moves the quest too, from the same prerequisite (QuestForm's sequence)
        self.triggers += [{"id": t["id"] + ".wrong", "kind": "sequence", "prerequisite": t["prerequisite"], "sets": t["wrong"]}
                          for t in f["triggers"] if t.get("kind") == "sequence" and "wrong" in t]
        # a taking in someone's sight moves the quest to its own stage (QuestForm's `seen`)
        self.triggers += [{"id": t["id"] + ".seen", "kind": "seen", "ref": t["ref"], "by": t["seen"]["by"],
                           "prerequisite": t["prerequisite"], "sets": t["seen"]["sets"], "until": t["seen"]["until"]}
                          for t in f["triggers"] if "seen" in t]
        self.casts = [t for t in f["triggers"] if "sets" not in t]
        self.endings = [n for n, s in self.stages.items() if s["ending"] != "none"]
        self.first_end = min(self.endings) if self.endings else None

    def opens(self, ln, n):
        """A line is open at stage n inside its window unless it gates itself off n (GetStage != n)."""
        return ln["first_stage"] <= n <= ln["last_stage"] and not any(
            c["is"] == "stage_is" and c.get("not") and c["quest"] == self.f["quest"]["id"] and c["stage"] == n
            for c in ln["conditions"])

    def open_lines(self, n):
        return [ln for ln in self.lines if self.opens(ln, n)]

    def open_triggers(self, n):
        return [t for t in self.triggers if t["prerequisite"] <= n and t["sets"] != n and n < t.get("until", 256)]

    def edges(self, n) -> set[int]:
        out = set(_stage_sets(self.stages[n]["results"]))
        for ln in self.open_lines(n):
            out |= set(_stage_sets(ln["results"]))
        out |= {t["sets"] for t in self.open_triggers(n)}
        out.discard(n)
        return out

    def causes(self, n, seen=None) -> list[tuple[str, str | None]]:
        """How stage n can be set, as (kind, reference): a line (its speaker), a take, use or death trigger (its
        reference), another quest's stage, the quest's start, a who-must-live death, another stage's results. A
        stage's `if_held` result happens as that stage begins, so it has that stage's causes."""
        seen = (seen or set()) | {n}
        out = [("line", ln["speaker"]) for ln in self.lines if n in _stage_sets(ln["results"])]
        out += [(t["kind"], t.get("ref")) for t in self.triggers if t["sets"] == n]
        if self.f["quest"]["start"]["stage"] == n:
            out.append(("start", None))
        out += [("death", m["ref"]) for m in self.f["must_live"] if m["fail_stage"] == n]
        for s in self.f["stages"]:
            for r in s["results"]:
                if r["do"] == "set_stage" and r["stage"] == n:
                    early = "if_held" in r or "if_number" in r
                    if early and s["number"] not in seen:
                        out += self.causes(s["number"], seen)
                    elif not early:
                        out.append(("stage", None))
        return out

    def item_of(self, ref_id) -> str:
        """The form's id for a placed item thing: a unique thing (a template item, or an item whose id is its own) by
        its ref id; a stock thing (gold, lockpicks) by its base."""
        r = self.refs[ref_id]
        base = r["placement"].get("base", {})
        if base.get("kind") == "item" and base.get("id") != ref_id:
            return base["id"]
        return ref_id

    def errands(self):
        return [(r, e) for r in self.refs.values() for e in r.get("errands") or []]

    def _home(self) -> set:
        """The refs that an errand's end puts back as they began (a boat rowed over and brought home): they come and go by
        numbers, so a stage reads them as they began."""
        return {x["ref"] for _, e in self.errands() for x in e["then"] if x["do"] in ("switch_on", "switch_off")}

    def switches(self):
        """(stage from which it holds, ref, on) for every switch: a stage's own at that stage; a line's at the stage
        it sets, else (counted against the player) an off from its first stage and an on from its last."""
        out = []
        for n, s in self.stages.items():
            out += [(n, r["ref"], r["do"] == "switch_on") for r in s["results"] if r["do"] in ("switch_on", "switch_off")]
            # bringing a person to the player switches them on beside the player (blocks.md: the visitor)
            out += [(n, r["ref"], True) for r in s["results"] if r["do"] == "bring_to_player"]
        home = self._home()
        for ln in self.lines:
            sets = _stage_sets(ln["results"])
            for r in ln["results"]:
                if r["do"] in ("switch_on", "switch_off") and r["ref"] not in home:
                    on = r["do"] == "switch_on"
                    at = min(sets) if sets else (ln["last_stage"] if on else ln["first_stage"])
                    out.append((at, r["ref"], on))
        return out

    def on_at(self, ref_id, n) -> bool:
        r = self.refs.get(ref_id)
        if r is None:
            return False
        if r.get("parent"):                  # on with the marker it hangs on
            return self.on_at(r["parent"], n) != bool(r.get("parent_opposite"))
        state = r["enabled"] or ref_id in (self.start_on or ())
        for at, ref, on in sorted((s for s in self.switches() if s[1] == ref_id), key=lambda s: (s[0], s[2])):
            if at <= n:
                state = on
        return state

    def active_objectives(self, n):
        return [o for o in self.f["objectives"] if n in o["shown_at"] and n not in o["completed_at"]]

    def position(self, ref_id):
        r = self.refs.get(ref_id)
        if r is None:
            return None
        if "at" in r:
            return r["at"]
        box = r["placement"].get("container") or r["placement"].get("carried_by")
        return self.position(box) if box else None


def _named_stages(fm: Form):
    q = fm.f["quest"]
    yield "the quest's start", q["start"]["stage"]
    for o in fm.f["objectives"]:
        for n in o["shown_at"] + o["completed_at"]:
            yield f"objective {o['number']}", n
    for ln in fm.lines:
        yield f"line {ln['id']}", ln["first_stage"]
        yield f"line {ln['id']}", ln["last_stage"]
        for n in _stage_sets(ln["results"]):
            yield f"line {ln['id']}", n
        for c in ln["conditions"]:
            if c["is"].startswith("stage_") and c["quest"] == fm.qid:
                yield f"line {ln['id']}", c["stage"]
    for s in fm.f["stages"]:
        for n in _stage_sets(s["results"]):
            yield f"stage {s['number']}", n
    for t in fm.triggers:
        yield f"trigger {t['id']}", t["prerequisite"]
        yield f"trigger {t['id']}", t["sets"]
        if "until" in t:
            yield f"trigger {t['id']}", t["until"]
    for m in fm.f["must_live"]:
        yield f"who-must-live {m['ref']}", m["fail_stage"]
        for k in ("from", "to"):
            if k in m:
                yield f"who-must-live {m['ref']}", m[k]


def _named_refs(fm: Form):
    def from_results(where, results):
        for r in results:
            if "ref" in r:
                yield where, r["ref"]
            if r["do"] in ("move_player", "move_to"):
                yield where, r["to"]
    for ln in fm.lines:
        w = f"line {ln['id']}"
        yield w, ln["speaker"]
        yield from from_results(w, ln["results"])
        for c in ln["conditions"]:
            if "ref" in c:
                yield w, c["ref"]
    for w, res in _all_results(fm):
        if not w.startswith("line "):
            yield from from_results(w, res)
    for o in fm.f["objectives"]:
        for t in o["targets"]:
            yield f"objective {o['number']}", t
    for t in fm.triggers:
        if "ref" in t:
            yield f"trigger {t['id']}", t["ref"]
        if "by" in t:
            yield f"trigger {t['id']}", t["by"]
        for r in t.get("refs") or []:
            yield f"trigger {t['id']}", r
    for m in fm.f["must_live"]:
        yield "who-must-live", m["ref"]
    for r in fm.f["refs"]:
        for box in (r["placement"].get("container"), r["placement"].get("carried_by")):
            if box:
                yield f"ref {r['id']}", box
        for x in (r.get("day") or []) + (r.get("errands") or []):
            yield f"ref {r['id']}", x["at"]
        for u in r.get("uses") or []:
            yield from ((f"ref {r['id']} use", c["ref"]) for c in u["conditions"] if "ref" in c)


def check(form, others: list[dict] | None = None) -> list[tuple[str, str]]:
    """Every rule over one form. `others`: the forms it is played with, from which the stage that starts it is read
    (what that stage switches on is on as the quest begins)."""
    out = _schema(form)
    if out:
        return out
    fm = Form(form, start_on(form, others))
    out += _unique(fm)
    out += [("stages-exist", f"{w} names stage {n}, which the quest does not have")
            for w, n in _named_stages(fm) if n not in fm.stages]
    out += [("refs-exist", f"{w} names {r}, which is not one of the form's refs")
            for w, r in _named_refs(fm) if r not in fm.refs]
    line_ids = {ln["id"] for ln in fm.lines}
    out += [("refs-exist", f"line {ln['id']} answers with {a}, which is not one of the form's lines")
            for ln in fm.lines for a in ln["answers"] if a not in line_ids]
    out += [("refs-exist", f"{w} locks or unlocks {r}, which is not a door")
            for w, res in _all_results(fm) for x in res if x["do"] in ("lock_door", "unlock_door")
            for r in [x["ref"]] if r in fm.refs and fm.refs[r]["kind"] != "door"]
    out += [("vocabulary", f"stage {s['number']}: speaker_hostile is a line's result (the speaker turns hostile)")
            for s in form["stages"] if any(r["do"] == "speaker_hostile" for r in s["results"])]
    out += [("vocabulary", f"line {ln['id']}: open_recipe is a stage's result (a recipe opens when its stage is done)")
            for ln in fm.lines if any(r["do"] == "open_recipe" for r in ln["results"])]
    out += [("vocabulary", f"line {ln['id']}: if_held and if_number are a stage's results (checked as the stage begins)")
            for ln in fm.lines if any("if_held" in r or "if_number" in r for r in ln["results"])]
    out += _placement(fm)
    out += _moves_about(fm)
    out += _not_built(fm)
    out += _lock_owner_contents(fm)
    out += _actor_dialogue(fm)
    waits = {r for r, _ in out}
    if waits - WAITS_ON_PLACE:
        return out          # the graph rules below need every named stage and ref to exist
    out += _item_ids(fm)
    out += _journal(fm)
    out += _ascii(fm)
    out += _graph(fm)
    out += _objectives(fm)
    out += _asked(fm)
    out += _completes(fm)
    out += _hand_in(fm)
    out += _held_take(fm)
    out += _windows(fm)
    out += _switch_cause(fm)
    out += _away(fm)
    out += _sought(fm)
    out += _must_live(fm)
    out += _death_hostile(fm)
    out += _limits(fm)
    out += _speaks_first(fm)
    out += _leads(fm)
    out += [("arrival", m) for m in arrival_inside(fm.f)]
    out += _stage_order(fm)
    out += _builder(fm)
    out += _said(fm)
    out += _regard(fm)
    out += _gifts(fm)
    out += _powers(fm)
    out += _left(fm)
    out += _late(fm)
    out += _labels(fm)
    out += _prompt_self(fm)
    if waits:               # with a spot still to be set nothing can be shown away from the player: judged once it is
        out = [f for f in out if f[0] != "away"]
    return out


ACQUAINTED_BASELINE = Path(__file__).resolve().parents[2] / "story/data/stranger_greetings_baseline.json"


def acquainted_baseline(path: Path = ACQUAINTED_BASELINE) -> set[str]:
    """The findings of `acquainted` standing when the check came (2026-12-12): reported, never failed, until the
    dialogue track writes their greetings; a new finding fails."""
    return set(json.loads(path.read_text())) if path.exists() else set()


def acquainted(fm: Form) -> list[str]:
    """A person the player has surely met (a line of theirs moved the quest to stage T) greets as a stranger at a
    stage after T reachable from it where no greeting of theirs in this quest is open: their place's stranger greeting answers
    a player they have dealt with (quest-write section 4; dialogue-write, Greetings). One finding per person and
    stage: `<quest> <speaker> stage <n> (met by stage <T>)`. Run over the staged quests by the gate (make check) and by
    `python3 -m tools.questform acquainted`; a finding not in the baseline fails."""
    met: dict[str, int] = {}
    for ln in fm.lines:
        if ln["kind"] == "greeting":
            continue
        for t in _stage_sets(ln["results"]):
            if t in fm.stages:
                met[ln["speaker"]] = min(met.get(ln["speaker"], t), t)
    out = []
    for who, t in sorted(met.items()):
        seen, todo = set(), [t]
        while todo:
            n = todo.pop()
            if n in seen or n not in fm.stages:
                continue
            seen.add(n)
            todo += [m for m in fm.edges(n) if m > n]   # forward: a lower stage a trigger names is no step back in time
        for n in sorted(seen):
            if not any(m["speaker"] == who and m["kind"] == "greeting" and fm.opens(m, n) for m in fm.lines):
                out.append(f"{fm.qid} {who} stage {n} (met by stage {t})")
    return out


def ways(fm: Form, cap: int = MAX_WAYS):
    """Every way the quest can stand, as (stage, the stages done, the triggers open): walked from the start over what
    is done, as the engine has it (a trigger is open while its prerequisite is done, its stage is not and the quest's
    stage is below its `until`); every result, line and trigger that sets a stage is taken as able to fire, but a line
    that asks the player to hold a thing a take trigger is still waiting for (taking it, or holding it as the
    trigger's prerequisite began, sets the trigger's stage); no other condition, nor an `if_held`, is read. None when
    the quest has more than `cap` ways."""
    start = fm.f["quest"]["start"]["stage"]
    lines = [(ln["first_stage"], ln["last_stage"], _stage_sets(ln["results"]),
              {c["item"] for c in ln["conditions"] if c["is"] == "item_count_at_least" and not c.get("not")})
             for ln in fm.lines]
    takes = [(fm.item_of(t["ref"]), t) for t in fm.triggers if t["kind"] == "take" and t["ref"] in fm.refs]

    def open_at(n, done):
        return [t for t in fm.triggers if t["prerequisite"] in done and t["sets"] not in done
                and n < t.get("until", 256)]

    def held(items, done):
        return not any(i in items and t["prerequisite"] in done and t["sets"] not in done for i, t in takes)
    seen, todo, out = {frozenset({start})}, [frozenset({start})], []
    while todo:
        done = todo.pop()
        n = max(done)
        trig = open_at(n, done)
        out.append((n, done, trig))
        if fm.stages[n]["ending"] != "none":
            continue
        nxt = set(_stage_sets(fm.stages[n]["results"])) | {t["sets"] for t in trig}
        nxt |= {m for a, b, sets, items in lines if a <= n <= b and held(items, done) for m in sets}
        for m in nxt - done:
            if m not in fm.stages:
                continue
            d = done | {m}
            if d not in seen:
                if len(seen) >= cap:
                    return None
                seen.add(d)
                todo.append(d)
    return out


def late_triggers(fm: Form) -> dict[str, int]:
    """Each death, take or use trigger that can fire after the quest has passed the stage it sets (it is open while a
    later stage, not an ending, is the quest's stage): its journal entry and objectives would come late and be untrue.
    By trigger id, the highest such stage."""
    w = ways(fm)
    out = {}
    for n, _done, trig in w or []:
        if fm.stages[n]["ending"] != "none":
            continue
        for t in trig:
            if t["kind"] in ("death", "take", "seen", "use", "open") and n > t["sets"] and fm.stages[t["sets"]]["ending"] == "none":
                out[t["id"]] = max(out.get(t["id"], 0), n)
    return out


def _late(fm: Form):
    """A death, take or use trigger that sets a stage is open only while that stage can still come next: once the
    quest can stand at a later stage while it is open, it carries `until`, the stage from which it no longer fires.
    An `until` is above its prerequisite (else the trigger is never open)."""
    out = [("late-trigger", f"trigger {t['id']}: until {t['until']} is not above its prerequisite "
            f"{t['prerequisite']}, so it never fires") for t in fm.triggers
           if "until" in t and t["until"] <= t["prerequisite"]]
    for tid, n in sorted(late_triggers(fm).items()):
        t = next(x for x in fm.triggers if x["id"] == tid)
        out.append(("late-trigger", f"trigger {tid} can still set stage {t['sets']} once the quest is at stage {n}: "
                    "give it `until`, the stage from which it no longer fires"))
    return out


def _labels(fm: Form):
    """Every line with a skill or gold check says so on its prompt, as Skyrim does: "(Persuade)" for Speech, the
    skill's name for another, "(<n> gold)"; the lines of one speaker and prompt (a check and its fallback) share it.
    A label no line of the prompt checks, a check of another amount, or a threshold shown is refused."""
    out, groups = [], defaultdict(list)
    for ln in fm.lines:
        if ln["prompt"]:
            groups[(ln["speaker"], ln["prompt"])].append(ln)
    for (_who, prompt), lns in groups.items():
        want = {c for ln in lns for c in checks(ln["conditions"])}
        have = prompt_labels(prompt)
        ids = ", ".join(ln["id"] for ln in lns)
        for kind, v, words in have:
            if kind == "threshold":
                out.append(("check-label", f"line {ids}: the prompt shows a threshold ({words}): a check shows only "
                            f"its label ({label_of(('skill', v))})"))
            elif (kind, v) not in want:
                out.append(("check-label", f"line {ids}: the prompt's ({words}) is no check of the line"))
        got = {(k, v) for k, v, _ in have}
        out += [("check-label", f"line {ids}: its {c[0]} check {c[1]} is not on its prompt: add "
                 f"({label_of(c)})") for c in sorted(want - got, key=str)]
    return out


def _prompt_self(fm: Form):
    """A prompt is what the player says to the speaker, so it never calls the speaker by the name the game shows over
    them: "Who is Nesh-Deeka?" or "Are you Nesh-Deeka?" said to Nesh-Deeka (dialogue-write section 4, "A topic makes
    sense said to this person, here, now"). Calling them by it ("Sei-Wan, come home.", "Come home, Sei-Wan.") is
    speaking to them, and passes."""
    out = []
    for ln in fm.lines:
        name = (fm.refs.get(ln["speaker"]) or {}).get("name")
        n = re.escape(name or "")
        said = re.sub(rf"(?:^|(?<=[(.!?]\s)|(?<=\)\s)){n},|,\s*{n}\s*(?=[.!?]|$)", "", ln["prompt"] or "", flags=re.I)
        if ln["prompt"] and name and re.search(rf"\b{n}\b", said, re.I):
            out.append(("prompt-self", f"line {ln['id']}: the prompt {ln['prompt']!r} calls its own speaker "
                        f"{name} by name: ask what the player would say to them, after what they have just said"))
    return out


def _stage_order(fm: Form):
    """No result or trigger sets a stage at or below a stage that must already be done for it to fire: a stage's
    results set stages above it, a line's above its last stage, a trigger's above its prerequisite, a who-must-live
    row's failed ending above every stage of its window. What the engine reports after a lower stage is set was never
    measured, and nothing rests on it."""
    out = []
    for s in fm.f["stages"]:
        out += [("stage-order", f"stage {s['number']} sets stage {n}, not above it") for n in _stage_sets(s["results"])
                if n <= s["number"]]
    for ln in fm.lines:
        out += [("stage-order", f"line {ln['id']} (open to stage {ln['last_stage']}) sets stage {n}, not above its "
                 "window") for n in _stage_sets(ln["results"]) if n <= ln["last_stage"]]
    out += [("stage-order", f"trigger {t['id']} sets stage {t['sets']}, not above its prerequisite {t['prerequisite']}")
            for t in fm.triggers if t["sets"] <= t["prerequisite"]]
    live = [n for n in fm.numbers if fm.stages[n]["ending"] == "none"]
    for m in fm.f["must_live"]:
        top = max([n for n in live if n <= m.get("to", n)] or [0])
        if m["fail_stage"] <= top:
            out.append(("stage-order", f"who-must-live {m['ref']}: its failed ending {m['fail_stage']} is not above "
                        f"stage {top} of its window"))
    return out


def built_rows(fm: Form) -> int:
    """The quest's stage rows as the builder writes them (QuestForm.cs, "The stage rows"), without the rows other
    forms add (check_set counts those): the start checks, every result (a set_stage `if_held` is two), each objective
    completed and shown, the one SetActive, and on each ending the one row closing every objective, the side-quest
    count (not on a main quest) and Stop."""
    f, start = fm.f, fm.f["quest"]["start"]["stage"]
    n = sum(1 for m in f["must_live"] if m.get("from", start) <= start <= m.get("to", start))
    n += sum(1 for t in fm.triggers if t["kind"] == "death" and t["prerequisite"] == start)
    n += sum(1 + ("if_held" in r or "if_number" in r) for s in f["stages"] for r in s["results"])
    objs = f["objectives"]
    n += sum(len([x for x in o["completed_at"] if x in fm.stages]) + len([x for x in o["shown_at"] if x in fm.stages])
             for o in objs)
    n += 1 if objs else 0
    for s in f["stages"]:
        if s["ending"] != "none":
            n += bool(objs) + (s["ending"] == "completed" and f["quest"]["kind"] != "main") + 1
    return n


def added_rows(forms: list[dict]) -> dict[str, int]:
    """The rows each quest's stages carry for other forms: a quest started by its stage (one), another form's
    quest-stage trigger on it (two)."""
    out = defaultdict(int)
    for f in forms:
        st = f["quest"]["start"]
        if st["by"] == "quest_stage":
            out[st["quest"]] += 1
        for t in f["triggers"]:
            if t["kind"] == "quest_stage":
                out[t["quest"]] += 2
    return out


def _builder(fm: Form):
    """The builder's refusals a form alone shows (QuestForm.cs): one trigger script of a kind per ref (a who-must-live
    row without the message and without a window is a death script too); one speaks-first line in a quest; an answer
    line is some topic's answer, a topic or an answer has a prompt; a line's speaker is a person; only a new person is
    hostile; a thing made in a container is on from the start and is never switched, locked or used. (The builder's
    refusals that need the load order, an owner sharing a base or a lock that states what the reference has, are
    not here.)"""
    out, seen = [], defaultdict(list)
    for t in fm.triggers:
        if t.get("ref"):
            seen[(t["ref"], t["kind"])].append(t)
    for m in fm.f["must_live"]:
        if not m["main_message"]:
            seen[(m["ref"], "death")].append({"id": f"who-must-live {m['ref']}", "sets": None})
    for (ref, kind), ts in seen.items():
        names = ", ".join(t["id"] for t in ts)
        if kind == "take":          # takes setting one stage are one script; a new placement takes a second stage
            stages = {t["sets"] for t in ts}
            fresh = "existing" not in fm.refs[ref]["placement"] and not fm.refs[ref]["placement"].get("container")
            if len(stages) > (2 if fresh else 1):
                out.append(("trigger", f"{ref} is taken towards {len(stages)} stages ({names}): a placed thing of "
                            "ours is taken towards two at most, any other thing one"))
        elif kind == "seen":        # the plain take's rows run after these: the stage they set closes it
            for t in ts:
                plain = next(x for x in fm.triggers if x["id"] == t["id"].removesuffix(".seen"))
                if plain["kind"] != "take" or t["sets"] < plain.get("until", 256) or fm.refs[t["by"]]["kind"] != "person":
                    out.append(("trigger", f"{t['id']}: a thing taken in a person's sight sets a stage at or above the plain "
                                "take's `until`, or both would move the quest"))
        elif len(ts) > 1:
            out.append(("trigger", f"{ref} carries {len(ts)} {kind} scripts ({names}): one trigger of a kind per "
                        "ref; make them one"))

    first = [ln["id"] for ln in fm.lines if ln["kind"] == "speaks_first"]
    if len(first) > 1:
        out.append(("speaks-first", f"{len(first)} speaks-first lines ({', '.join(first)}): a quest has one"))
    asked = {a for ln in fm.lines if ln["kind"] in ("topic", "speaks_first") for a in ln["answers"]}   # a speaker
    while True:   # an answer's own answers: an exchange in order, each step a reply to the one before
        more = {a for ln in fm.lines if ln["id"] in asked for a in ln["answers"]} - asked
        if not more:
            break
        asked |= more
    # who leads asks the question himself: his speaks-first line holds its answers as a topic does
    by_id = {ln["id"]: ln for ln in fm.lines}
    out += [("answer", f"answer line {ln['id']} is no topic's answer") for ln in fm.lines
            if ln["kind"] == "answer" and ln["id"] not in asked]
    out += [("answer", f"line {ln['id']} answers with {a}, which is not an answer line") for ln in fm.lines
            for a in ln["answers"] if a in by_id and by_id[a]["kind"] != "answer"]
    # an answer that moves the quest on has to be there at each stage it waits at: the talk that leads to it can be opened then
    asks = {}
    for ln in fm.lines:
        for a in ln["answers"]:
            asks.setdefault(a, []).append(ln)
    for ln in fm.lines:
        if ln["kind"] != "answer" or not any(r["do"] == "set_stage" for r in ln["results"]):
            continue
        for st in (n for n in sorted(fm.stages) if ln["first_stage"] <= n <= ln["last_stage"]):
            todo, met, opens = [ln], set(), ln["id"] not in asked
            while todo and not opens:
                x = todo.pop()
                if x["id"] not in met and x["first_stage"] <= st <= x["last_stage"]:
                    met.add(x["id"])
                    opens = x["kind"] != "answer"
                    todo += asks.get(x["id"], [])
            if not opens:
                out.append(("answer", f"answer line {ln['id']} moves the quest on at stage {st}, and no line that can be "
                            "said first at that stage leads to it"))
    out += [("prompt", f"{ln['kind']} line {ln['id']} has no prompt") for ln in fm.lines
            if ln["kind"] in ("topic", "answer") and not ln["prompt"]]
    out += [("speaker", f"line {ln['id']}: {ln['speaker']} is not a person") for ln in fm.lines
            if fm.refs[ln["speaker"]]["kind"] != "person"]
    for r in fm.f["refs"]:
        p = r["placement"]
        if r.get("hostile") and (r["kind"] != "person" or "existing" in p):
            out.append(("hostile", f"ref {r['id']}: only a new person is hostile (its base of ours is made "
                        "aggressive)"))
        if r.get("crime_faction") and (r["kind"] != "person" or "existing" in p or r.get("hostile")):
            out.append(("hostile", f"ref {r['id']}: only a new person who is not hostile keeps a place's law "
                        "(crime_faction); a placed person keeps its own, a hostile one has none"))
        if r.get("allies") and (r["kind"] != "person" or "existing" in p):
            out.append(("hostile", f"ref {r['id']}: only a new person stands with a group (allies): a person the "
                        "place already holds is in its people's factions"))
        if p.get("container") and not r["enabled"]:
            out.append(("created", f"ref {r['id']}: a thing made in a container is there from the start (enabled)"))
    made = {r["id"] for r in fm.f["refs"] if r["placement"].get("container")}
    for where, res in _all_results(fm):
        out += [("created", f"{where} {x['do']} {x['ref']}, a thing made in a container, which has no reference")
                for x in res if x.get("ref") in made and x["do"] in ("switch_on", "switch_off", "lock_door",
                                                                     "unlock_door", "give_ownership")]
    out += [("created", f"trigger {t['id']}: a thing made in a container is taken, not used") for t in fm.triggers
            if t["kind"] == "use" and t.get("ref") in made]
    return out


def _said(fm: Form):
    """Every line can be said: no line has all the conditions of an earlier line of the same speaker, kind and prompt
    whose window covers its own (the engine says the first that holds, so the later never would)."""
    out = []
    for i, ln in enumerate(fm.lines):
        if ln["kind"] == "scene":      # a scene's lines are said by its actions in turn, never chosen
            continue
        mine = {_ck(c) for c in ln["conditions"]}
        for e in fm.lines[:i]:
            if e["speaker"] == ln["speaker"] and e["kind"] == ln["kind"] and e["prompt"] == ln["prompt"] and \
                    e["first_stage"] <= ln["first_stage"] and ln["last_stage"] <= e["last_stage"] and \
                    {_ck(c) for c in e["conditions"]} <= mine:
                out.append(("line-said", f"line {ln['id']} can never be said: line {e['id']} before it holds whenever "
                            "it does"))
                break
    return out


def _ck(c) -> str:
    import json
    return json.dumps(c, sort_keys=True)


def _regard(fm: Form):
    out = []
    for where, res in _all_results(fm):
        out += [("regard-range", f"{where} changes regard by {x['by']}: regard is Skyrim's relationship rank, "
                 f"{REGARD_MIN} to {REGARD_MAX}; a step is 1 to 4") for x in res
                if x["do"] == "change_regard" and not 0 < abs(x["by"]) <= REGARD_MAX]
    out += [("regard-range", f"line {ln['id']} asks regard at least {c['value']}, outside {REGARD_MIN} to "
             f"{REGARD_MAX}") for ln in fm.lines for c in ln["conditions"]
            if c["is"] == "regard_at_least" and not REGARD_MIN < c["value"] <= REGARD_MAX]
    return out


def _form_key(x: str) -> bool:
    """A load order's form key: `<hex id>:<plugin file>`."""
    k, _, plugin = x.partition(":")
    return bool(k) and plugin.lower().endswith((".esm", ".esp", ".esl")) and all(c in "0123456789abcdefABCDEF" for c in k)


def _gifts(fm: Form):
    """A spell, power or ability taught or taken is a spell of the load order by its form key, with the name the player
    sees in the form's `names` (the builder copies it under that name); a group turned against the player or back is a
    faction of the load order (one of ours has no people)."""
    out, names = [], fm.f.get("names", {})
    for where, res in _all_results(fm):
        for x in res:
            if x["do"] in ("teach_spell", "forget_spell"):
                if not _form_key(x["spell"]):
                    out.append(("spell", f"{where} {x['do']} {x['spell']}: a spell is named by its form key"))
                elif not names.get(x["spell"]):
                    out.append(("spell", f"{where} {x['do']} {x['spell']}: the form's names give it no name the "
                                "player sees"))
            if x["do"] in ("make_enemy", "make_peace", "join_faction") and re.fullmatch(r"(town|guard):[a-z0-9@-]+", x["faction"]):
                out.append(("not-placed", f"{where} {x['do']} {x['faction']}: not placed yet: the place has no people "
                            "of that group until it is drafted"))
            elif x["do"] in ("make_enemy", "make_peace") and not _form_key(x["faction"]):
                out.append(("enemy", f"{where} {x['do']} {x['faction']}: a group turned against the player is a "
                            "faction of the load order, by its form key"))
    return out


def _powers(fm: Form):
    """A perk given or taken is a perk of the load order by its form key, with the name the player sees in the form's
    `names`; a marker put on the map is a ref of kind marker; a bounty is set on a faction of the load order; a home is
    an interior cell of the load order by its form key."""
    out, names = [], fm.f.get("names", {})
    for where, res in _all_results(fm):
        for x in res:
            do = x["do"]
            if do in ("add_perk", "remove_perk"):
                if not _form_key(x["perk"]):
                    out.append(("perk", f"{where} {do} {x['perk']}: a perk is named by its form key"))
                elif not names.get(x["perk"]):
                    out.append(("perk", f"{where} {do} {x['perk']}: the form's names give it no name the player sees"))
            elif do == "mark_on_map" and fm.refs.get(x["ref"], {}).get("kind") != "marker":
                out.append(("map-marker", f"{where} {do} {x['ref']}: only a ref of kind marker is put on the map"))
            elif do == "set_bounty" and not _form_key(x["faction"]):
                out.append(("bounty", f"{where} {do} {x['faction']}: a bounty is set on a faction of the load order, "
                            "by its form key"))
            elif do == "open_recipe":
                words = [x["item"]] + [n["item"] for n in x["needs"]]
                if not 1 <= len(x["needs"]) <= 6:
                    out.append(("recipe", f"{where} {do} {x['item']}: a recipe needs 1 to 6 things, not {len(x['needs'])}"))
                if len({n["item"] for n in x["needs"]}) < len(x["needs"]):
                    out.append(("recipe", f"{where} {do} {x['item']}: one thing is named twice in its needs (give one count)"))
                out += [("recipe", f"{where} {do} {x['item']}: {w} is a {fm.refs[w]['kind']}, not an item")
                        for w in words if w in fm.refs and fm.refs[w]["kind"] != "thing"]
            elif do == "learn_ingredient" and x["item"] in fm.refs:
                out.append(("recipe", f"{where} {do}: {x['item']} is a ref of the form: an ingredient is a form key of the load order"))
            elif do == "own_room" and re.fullmatch(r"[a-z0-9@-]+:space:.+", x["cell"]):
                out.append(("not-placed", f"{where} {do} {x['cell']}: not placed yet: the place has no such room until "
                            "it is drafted"))
            elif do == "own_room" and not _form_key(x["cell"]):
                out.append(("room", f"{where} {do} {x['cell']}: a home is an interior cell of the load order, by its "
                            "form key"))
    return out


def _left(fm: Form):
    """Leaving a stage completes every objective shown at it: each stage the quest moves to from a stage an
    objective is shown at (by the stage's results, a line open there or a trigger whose prerequisite it is; an ending
    closes every objective) is one of its `completed_at`."""
    out = []
    for o in fm.f["objectives"]:
        for s in o["shown_at"]:
            if s not in fm.stages:
                continue
            nxt = set(_stage_sets(fm.stages[s]["results"])) | {t["sets"] for t in fm.triggers if t["prerequisite"] == s}
            nxt |= {n for ln in fm.open_lines(s) for n in _stage_sets(ln["results"])}

            for t in sorted(nxt):
                if t in fm.stages and fm.stages[t]["ending"] == "none" and t not in o["completed_at"] and \
                        t not in o["shown_at"]:
                    out.append(("objective-left", f"objective {o['number']} shown at {s} stays shown when the quest "
                                f"moves to {t}: add {t} to its completed_at"))
    return out


def _all_results(fm: Form):
    yield from ((f"stage {s['number']}", s["results"]) for s in fm.f["stages"])
    yield from ((f"line {ln['id']}", ln["results"]) for ln in fm.lines)
    for r in fm.f["refs"]:
        yield from ((f"ref {r['id']} errand", e["then"]) for e in r.get("errands") or [])
        yield from ((f"ref {r['id']} use", u["results"]) for u in r.get("uses") or [])


def _hand_in(fm: Form):
    """A line that takes a thing from the player is gated on holding it, and is open from the stage at which any take
    trigger for that thing becomes open until the stage it sets: holding it early still lets the player hand it in,
    so the take trigger only ever moves an in-between stage."""
    out = []
    taken_bases = defaultdict(list)
    for t in fm.triggers:
        if t["kind"] == "take" and fm.refs[t["ref"]]["placement"].get("base", {}).get("kind") in ("item", "template_item"):
            taken_bases[fm.item_of(t["ref"])].append(t)
    for ln in fm.lines:
        for r in ln["results"]:
            if r["do"] != "take_item":
                continue
            if not any(c["is"] == "item_count_at_least" and not c.get("not") and c["item"] == r["item"]
                       and c["count"] >= r["count"]
                       for c in ln["conditions"]):
                out.append(("hand-in", f"line {ln['id']} takes {r['item']} and is not gated on the player holding it"))
            for t in taken_bases.get(r["item"], []):
                if not (ln["first_stage"] <= t["prerequisite"] and t["sets"] <= ln["last_stage"]):
                    out.append(("hand-in", f"line {ln['id']} takes {r['item']} and is not open from stage "
                                f"{t['prerequisite']} (where trigger {t['id']} opens) to stage {t['sets']}"))
    return out


def _unique(fm: Form):
    out = []
    for what, ids in (("stage", [s["number"] for s in fm.f["stages"]]),
                      ("objective", [o["number"] for o in fm.f["objectives"]]),
                      ("ref", [r["id"] for r in fm.f["refs"]]),
                      ("line", [ln["id"] for ln in fm.lines]),
                      ("trigger", [t["id"] for t in fm.triggers]),
                      ("who-must-live", [m["ref"] for m in fm.f["must_live"]])):
        seen = set()
        for i in ids:
            if i in seen:
                out.append(("unique-ids", f"{what} {i} appears twice"))
            seen.add(i)
    return out


def _placement(fm: Form):
    out = []
    for r in fm.f["refs"]:
        p = r["placement"]
        if "existing" in p:
            # a place's own ref is `<place>:<its formids.json key>`; one the place has no id for reaches the form as
            # written, and the seed alone refused it, an hour into a run (2026-12-25, quest 7's hull door)
            # (a sketch's own word for a thing, `sketch:<id>`, stands for one no place is built for yet)
            if not re.fullmatch(r"[0-9A-Fa-f]{6}:[^:]+\.es[mpl]|sketch:.+", str(p["existing"])):
                out.append(("placement", f"ref {r['id']}: {p['existing']} is no form key and no ref its place has: a carried door "
                                         "is `<place>:door:<building>`, a door that is a row of the place's refs `<place>:ref:<its id>`"))
            continue
        # a new door ref has no pair: an auto-load door with no teleport (MN05, #126); the proving ground's stations
        # stand their own test pieces (station 36's locked trapdoor opens onto nothing by design)
        if r["kind"] == "door" and (p.get("anchor") or {}).get("place") != "proving-ground":
            out.append(("door-new", f"ref {r['id']}: a quest never places a door ({(p.get('base') or {}).get('id')} at "
                                    f"{(p.get('anchor') or {}).get('place')}): point it at the place's own door by its "
                                    "formKey (<place>:door:<key>)"))
            continue
        box, holder = p.get("container"), p.get("carried_by")
        if ("anchor" in p) + bool(box) + bool(holder) != 1:
            out.append(("placement", f"ref {r['id']}: a new placement has an anchor, a container or a carrier, exactly one"))
        if box and (r["kind"] != "thing" or fm.refs.get(box, {}).get("kind") != "thing"):
            out.append(("placement", f"ref {r['id']}: only a thing sits in a container, and the container is a thing"))
        if holder and (r["kind"] != "thing" or p["base"]["kind"] not in ("item", "template_item")
                       or fm.refs.get(holder, {}).get("kind") != "person"):
            out.append(("placement", f"ref {r['id']}: only an item thing is carried, and the carrier is a person"))
        if p["base"]["kind"] == "template_item" and (r["kind"] != "thing" or not r.get("name")):
            out.append(("placement", f"ref {r['id']}: a new item of ours is a thing with its own name"))
        if "level" in r and (r["kind"] != "person" or p["base"]["kind"] != "template_person"):
            out.append(("placement", f"ref {r['id']}: a fixed level is a new person's or creature's"))
        if "count" in r and (r["kind"] != "thing" or p["base"]["kind"] != "item" or "anchor" not in p):
            out.append(("placement", f"ref {r['id']}: a count is on a stock item placed by an anchor"))
        if "place" in (p.get("anchor") or {}) and "at" not in r:
            out.append(("not-placed", f"ref {r['id']}: not placed yet: set its spot at {p['anchor']['place']} in "
                                      "the place studio's Quests layer"))
    return out


def _moves_about(fm: Form):
    """A person's day and errands, a thing worked again and again, the player moved, and a line said at one spot
    (blocks.md, "Designed, not built"): spots are markers; the player and a person are moved behind a fade; an errand's end
    and a thing's use set no stage, since each may come again; an errand ends by clearing the number that it runs on."""
    out, marker = [], lambda r: (fm.refs.get(r) or {}).get("kind") == "marker"
    for ln in fm.lines:
        out += [("moves-about", f"line {ln['id']}: speaker_at names {c['ref']}, which is not a marker") for c in ln["conditions"]
                if c["is"] == "speaker_at" and not marker(c["ref"])]
    for where, res in _all_results(fm):
        black = False
        for x in res:
            if x["do"] == "fade":
                black = x["to"] == "black"
            elif x["do"] in ("move_player", "move_to"):
                if not marker(x["to"]):
                    out.append(("moves-about", f"{where} moves to {x['to']}, which is not a marker"))
                if not black and (where.startswith("line ") or " use" in where):
                    out.append(("moves-about", f"{where} {x['do']}: nobody is moved in sight: fade to black first"))
    for r in fm.f["refs"]:
        for x in (r.get("day") or []) + (r.get("errands") or []):
            if r["kind"] != "person" or not marker(x["at"]):
                out.append(("moves-about", f"ref {r['id']}: a day and an errand are a person's, each at a marker ({x['at']})"))
        for e in r.get("errands") or []:
            if {"do": "set_number", "number": e["while"], "value": 0} not in e["then"]:
                out.append(("moves-about", f"ref {r['id']}: the errand on {e['while']} doesn't clear it as it ends"))
        if r.get("uses") and r["kind"] != "thing":
            out.append(("moves-about", f"ref {r['id']}: uses are a thing's"))
        for res in [e["then"] for e in r.get("errands") or []] + [u["results"] for u in r.get("uses") or []]:
            if _stage_sets(res):
                out.append(("moves-about", f"ref {r['id']}: an errand's end or a use sets a stage, and each may come again"))
    return out


def _not_built(fm: Form):
    words = [c["is"] for ln in fm.lines for c in ln["conditions"]] + [x["do"] for _, res in _all_results(fm) for x in res]
    words += [k for r in fm.f["refs"] for k in ("errands", "uses") if r.get(k)]
    words += ["counted" for t in fm.f["triggers"] if t["kind"] == "arrive" and "number" in t]
    words += ["if_number" for _, res in _all_results(fm) for x in res if "if_number" in x]
    return [("block-owed", f"{NOT_BUILT[w]} ({w}) is designed and not built (docs/design/blocks.md)")
            for w in sorted(set(words) & set(NOT_BUILT))]


def _lock_owner_contents(fm: Form):
    """A lock is on a door or a thing (a container), its key an item; an owner is on a thing and is a person of the
    form or a faction; contents are on a new container (an existing base placed by an anchor), each an item."""
    out = []

    def item_ref(rid, what, rule, word):
        if rid in fm.refs and fm.refs[rid]["kind"] != "thing":
            out.append((rule, f"ref {what}: {word} {rid} is a {fm.refs[rid]['kind']}, not an item"))
    for r in fm.f["refs"]:
        rid = r["id"]
        if "lock" in r:
            if r["kind"] not in ("door", "thing"):
                out.append(("lock", f"ref {rid}: only a door or a thing (a container) is locked"))
            if "key" in r["lock"]:
                item_ref(r["lock"]["key"], rid, "lock", "its key")
        if "owner" in r:
            if r["kind"] != "thing":
                out.append(("owner", f"ref {rid}: only a thing has an owner"))
            if r["owner"] in fm.refs and fm.refs[r["owner"]]["kind"] != "person":
                out.append(("owner", f"ref {rid}: its owner {r['owner']} is a {fm.refs[r['owner']]['kind']}, not a person or a faction"))
        if "contents" in r:
            p = r["placement"]
            if r["kind"] != "thing" or "anchor" not in p or p["base"]["kind"] != "existing_base":
                out.append(("contents", f"ref {rid}: contents are set on a new container: a thing of an existing base placed by an anchor"))
            out += [("contents", f"ref {rid}: content {c['item']} is a ref of the form: name an item by its own id")
                    for c in r["contents"] if c["item"] in fm.refs]
    for where, res in _all_results(fm):
        for x in res:
            if x["do"] == "give_ownership" and x["ref"] in fm.refs:
                r = fm.refs[x["ref"]]
                # a thing with an owner: the form's, or an existing reference's own (a place's, read by the builder)
                if r["kind"] != "thing" or ("owner" not in r and "existing" not in r["placement"]):
                    out.append(("owner", f"{where} gives the player {x['ref']}, which is not a thing with an owner"))
    return out


def shown_text(fm: Form):
    """Every string of the form the player reads in game, with where it is: the quest's name, each stage's journal,
    each objective, each line's prompt and words, each ref's name and each message a result shows."""
    yield "the quest's name", fm.f["quest"].get("name")
    for n, s in sorted(fm.stages.items()):
        yield f"stage {n}'s journal", s.get("journal")
    for o in fm.f.get("objectives", []):
        yield f"objective {o['number']}", o.get("text")
    for ln in fm.lines:
        yield f"line {ln['id']}'s prompt", ln.get("prompt")
        yield f"line {ln['id']}", ln.get("text")
    for rid, r in fm.refs.items():
        yield f"ref {rid}'s name", r.get("name")
    for where, res in _all_results(fm):
        for x in res:
            if x["do"] == "show_message":
                yield f"{where}'s message", x.get("text")


def _ascii(fm: Form):
    """Text the player reads is plain ASCII: the plugin's strings are Windows-1252 and the game's fonts draw the
    typographer's marks (dashes, curly quotes, the ellipsis) as a box or nothing; write -, ' , " and ... instead."""
    out = []
    for where, text in shown_text(fm):
        bad = sorted({ch for ch in (text or "") if ord(ch) > 126})
        if bad:
            out.append(("text-ascii", f"{where} holds {' '.join(f'U+{ord(c):04X}' for c in bad)}: write plain ASCII "
                                      f"(-, ', \", ...)"))
    return out


def _journal(fm: Form):
    out = []
    for n, s in sorted(fm.stages.items()):
        if s["shown"] and not (s["journal"] or "").strip():
            out.append(("journal-text", f"stage {n} shows in the journal and has no journal text"))
        if s["ending"] != "none" and not s["shown"]:
            out.append(("journal-text", f"stage {n} ends the quest and does not show in the journal"))
    return out


def _actor_dialogue(fm: Form):
    """A quest the Actor Dialogue event starts (a town scene): its two speakers are people the form names, its spot
    a marker of the form, its hours a window, and its start stage plays the one scene its speakers say."""
    st = fm.f["quest"]["start"]
    if st["by"] != "actor_dialogue":
        return []
    out = []
    a, b = st["speakers"]
    for r in (a, b):
        ref = fm.refs.get(r)
        if not ref or ref["kind"] != "person" or ref["placement"].get("container") or ref["placement"].get("carried_by"):
            out.append(("actor-dialogue", f"speaker {r} is not a placed person of the form"))
    if a == b:
        out.append(("actor-dialogue", "the two speakers are one person"))
    if (fm.refs.get(st["spot"]) or {}).get("kind") != "marker":
        out.append(("actor-dialogue", f"spot {st['spot']} is not a marker of the form"))
    h = st["hours"]
    if len(h) % 2:
        out.append(("actor-dialogue", f"hours {h} are not runs [from, to, from, to ...]"))
    elif len(h) == 2 and h[0] % 24 == h[1] % 24 and h != [0, 24]:
        out.append(("actor-dialogue", f"hours {h} are no window"))
    elif len(h) > 2 and any(h[i] >= h[i + 1] for i in range(len(h) - 1)):
        out.append(("actor-dialogue", f"hours {h}: several runs are in order within one day"))
    plays = [r["scene"] for r in fm.stages.get(st["stage"], {}).get("results", []) if r["do"] == "play_scene"]
    if len(plays) != 1:
        out.append(("actor-dialogue", "the start stage plays no scene, or more than one"))
    else:
        said = {ln["speaker"] for ln in fm.lines if ln.get("scene") == plays[0]}
        if not {a, b} <= said or len(said) > 3:   # a hall's hearing may have the elder who decides as its third
            out.append(("actor-dialogue", f"scene {plays[0]} is not said by the two speakers"))
    others = [r for s in fm.f["stages"] for r in s["results"] if r["do"] == "play_scene"]
    others += [r for ln in fm.lines for r in ln["results"] if r["do"] == "play_scene"]
    if len(others) != 1:
        out.append(("actor-dialogue", "a scene of an actor-dialogue quest is played only by its start stage"))
    return out


def _graph(fm: Form):
    out = []
    by_scene = fm.f["quest"]["start"]["by"] == "actor_dialogue"     # its scene stops the quest as it ends
    # an overheard scene's quest (every stage hidden, no objective) rests at its last stage once heard: never a journal
    rests = not fm.f.get("objectives") and not any(s["shown"] for s in fm.f["stages"])
    # a quest of which only the start is written rests at its last stage until the place it waits for is built
    waits = fm.f["quest"].get("waits_for_place")
    if waits and (Path(__file__).resolve().parents[2] / "newworld/places" / waits / "formids.json").exists():
        out.append(("way-out", f"the quest waits for {waits}, which is built now: write its way on from stage {max(fm.numbers)} "
                               "and take `waitsForPlace` out of its record"))
    rests = rests or bool(waits)
    for n in fm.numbers:
        if fm.stages[n]["ending"] == "none" and not fm.edges(n) and not by_scene and not (rests and n == max(fm.numbers)):
            out.append(("way-out", f"stage {n} is not an ending and nothing moves the quest on from it"))
    start = fm.f["quest"]["start"]["stage"]
    seen, todo = {start}, [start]
    while todo:
        n = todo.pop()
        nxt = set(fm.edges(n))
        if fm.stages[n]["ending"] == "none":
            nxt |= {m["fail_stage"] for m in fm.f["must_live"]}
        for m in nxt - seen:
            seen.add(m)
            todo.append(m)
    out += [("reachable", f"stage {n} cannot be reached from the start (stage {start})")
            for n in fm.numbers if n not in seen]
    return out


def _objectives(fm: Form):
    out = []
    for n in fm.numbers:
        s = fm.stages[n]
        if not s["shown"] or s["ending"] != "none":
            continue
        objs = fm.active_objectives(n)
        if not objs:
            out.append(("objective-target-on", f"stage {n} shows in the journal and has no objective active at it"))
        for o in objs:
            for t in o["targets"]:
                # on by another quest's switch: every way into the stage is this person's own line, so they are there
                if fm.on_at(t, n) or {(k, r) for k, r in fm.causes(n)} == {("line", t)}:
                    continue
                if fm.start_on is None:
                    out.append(("objective-target-on", f"stage {n}: objective {o['number']}'s target {t} is not on "
                                "by this form's own switches, and the stage that starts the quest is not among the "
                                "forms checked: check it with that quest's form"))
                else:
                    out.append(("objective-target-on", f"stage {n}: objective {o['number']}'s target {t} is not "
                                "switched on there (enabled, switched on by a stage at or before it, or by the stage "
                                "that starts the quest)"))
    return out


def _ahead(fm: Form, tr, n) -> bool:
    """A thing had before the quest asks for it: at a later stage an objective targets it and the same act there sets the
    same stage. The earlier stage neither asks for it nor marks it, since a marker would show what no one has told."""
    return any(m > n and any(tr["ref"] in o["targets"] for o in fm.active_objectives(m))
               and any(x["kind"] == tr["kind"] and x.get("ref") == tr["ref"] and x["sets"] == tr["sets"]
                       for x in fm.open_triggers(m)) for m in fm.numbers)


def _told_ahead(fm: Form, ln, n) -> bool:
    """A person met before the quest sends the player to them: at a later stage an objective targets the person and the
    same act of theirs sets the same stage. The earlier stage does not mark them, as `_ahead` has it for a thing."""
    sets = set(_stage_sets(ln["results"]))
    return any(m > n and any(ln["speaker"] in o["targets"] for o in fm.active_objectives(m))
               and any(x["speaker"] == ln["speaker"] and set(_stage_sets(x["results"])) == sets
                       for x in fm.open_lines(m)) for m in fm.numbers)


def _one_of_several(fm: Form, ln, n) -> bool:
    """One of several people who can each tell the player the same step (asking round a town): the objective marks one of
    them, and the rest move the quest the same way. So does a line that waits for the player to have been somewhere before
    they were sent (a counted arrival), or to have read something there (a counted reading)."""
    counted = {t["number"] for t in fm.f["triggers"] if t["kind"] == "arrive" and "number" in t}
    counted |= {x["number"] for r in fm.f["refs"] if r["kind"] == "thing" for u in r.get("uses") or [] for x in u["results"] if x["do"] == "add_number"}
    if any(c["is"] == "number_compare" and c["number"] in counted and c["op"] in ("=", ">=") and c["value"] >= 1 for c in ln["conditions"]):
        return True             # the player has been there already and tells it out of its order: no objective could ask for it
    return any(x["speaker"] != ln["speaker"] and set(_stage_sets(x["results"])) == set(_stage_sets(ln["results"]))
               and any(x["speaker"] in o["targets"] for o in fm.active_objectives(n)) for x in fm.open_lines(n))


def _asked(fm: Form):
    out = []

    def asking(n):
        s = fm.stages.get(n)
        return s is not None and s["shown"] and s["ending"] == "none"

    def targeted(ref, n):
        return any(ref in o["targets"] for o in fm.active_objectives(n))
    for t in fm.triggers:
        if t["kind"] in ("take", "use", "open") and asking(t["prerequisite"]) \
                and not targeted(t["ref"], t["prerequisite"]) and not _ahead(fm, t, t["prerequisite"]):
            out.append(("asked-is-target", f"trigger {t['id']}: {t['ref']} is to be {'taken' if t['kind'] == 'take' else 'used'} at stage "
                        f"{t['prerequisite']} and no objective active there targets it"))
    for ln in fm.lines:
        if not _stage_sets(ln["results"]):
            continue
        for n in fm.numbers:
            if fm.opens(ln, n) and asking(n) and not targeted(ln["speaker"], n) \
                    and not _told_ahead(fm, ln, n) and not _one_of_several(fm, ln, n):
                out.append(("asked-is-target", f"line {ln['id']} moves the quest at stage {n} and no objective "
                            f"active there targets its speaker {ln['speaker']}"))
    return out


def _windows(fm: Form):
    out = []
    for ln in fm.lines:
        if ln["first_stage"] > ln["last_stage"]:
            out.append(("line-window", f"line {ln['id']}: first stage {ln['first_stage']} is after its last"))
        elif fm.first_end is not None and ln["first_stage"] < fm.first_end <= ln["last_stage"]:
            out.append(("line-window", f"line {ln['id']} is offered before the first ending ({fm.first_end}) "
                        f"and stays open to stage {ln['last_stage']}"))
    return out


def _away_one(fm: Form, cause, ref, where):
    a, b = fm.position(cause), fm.position(ref)
    if a is None or b is None:
        who = cause if a is None else ref
        return [("away", f"{where} switches {ref}: {who} has no position, so it cannot be shown away from the player")]
    if a["interior"] or b["interior"]:
        if a["cell"] == b["cell"]:
            return [("away", f"{where} switches {ref} in the same cell as {cause}, where the player is")]
        return []
    # two exterior refs: by distance, never by cell (an exterior ref's cell may be its worldspace, which every
    # exterior ref shares; within one grid cell the distance is under AWAY_UNITS all the same)
    d = math.dist((a["x"], a["y"], a["z"]), (b["x"], b["y"], b["z"]))
    if d < AWAY_UNITS:
        return [("away", f"{where} switches {ref} {d:.0f} units from {cause} outdoors (away is {AWAY_UNITS:.0f} "
                 "or more)")]
    return []


def _sought(fm: Form):
    """A new person of ours whom a shown objective sends the player to talk with keeps her post at any hour while the
    objective is shown (`waits` over its stages), as Bethesda's quest-givers do (TG01's Brynjolf, MG02's Tolfdir): a new
    person at a place has no routine the player can be told, only a sandbox round her spot (MN05's Keel-Raa, #128 item
    75); the proving ground's keepers stand on a test ground walked straight after they are placed, and the retired
    Black Marsh & Valenwood version's places (`bmv.`) are never worked on (CLAUDE.md, Goal); a sketch's places
    (`sketch:`) are words, with no post to wait at until the quest is written on a place."""
    out = []
    for o in fm.f["objectives"]:
        live = [n for n in o["shown_at"] if n not in o["completed_at"]]
        for t in o.get("targets") or []:
            r = fm.refs.get(t)
            if (not r or r["kind"] != "person" or "existing" in r["placement"] or r.get("held") or r.get("hostile")
                    or (place := (r["placement"].get("anchor") or {}).get("place")) in (None, "proving-ground")
                    or str(place).startswith(("bmv.", "sketch:"))
                    or r.get("day")         # she keeps a day that the player is told: where she is, and when
                    or not any(ln["speaker"] == t and ln["first_stage"] <= n <= ln["last_stage"]
                               for ln in fm.lines for n in live)):
                continue
            w = r.get("waits")
            if not w or not all(w["from"] <= n <= w["to"] for n in live):
                out.append(("sought-waits", f"objective {o.get('number')} sends the player to {t} at stages "
                            f"{live}: a new person of ours waits at her post over them (`waits: {{from, to, at}}`)"))
    return out


def _limits(fm: Form):
    out = []
    n = built_rows(fm)
    if n > MAX_STAGE_RESULTS:
        out.append(("result-limits", f"the stages hold {n} rows once built, over {MAX_STAGE_RESULTS}"))

    out += [("result-limits", f"line {ln['id']} holds {len(ln['results'])} results, over {MAX_LINE_RESULTS}")
            for ln in fm.lines if len(ln["results"]) > MAX_LINE_RESULTS]
    return out


def _switch_results(results):
    """The switches the player could see happen: a switch between a fade to black and the fade back is behind the
    black, so it is not one of them."""
    out, black = [], False
    for r in results:
        if r["do"] == "fade":
            black = r["to"] == "black"
        elif r["do"] in ("switch_on", "switch_off") and not black:
            out.append(r)
    return out


def _away(fm: Form):
    out = []
    for ln in fm.lines:
        for r in _switch_results(ln["results"]):
            out += _away_one(fm, ln["speaker"], r["ref"], f"line {ln['id']}")
    for n in fm.numbers:
        for r in _switch_results(fm.stages[n]["results"]):
            for kind, c in fm.causes(n):
                if kind in ("line", "take", "use", "open"):
                    out += _away_one(fm, c, r["ref"], f"stage {n}")
    return out


def _switch_cause(fm: Form):
    out = []
    for n in fm.numbers:
        if not _switch_results(fm.stages[n]["results"]):
            continue
        for kind, c in sorted(set(fm.causes(n)), key=str):
            # a timer's end switches the attackers of a defence on wherever the player waits out the hour: the block's
            # own moment (blocks.md "A defence with an hour to prepare")
            # a sequence is struck by the player's own hand, on the thing itself (a chime door), as a use is
            # the player's arrival in a zone switches an enemy on where the player stands, as Bethesda's ambush trigger
            # enables its attackers when the player walks in
            if kind not in ("line", "take", "use", "open", "timer", "arrive", "sequence"):
                what = {"death": f"the death of {c}", "quest_stage": "another quest's stage",
                        "start": "the quest's start", "stage": "another stage's results"}[kind]
                out.append(("switch-cause", f"stage {n} switches a reference and can be set by {what}, where the "
                            "player could be anywhere: switch only on a line, a take, a use or the player's arrival"))
    return out


def _completes(fm: Form):
    out = []
    for o in fm.f["objectives"]:
        for s in o["shown_at"]:
            for t in o["completed_at"]:
                for ln in fm.open_lines(s):
                    concerns = {ln["speaker"]} | {x["item"] for x in ln["conditions"] + ln["results"] if "item" in x}
                    if t in _stage_sets(ln["results"]) and not concerns & set(o["targets"]) \
                            and not _told_ahead(fm, ln, s) and not _one_of_several(fm, ln, s):
                        out.append(("completes-on-target", f"objective {o['number']} is completed by line "
                                    f"{ln['id']}, whose speaker {ln['speaker']} is not one of its targets"))
                for tr in fm.open_triggers(s):
                    if tr["sets"] == t and tr["kind"] in ("take", "use", "open") and tr.get("ref") not in o["targets"] \
                            and not _ahead(fm, tr, s):
                        out.append(("completes-on-target", f"objective {o['number']} is completed by trigger "
                                    f"{tr['id']}, which concerns none of its targets"))
    return out


def _death_hostile(fm: Form):
    lives = {m["ref"] for m in fm.f["must_live"]}
    lives |= {r["ref"] for st in fm.f["stages"] for r in st["results"] if r["do"] == "kill"}   # the quest kills them
    return [("death-hostile", f"trigger {t['id']}: {t['ref']} is neither hostile nor a who-must-live person, and "
             "the kill is not marked the player's choice")
            for t in fm.triggers if t["kind"] == "death" and not fm.refs[t["ref"]].get("hostile")
            and t["ref"] not in lives and not t.get("choice")]


def _must_live(fm: Form):
    out = [("must-live-fails", f"who-must-live {m['ref']}: stage {m['fail_stage']} is not a failed ending")
           for m in fm.f["must_live"] if fm.stages[m["fail_stage"]]["ending"] != "failed"]
    first = min((n for n, s in fm.stages.items() if s["shown"] and s["ending"] == "none"), default=None)
    for m in fm.f["must_live"]:
        lo = m.get("from", fm.f["quest"]["start"]["stage"])
        if "to" in m and lo > m["to"]:
            out.append(("must-live-window", f"who-must-live {m['ref']}: from {lo} is after to {m['to']}"))
        if first is not None and lo < first:
            out.append(("must-live-window", f"who-must-live {m['ref']} holds from stage {lo}, before the quest's "
                        f"first shown stage {first}: a death there would fail a quest the player has not begun"))
    if fm.f["quest"]["kind"] == "minor":
        out += [("main-message", f"who-must-live {m['ref']}: a minor quest's death shows no message; it only fails "
                 "the quest") for m in fm.f["must_live"] if m["main_message"]]
    return out


def _speaks_first(fm: Form):
    """A person who speaks first leads: their line is the Blocking branch's start topic alone, never copied as a topic
    the player starts or as a greeting (Skyrim's force-greets have no such copy); the player's choices answer it."""
    out = []
    for ln in fm.lines:
        if ln["kind"] != "speaks_first":
            continue
        if any(m["kind"] in ("topic", "greeting") and m["speaker"] == ln["speaker"] and m["text"] == ln["text"]
               and ln["first_stage"] <= m["last_stage"] and m["first_stage"] <= ln["last_stage"] for m in fm.lines):
            out.append(("speaks-first-leads", f"line {ln['id']} speaks first and is copied as a line the player "
                        "starts: the person leads; drop the copy and let the player's choices answer the line"))
        # it leads into what follows: the dialogue stays open only on what its response links to (Bethesda's openings
        # link into the branch where the talk goes on); a line with nothing to follow is said in passing, as a
        # force-greet whose response links nowhere ends the dialogue, and only a line marked `passing` may be that
        if not ln["answers"] and not ln.get("passing"):
            out.append(("speaks-first-leads", f"line {ln['id']} speaks first and links to nothing, so it is said in "
                        "passing and the menu never opens: give it answers (the exchange's next topics), or mark it "
                        "`passing` (a threat before a fight)"))
        if ln["answers"] and any(r.get("do") == "set_stage" for r in ln["results"]):
            out.append(("speaks-first-leads", f"line {ln['id']} speaks first and moves the stage itself: its answers "
                        "move the stage, never the opening (Bethesda's openings set no stage; the reply does)"))
    return out


ZONE_HALF, TALK_REACH = 600, 200   # the builder's arrival box (half its side) and how far a talking player stands


def arrival_inside(f: dict) -> list[str]:
    """An arrival the player must walk into after a line: the box (the builder's, 1,200 units square) must not hold the
    speaker of the line that opens it, or the player talking there is already inside when it opens and never enters."""
    out = []
    at = {r["id"]: r.get("at") for r in f["refs"]}
    for t in f.get("triggers", []):
        z = at.get(t.get("ref")) if t["kind"] == "arrive" and t.get("prerequisite", 0) > 0 else None
        if not z or z.get("interior"):
            continue
        for ln in f["lines"]:
            if not any(r.get("do") == "set_stage" and r.get("stage") == t["prerequisite"] for r in ln["results"]):
                continue
            sp = at.get(ln["speaker"])
            if sp and not sp.get("interior") and abs(sp["x"] - z["x"]) < ZONE_HALF + TALK_REACH \
                    and abs(sp["y"] - z["y"]) < ZONE_HALF + TALK_REACH:
                out.append(f"{ln['speaker']} opens the arrival {t['ref']} standing inside its box (or within "
                           f"{TALK_REACH} of it): a player talking there never enters it; move the box across his way")
    return out


def _leads(fm: Form):
    """A line marked `leads` opens an exchange the person starts (one who sent for the player, stops him or has him
    brought before them): its speaker must have a speaks-first line or a greeting open at its first stage, or he waits
    silently for the player to begin."""
    out = []
    for ln in fm.lines:
        if not ln.get("leads"):
            continue
        s = ln["first_stage"]
        if not any(m["speaker"] == ln["speaker"] and m["kind"] in ("speaks_first", "greeting")
                   and m["first_stage"] <= s <= m["last_stage"] for m in fm.lines):
            out.append(("leads", f"line {ln['id']} leads at stage {s}, but {ln['speaker']} has no speaks-first line or "
                        "greeting open there: give him one, which this line answers"))
    return out


def _item_ids(fm: Form):
    """One id for one thing: a condition, a result, an if_held or a lock's key names a unique thing by its ref id and a
    stock item by its base, never a unique thing's base (it would count every item of that base) nor a stock thing's
    ref."""
    out = []
    unique_base = {}
    for r in fm.f["refs"]:
        b = r["placement"].get("base", {})
        if r["kind"] == "thing" and b.get("kind") in ("item", "template_item") and fm.item_of(r["id"]) == r["id"] \
                and b["id"] != r["id"]:
            unique_base[b["id"]] = r["id"]

    def one(where, item):
        if item in fm.refs:
            r = fm.refs[item]
            if r["kind"] != "thing" or r["placement"].get("base", {}).get("kind") not in ("item", "template_item"):
                out.append(("item-id", f"{where} names {item}, which is no item thing"))
            elif fm.item_of(item) != item:
                out.append(("item-id", f"{where} names the stock thing {item}: name its item {fm.item_of(item)}"))
        elif item in unique_base:
            out.append(("item-id", f"{where} names {item}, the base of the quest thing {unique_base[item]}: name the "
                        "thing"))
    for where, res in _all_results(fm):
        for x in res:
            for k in ("item", "if_held"):
                if k in x:
                    one(where, x[k])
    for ln in fm.lines:
        for c in ln["conditions"]:
            if "item" in c:
                one(f"line {ln['id']}", c["item"])
    for r in fm.f["refs"]:
        if r.get("lock", {}).get("key"):
            one(f"ref {r['id']} lock", r["lock"]["key"])
    return out


def _held_take(fm: Form):
    """A take trigger moves the quest only when the thing is taken while it is open; a thing already held as its
    prerequisite stage begins moves it by that stage's own result: set_stage to the trigger's stage if_held the item."""
    out = []
    for t in fm.triggers:
        if t["kind"] != "take":
            continue
        item = fm.item_of(t["ref"])
        want = {"do": "set_stage", "stage": t["sets"], "if_held": item}
        if want not in fm.stages[t["prerequisite"]]["results"]:
            out.append(("held-take", f"trigger {t['id']}: stage {t['prerequisite']} does not set stage {t['sets']} "
                        f"as it begins when {item} is already held"))
    return out


def follows(form: dict) -> set[str]:
    """The other quests whose stages a form reads: its start, its triggers and its lines' conditions."""
    q, st = form["quest"]["id"], form["quest"]["start"]
    got = {st["quest"]} if st["by"] == "quest_stage" else set()
    got |= {t["quest"] for t in form["triggers"] if t["kind"] == "quest_stage"}
    got |= {c["quest"] for ln in form["lines"] for c in ln["conditions"] if c["is"].startswith("stage_")}
    return got - {q}


def check_set(forms: list[dict]) -> list[tuple[str, str]]:
    """The rules over forms played together. `set-start`: a quest not running from a new game is started one way
    only: by its `quest_stage` start (no form's result starts it as well), or by `start_quest` results that all set
    its start stage and can only fire once in a play (all on one stage, or each on an ending of one quest); a quest
    running from a new game is started by nothing else. `set-stages`: every other quest's stage a form names (its
    start, a trigger, a condition, a start_quest result) is a stage of a form of the set."""
    out = []
    by_id = {f["quest"]["id"]: f for f in forms}
    stages = {q: {s["number"]: s for s in f["stages"]} for q, f in by_id.items()}
    starters = defaultdict(list)          # quest -> [(from quest, where, stage set, the source stage or None)]
    for f in forms:
        q = f["quest"]["id"]
        for s in f["stages"]:
            for r in s["results"]:
                if r["do"] == "start_quest":
                    starters[r["quest"]].append((q, f"stage {s['number']}", r["stage"], s["number"]))
        for ln in f["lines"]:
            for r in ln["results"]:
                if r["do"] == "start_quest":
                    starters[r["quest"]].append((q, f"line {ln['id']}", r["stage"], None))

    def named(q, where, other, n):
        if other not in by_id:
            out.append(("set-stages", f"{q}: {where} names {other}, which is not in the set"))
        elif n not in stages[other]:
            out.append(("set-stages", f"{q}: {where} names stage {n} of {other}, which it does not have"))
    for q, f in sorted(by_id.items()):
        st = f["quest"]["start"]
        got = starters.get(q, [])
        if st["by"] == "quest_stage":
            named(q, "its start", st["quest"], st["quest_stage"])
        for frm, where, n, _src in got:
            if n != st["stage"]:
                out.append(("set-start", f"{q}: {frm} {where} starts it at stage {n}, not its start stage "
                            f"{st['stage']}"))
        if st["by"] in ("game", "quest_stage") and got:
            how = "a new game" if st["by"] == "game" else f"{st['quest']}'s stage {st['quest_stage']}"
            out += [("set-start", f"{q}: started by {how} and also by {frm} {where}") for frm, where, _, _ in got]
        if st["by"] == "start_quest":
            if not got:
                out.append(("set-start", f"{q}: started by a start_quest result and no form of the set has one"))
            else:
                srcs = {(frm, src) for frm, _, _, src in got}
                quests = {frm for frm, _ in srcs}
                once = len(srcs) == 1 or (len(quests) == 1 and all(
                    src is not None and stages[frm][src]["ending"] != "none" for frm, src in srcs))
                if not once:
                    out.append(("set-start", f"{q}: started by {len(got)} results that can fire in one play: "
                                + ", ".join(f"{frm} {where}" for frm, where, _, _ in got)))
        for t in f["triggers"]:
            if t["kind"] == "quest_stage":
                named(q, f"trigger {t['id']}", t["quest"], t["quest_stage"])
        for ln in f["lines"]:
            for c in ln["conditions"]:
                if c["is"].startswith("stage_") and c["quest"] != q:
                    named(q, f"line {ln['id']}", c["quest"], c["stage"])
    extra = added_rows(forms)
    for q, f in sorted(by_id.items()):
        n = built_rows(Form(f)) + extra.get(q, 0)
        if extra.get(q) and n > MAX_STAGE_RESULTS:
            out.append(("result-limits", f"{q}: its stages hold {n} rows once built with the rows other forms add, "
                        f"over {MAX_STAGE_RESULTS}"))
    for target, got in sorted(starters.items()):
        for frm, where, n, _ in got:
            named(frm, where, target, n)
    out += same_thing(forms)
    return out


def same_thing(forms: list[dict]) -> list[tuple[str, str]]:
    """`same-thing`: a spell or item a step asks for (a cast trigger's effect, an item count condition) is the very
    form the player is given in the set (a teach, a learnt power, a give), never another form of the same name: the
    player holds the copy he was given, and a step asking for the other never passes."""
    given: dict[str, set[str]] = defaultdict(set)     # a name -> the ids given under it
    named_as: dict[str, str] = {}

    def name(f, i):
        return (f.get("names") or {}).get(i) or next((r.get("name") for r in f["refs"] if r["id"] == i), None)
    for f in forms:
        rows = [r for s in f["stages"] for r in s["results"]] + [r for ln in f["lines"] for r in ln["results"]]
        for r in rows:
            i = r.get("spell") if r.get("do") in ("teach_spell", "learn_power") else r.get("item") if r.get("do") == "give_item" else None
            if i and (n := name(f, i)):
                given[n.lower()].add(i)
                named_as[i] = n
    out = []
    for f in forms:
        q = f["quest"]["id"]
        asked = [(f"trigger {t['id']}", t.get("effect")) for t in f["triggers"] if t.get("kind") == "cast"]
        asked += [(f"line {ln['id']}", c["item"]) for ln in f["lines"] for c in ln["conditions"]
                  if c.get("is") == "item_count_at_least"]
        for where, i in asked:
            n = i and name(f, i)
            if n and given.get(n.lower()) and i not in given[n.lower()]:
                out.append(("same-thing", f"{q}: {where} asks for {i} ({n}), but the player is given "
                            f"{', '.join(sorted(given[n.lower()]))} of that name: ask for the one given"))
    return out


def summary(fails) -> dict[str, int]:
    by = defaultdict(int)
    for rule, _ in fails:
        by[rule] += 1
    return dict(by)
