"""The tally of block shapes: every shape the new world's quests use or plan, and every adjacency between two.

A block's *shape* is its block type with the kinds of its parameters and its context, never their values: what it acts
on (a person, a creature, a thing, a door, a container, a book, an activator, a marker, the player), inside a room or
outside, and how the quest is started. Two quests that take a different named thing outside share the shape
`trigger.take:thing@outside`; taking the same thing from a room is another shape, because the builder lays it in an
interior cell and the engine fills its alias there.

An *adjacency* is two shapes that meet in a real quest: the shape that moves a quest into a stage and the shape that
moves it out (`a > b`), or a stage's result that opens the very trigger that leaves it (`a + b`: an unlock opens the
door that is used, a switch-on brings the creature that is killed).

Two sources, merged:
- the nineteen main-quest records (`newworld/story/quests/main/*.yaml`), read here in the record's own terms mapped
  to the form's blocks the way `tools/questform/compile.py` maps them;
- `planned.json` beside this file: shapes and adjacencies that plans name but no record holds yet (the opening, the
  place quest states, the communion deeds, the faction outlines), each with its citation; each shape of a used or
  planned pair is itself counted.

    python3 -m tools.questform.provingground.tally            # write tally.json
    python3 -m tools.questform.provingground.tally --check    # tally.json is current (the gate)
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RECORDS = REPO / "newworld/story/quests/main"
PLANNED = HERE / "planned.json"
TALLY = HERE / "tally.json"

# what a thing is, in the shapes' words, from a quest record's thing kind or a built ref's base record type: one
# reading for the tally (records) and the proof (built forms), so a mat or a chest is the same thing in both
THING_KINDS = {"item": "thing", "static": "thing", "furniture": "thing", "FURN": "thing", "STAT": "thing",
               "MISC": "thing", "INGR": "thing", "ALCH": "thing", "WEAP": "thing", "ARMO": "thing", "KEYM": "thing",
               "LIGH": "thing", "FLOR": "thing", "CONT": "container", "ACTI": "activator", "DOOR": "door"}


def thing_kind(word: str | None) -> str:
    """A thing's shape kind from a record's kind word (item, static, container, activator...) or a base's record type
    (FURN, CONT, ACTI...): a sleeping mat is a thing, a chest a container, a lever an activator."""
    return THING_KINDS.get(word or "", word or "thing")


CREATURE_WORDS = ("mudcrab", "crocodile", "snake", "viper", "slaughterfish", "wisp", "spider", "drake", "wolf",
                  "bear", "skeever", "dreugh", "netch", "kagouti", "guar", "wamasu", "creature", "beast", "sload",
                  "ecology")

# a record's result term as the form's operation (compile.py `results`)
OP_OF = {
    "setFlag": "set_number", "addCounter": "add_number", "changeStanding": "add_number",
    "changeSettlementStanding": "add_number", "changeDisposition": "change_regard", "giveOwnership": "give_ownership",
    "enableRef": "switch_on", "disableRef": "switch_off", "giveGold": "give_gold", "takeGold": "take_gold",
    "giveItem": "give_item", "takeItem": "take_item", "setFactionRank": "set_rank", "grantAbility": "teach_spell",
    "removeAbility": "forget_spell", "grantPerk": "add_perk", "removePerk": "remove_perk",
    "grantMapMarker": "mark_on_map", "setBounty": "set_bounty", "openRecipe": "open_recipe",
    "learnIngredient": "learn_ingredient", "giveHome": "own_room", "raiseSkill": "raise_skill",
    "expel": "leave_faction", "joinFaction": "join_faction", "makeEnemy": "make_enemy", "makePeace": "make_peace", "showMessage": "show_message",
    "messages": "show_message",
    "showChoice": "choice", "setPlayerName": "character_menu", "killNpc": "kill", "fightToYield": "fight_to_yield", "giveAlly": "give_ally", "fadeToBlack": "fade",
}
REF_OPS = {"switch_on", "switch_off", "lock_door", "unlock_door", "give_ownership", "mark_on_map", "change_regard",
           "kill", "fight_to_yield", "give_ally"}
GATE_OF = {"questStage": "gate.stage", "stageEverReached": "gate.stage", "flag": "gate.number",
           "counterAtLeast": "gate.number", "factionRankAtLeast": "gate.rank", "hasItem": "gate.item",
           "goldAtLeast": "gate.gold", "skillAtLeast": "gate.skill", "npcAlive": "gate.alive",
           "dispositionAtLeast": "gate.regard", "raceIs": "gate.race", "sexIs": "gate.sex", "spellCastNear": "gate.cast",
           "spellCastBeside": "gate.cast-beside"}


def _one(c):
    (k, v), = c.items()
    return k, (v if isinstance(v, list) else [v])


class Quest:
    """One record's refs, so each shape can say what kind of thing it acts on and whether it is in a room."""

    def __init__(self, rec: dict):
        self.rec = rec
        self.kind: dict[str, str] = {}
        self.inside: dict[str, bool] = {}
        for t in rec.get("things") or []:
            self.kind[t["id"]] = thing_kind(t.get("kind"))
        for p in rec.get("placements") or []:
            ref, k = p["ref"], p.get("kind") or "thing"
            if k == "person":
                about = json.dumps(p.get("base") or {}).lower() + ref.lower()
                k = "creature" if any(w in about for w in CREATURE_WORDS) else "person"
            self.kind.setdefault(ref, k) if k not in ("person", "creature") else self.kind.__setitem__(ref, k)
            self.inside[ref] = bool((p.get("anchor") or {}).get("room"))
        self.topic_kind = {t["id"]: t.get("kind") or "topic" for t in rec.get("topics") or []}
        self.topic_person = {t["id"]: t.get("person") for t in rec.get("topics") or []}

    def where(self, ref: str | None) -> str:
        return "inside" if ref and self.inside.get(ref) else "outside"

    def of(self, ref: str | None) -> str:
        if not ref:
            return "player"
        return self.kind.get(ref) or ("person" if ref.startswith("npc.") else "marker" if ref.startswith("marker.")
                                      else "thing")

    def movers(self, c) -> list[tuple[str, str | None]]:
        """The trigger shapes a successor's condition makes, each with the ref it acts on."""
        term, a = _one(c)
        if term in ("any",):
            return [m for kid in a for m in self.movers(kid)]
        if term == "all":
            return [m for kid in a if _one(kid)[0] == "topicHeardFrom" for m in self.movers(kid)]
        if term == "topicHeardFrom":
            topic, npc = a[0], a[1]
            line = {"speaks-first": "speaks_first", "greeting": "greeting"}.get(self.topic_kind.get(topic), "topic")
            return [(f"trigger.line:{line}:{self.of(npc)}@{self.where(npc)}", npc)]
        if term == "hasItem":
            ref = a[0]
            box = "container" if self._in_container(ref) else self.of(ref)
            return [(f"trigger.take:{box}@{self.where(ref)}", ref)]
        if term == "not" and _one(a[0])[0] == "npcAlive":
            ref = _one(a[0])[1][0]
            return [(f"trigger.death:{self.of(ref)}@{self.where(ref)}", ref)]
        if term in ("questStage", "stageEverReached"):
            return [("trigger.quest_stage", None)]
        if term == "flag":
            thing, hook = self._hook(a[0])
            if thing is None:
                return []
            if hook == "open":        # the door opened, never only tried
                return [(f"trigger.open:door@{self.where(thing)}", thing)]
            how = "read:book" if hook == "read" else self.of(thing)
            return [(f"trigger.use:{how}@{self.where(thing)}", thing)]
        if term == "placeEntered":
            return [("trigger.arrive:marker@outside", None)]   # the arrival's trigger box at the place
        return []

    def _hook(self, flag: str) -> tuple[str | None, str | None]:
        """The thing whose use or reading sets `flag` (the record's `hooks`): a use trigger on it."""
        return next(((h["thing"], h.get("hook")) for h in self.rec.get("hooks") or [] if h.get("setsFlag") == flag),
                    (None, None))

    def _in_container(self, ref: str) -> bool:
        for p in self.rec.get("placements") or []:
            if p["ref"] == ref and ((p.get("anchor") or {}).get("container") or p.get("container")):
                return True
        return False

    def gates(self, c, out: set):
        term, a = _one(c)
        if term in ("any", "all"):
            for kid in a:
                self.gates(kid, out)
        elif term == "not":
            kt, _ = _one(a[0])
            out.add("gate.dead" if kt == "npcAlive" else GATE_OF.get(kt, f"gate.{kt}"))
        elif term in GATE_OF:
            out.add(GATE_OF[term])

    def result(self, act) -> tuple[str, str | None] | None:
        if "endingScene" in act:              # the main quest's one staged ending (its messages and switches inside)
            return "result.ending_scene", None
        term, a = _one(act)
        if term == "setDoorAccess":
            op = "lock_door" if a[1] == "locked" else "unlock_door" if a[1] == "unlocked" else "refused.door_access"
        elif term == "setStage":
            return ("result.set_stage", None) if a[0] == self.rec["id"] else ("result.start_quest", None)
        else:
            op = OP_OF.get(term)
        if op is None:
            return None
        ref = a[0] if op in REF_OPS and isinstance(a[0], str) else None
        if op == "teach_spell":
            return "result.teach_spell:load_order_spell", None
        if ref:
            return f"result.{op}:{self.of(ref)}@{self.where(ref)}", ref
        return f"result.{op}", None


def from_records(records: Path = RECORDS) -> tuple[dict, dict]:
    shapes: dict[str, set] = defaultdict(set)
    adj: dict[str, set] = defaultdict(set)
    for f in sorted(records.glob("*.yaml")):
        rec = yaml.safe_load(f.read_text())
        q, code = Quest(rec), rec.get("code") or f.stem
        sw = rec.get("startWhen")
        found = {"hasItem": "start.found:take", "not": "start.found:death"}
        start = "start.game" if sw is None else ("start.quest_stage" if _one(sw)[0] in ("questStage", "any") else
                                                 found.get(_one(sw)[0], "start." + _one(sw)[0]))
        shapes[start].add(code)
        for p in rec.get("placements") or []:    # what a ref is, as compile.py builds it (proven.form_shapes' refs)
            if p.get("held"):
                shapes["ref.held"].add(code)
            if p.get("container") and not p.get("carried_by"):    # a thing created in a container the quest places
                shapes["ref.created:container"].add(code)
        into: dict[int, set] = defaultdict(set)
        outof: dict[int, list] = defaultdict(list)
        for s in rec.get("stages") or []:
            for x in s.get("successors") or []:
                g: set = set()
                term, kids = _one(x["when"])
                for kid in kids if term == "all" else ():     # a line's gates beside it
                    if _one(kid)[0] != "topicHeardFrom":
                        q.gates(kid, g)
                for gate in g:
                    shapes[gate].add(code)
                for m, ref in q.movers(x["when"]):
                    shapes[m].add(code)
                    outof[s["id"]].append((m, ref))
                    into[x["to"]].add(m)
            for x in s.get("failForward") or []:
                shapes["must_live.fail" if x["to"] >= 90 else "must_live.until"].add(code)
            if s.get("objectives"):
                for o in s["objectives"]:
                    shapes["objective.marker:" + q.of((o.get("target") or "").split(",")[0].strip() or None)].add(code)
            if s.get("ending"):
                shapes["ending." + ("failed" if s["id"] >= 90 else "completed")].add(code)
            if s.get("told") is not None:      # the stage a hint's telling sets, its journal writing down the way
                shapes["stage.told"].add(code)
        replied = {r for t in rec.get("topics") or [] for r in t.get("replies") or []}
        for t in rec.get("topics") or []:
            if t.get("replies") and t["id"] in replied:
                # an exchange in order: a reply with replies of its own (a report, a hand-in, then a choice)
                shapes["line.chain"].add(code)
            if t.get("tells"):                # a teller asked the way while a stage sends the player (blocks.md "Ask around")
                shapes["line.tells"].add(code)
            if t.get("kind") == "speaks-first" and t.get("replies") and (t.get("person") or "").startswith("npc."):
                # a place's own person, his day's routine and place talk his, leaves his post and leads with answers
                shapes["line.leads:existing"].add(code)
            if t.get("grants"):               # a line that runs rows of its own (compile.py: the topic's results)
                shapes["line.results"].add(code)
                for r in (q.result(g) for g in t["grants"] if isinstance(g, dict)):
                    if r:
                        shapes[r[0]].add(code)
            if t.get("when"):
                g = set()
                q.gates(t["when"], g)
                for gate in g:
                    shapes[gate].add(code)
        for s in rec.get("stages") or []:
            res = [r for r in (q.result(a) for a in s.get("onEnter") or []) if r]
            for r, _ in res:
                shapes[r].add(code)
            for i in into.get(s["id"], ()):
                for o, _ in outof.get(s["id"], ()):
                    adj[f"{i} > {o}"].add(code)
            for r, rref in res:
                for o, oref in outof.get(s["id"], ()):
                    if rref and rref == oref:
                        adj[f"{r} + {o}"].add(code)
    return shapes, adj


def tally() -> dict:
    shapes, adj = from_records()
    out_s = {k: {"used_by": sorted(v)} for k, v in shapes.items()}
    out_a = {k: {"used_by": sorted(v)} for k, v in adj.items()}
    planned = json.loads(PLANNED.read_text())
    for row in planned["shapes"]:
        out_s.setdefault(row["shape"], {"used_by": []}).setdefault("planned_by", []).append(row["by"])
    for row in planned["adjacencies"]:
        out_a.setdefault(row["pair"], {"used_by": []}).setdefault("planned_by", []).append(row["by"])
    for pair, row in out_a.items():         # both shapes of a pair used or planned are themselves used or planned
        for shape in pair.replace(" + ", " > ").split(" > "):
            if shape not in out_s:
                out_s[shape] = {"used_by": list(row["used_by"]), "planned_by": [f"the pair {pair}"]}
    return {"shapes": dict(sorted(out_s.items())), "adjacencies": dict(sorted(out_a.items()))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    t = json.dumps(tally(), indent=1, ensure_ascii=False) + "\n"
    if a.check:
        if not TALLY.exists() or TALLY.read_text() != t:
            print("tally.json is stale: python3 -m tools.questform.provingground.tally", file=sys.stderr)
            return 1
        print("tally: current")
        return 0
    TALLY.write_text(t)
    d = json.loads(t)
    print(f"tally: {len(d['shapes'])} shapes, {len(d['adjacencies'])} adjacencies")
    return 0


if __name__ == "__main__":
    sys.exit(main())
