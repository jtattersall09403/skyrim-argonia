"""The compiler from a quest record (story data) to its quest form (docs/design/quest-form.md, "Compiling").

Each record term maps to the form's vocabulary or is refused with the term, where it stands and a re-author hint.
A quest with any refusal gets no form; its refused terms are its row on the owed list.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from tools.argonia_world import db
from tools.argonia_world import quest_record
from tools.argonia_world.quest_record import export
from tools.questform import rules

QUEST_LINES = db.REPO / "story/data/quest_lines"
# A new-world place's quest spots: one row per placement in <place>/quests.jsonl (tools/places/quest_spots.py).
NW_PLACES = db.REPO / "newworld/places"
NW_WORLD = "000800:ArgoniaNewWorld.esm"     # the new world's worldspace: an exterior spot's `at.cell`
NW_PLACES_PLUGIN = "ArgoniaNWPlaces.esp"
# the places plugin a quest is built over: a deploy's own copy (ARGONIA_PLACES_DIR, as plugin.sh builds over it), so the
# designed spots and the built ones are read from the same plugin; otherwise the main tree's
PLACES_ESP = (Path(os.environ["ARGONIA_PLACES_DIR"]) if os.environ.get("ARGONIA_PLACES_DIR")
              else Path(os.environ.get("ARGONIA_MAIN", "/home/ubuntu/skyrim-argonia")) / "out/places/plugin") / "ArgoniaNWPlaces.esp"    # a place's interior cells, by the place's formids.json "space:<id>"

HINT_PLACE = "a stage moves when the player talks, takes, uses or kills; where the player stands moves nothing"
HINT_CLOCK = "the clock moves and gates nothing: drop the wait, or let a line or a happening move the stage"
HINT_SEEN = "being seen gates nothing by itself: a taking in someone's sight is `takenInSight: [thing, person]`"
HINT_SCENE = "scenes are cut: tell it in a line, or let it have happened already where the player finds it"
CUT = {
    "inZone": HINT_PLACE, "inSettlement": HINT_PLACE, "inCell": HINT_PLACE, "inRegion": HINT_PLACE,
    "discovered": "finding a place moves nothing: give the place a thing to use or a person to speak to",
    "timeOfDay": HINT_CLOCK, "daysSince": HINT_CLOCK, "dateAfter": HINT_CLOCK, "dateBefore": HINT_CLOCK,
    "calendarIs": HINT_CLOCK, "seasonIs": HINT_CLOCK, "weatherIs": HINT_CLOCK, "tideState": HINT_CLOCK,
    "startTimer": HINT_CLOCK,
    "detectedBy": HINT_SEEN, "seenBy": HINT_SEEN, "witnessed": HINT_SEEN, "recordWitnessed": HINT_SEEN,
    "sceneEnded": HINT_SCENE, "startScene": HINT_SCENE,
    "npcAtMark": "people are not walked to a mark: place them standing where they are needed",
    "setSchedule": "no package keeps a timetable for a quest: place the person where they are needed",
    "knowsTopic": "what the player has heard gates nothing: gate on the stage at which they heard it",
    "placeCleared": "a cleared place moves nothing: name each person whose death matters (a death trigger each)",
    "applyLocalVariant": "a variant switches an unnamed set: name each reference switched (switch on or off)",
    "clearLocalVariant": "a variant switches an unnamed set: name each reference switched (switch on or off)",
    "setDoorAccess": "a door is only locked or unlocked (lock_door, unlock_door)",
    "setWeather": HINT_CLOCK, "setAmbience": HINT_SCENE,
}
# The record terms of the blocks owed (docs/design/blocks.md "Blocks owed"): approved, not in the form until each is
# built and proven once, so a record that names one does not compile yet and is not outside the ceiling.
OWED_BLOCKS: set[str] = set()
KINDS = {k: v for k, v in json.loads(Path(__file__).with_name("item_kinds.json").read_text(encoding="utf-8")).items() if k[0] != "_"}
ZONE_BASE = "033F50:Skyrim.esm"   # defaultSetStageTRIG: an arrival's trigger box (QuestForm.cs ZoneBase)
HINT_OWED = "an owed block (blocks.md): the quest compiles once the block is built and proven"
# What only the built places give a record kept as its YAML view (quest-record.md): not the record's to fix.
FROM_PLACES = {"placement", "place name"}
HINT_OTHER = "not in the form's vocabulary: re-author it with the form's conditions and results"
DROPPED = {"grantTopic", "removeTopic"}       # a line's first and last stage open and close it
HARD = ("skill_at_least", "gold_at_least")    # a check the player can fail in front of the speaker: it has a fallback
FAILS = HARD + ("item_count_at_least",)       # with no skill or gold check, a thing held is the check that fails
VARIANTS = ("main", "fail")                   # the written infos a topic carries: its line and its fallback
REGARD = 4                                    # regard is Skyrim's relationship rank, -4 to 4


# The skills a record names, as Skyrim's actor value names (the form holds only these; blocks.md, "How record terms map
# to blocks"). Morrowind's skills go to the nearest Skyrim one; one with none is refused.
SKILL_OF = {
    "speech": "Speech", "speechcraft": "Speech", "mercantile": "Speech",
    "sneak": "Sneak", "pickpocket": "Pickpocket", "lockpicking": "Lockpicking", "security": "Lockpicking",
    "alchemy": "Alchemy", "archery": "Archery", "marksman": "Archery", "block": "Block",
    "onehanded": "OneHanded", "shortblade": "OneHanded", "longblade": "OneHanded", "axe": "OneHanded",
    "blunt": "OneHanded", "bluntweapon": "OneHanded", "twohanded": "TwoHanded", "spear": "TwoHanded",
    "heavyarmor": "HeavyArmor", "lightarmor": "LightArmor", "smithing": "Smithing", "armorer": "Smithing",
    "enchanting": "Enchanting", "enchant": "Enchanting", "alteration": "Alteration", "conjuration": "Conjuration",
    "destruction": "Destruction", "illusion": "Illusion", "restoration": "Restoration",
}


def skill_of(word: str) -> str | None:
    """A record's skill word as the form's Skyrim skill name, or None when Skyrim has no such skill."""
    k = word.lower()
    for pre in ("skill.", "stat."):
        k = k.removeprefix(pre)
    return SKILL_OF.get(k.replace("-", "").replace("_", "").replace(" ", ""))


def place(w: db.World, cell: str) -> dict:
    """A cell as the player sees it: its name and whether it is indoors, and for an interior its door's outside
    position (`entrance`). An exterior without a name of its own takes its settlement's (`settlement_name`); an
    interior's name carries that settlement name after it."""
    c = w.query("SELECT name, interior FROM bmv_cell WHERE id = ?", cell)
    if not c:
        return {}
    out = {"name": c[0]["name"], "interior": bool(c[0]["interior"])}
    town = settlement_name(w, cell)
    if town and not out["interior"] and not out["name"]:
        out["name"] = town
    elif town and out["interior"] and out["name"] and town not in out["name"]:
        out["name"] = f"{out['name']}, {town}"
    if out["interior"]:
        e = w.query("SELECT t.x, t.y FROM bmv_interior_exit x JOIN bmv_door d ON d.id = x.door "
                    "JOIN bmv_door t ON t.id = d.target JOIN bmv_cell c ON c.id = t.cell "
                    "WHERE x.interior = ? AND c.interior = 0", cell) or \
            w.query("SELECT t.x, t.y FROM bmv_door d JOIN bmv_door t ON t.id = d.target JOIN bmv_cell c ON c.id = t.cell "
                    "WHERE d.cell = ? AND c.interior = 0 ORDER BY d.id", cell)
        if e:
            out["entrance"] = {"x": e[0]["x"], "y": e[0]["y"]}
    return out


def settlement_name(w: db.World, cell: str) -> str | None:
    """The name of the settlement a cell belongs to: the designed place it lands as (place_bmv), else the name of
    BM&V's map marker there (the last, when it has several), else the settlement's census name."""
    s = w.query("SELECT s.id, s.name, s.marker_name FROM bmv_settlement_cell x JOIN bmv_settlement s "
                "ON s.id = x.settlement WHERE x.cell = ? ORDER BY x.role = 'neighbour'", cell)
    if not s:
        return None
    story = w.query("SELECT p.name FROM place_bmv b JOIN place p ON p.id = b.place WHERE b.cell = ? "
                    "OR b.settlement = ? ORDER BY b.cell = ? DESC", cell, s[0]["id"], cell)
    if story and story[0]["name"]:
        return story[0]["name"]
    if s[0]["marker_name"]:
        return s[0]["marker_name"].split(";")[-1].strip()
    return s[0]["name"]


class Refusal(Exception):
    pass


def _opposite(g: dict) -> dict:
    """The gate that holds exactly when `g` does not."""
    if g["is"] in ("alive", "dead"):
        return {**g, "is": "dead" if g["is"] == "alive" else "alive"}
    if g["is"] == "number_compare":
        return {**g, "op": {"=": "!=", "!=": "=", "<": ">=", ">=": "<", ">": "<=", "<=": ">"}[g["op"]]}
    return {k: v for k, v in g.items() if k != "not"} | ({} if g.get("not") else {"not": True})


def _args(v):
    return v if isinstance(v, list) else [v]


def _one(c):
    (term, a), = c.items()
    return term, a


def _on(a) -> bool:
    """A flag's value as a term states it: `[flag, true]`, `[flag, false]`, or the bare flag for true."""
    return len(a) < 2 or a[1] in (True, 1, "true")


def _key(x) -> str:
    return json.dumps(x, sort_keys=True)


def written_lines(code: str) -> dict:
    """The written lines of a quest (`story/data/quest_lines/<code>.json`), each topic as {speaker, infos}: a topic
    written as one info (`prompt`, `lines`) is one info of variant `main`; a topic two people answer is written once
    for each, keyed `<topic id>@<speaker id>`; an info's `variant` is `main` (said when
    the line's conditions hold) or `fail` (its fallback, said when its check fails)."""
    p = QUEST_LINES / f"{code.lower()}.json"
    if not p.exists():
        return {}
    out = {}
    for topic, body in json.loads(p.read_text(encoding="utf-8")).items():
        if topic.startswith("_") or not isinstance(body, dict):
            continue
        out[topic] = {"speaker": body.get("speaker"), "infos": body.get("infos", [body])}
    return out


class Compiler:
    def __init__(self, w: db.World, qid: str, rec: dict | None = None):
        self.w, self.qid = w, qid
        self.rec = rec if rec is not None else export(w, qid)
        self.refused: list[tuple[str, str, str]] = []
        self.stage_ids = [s["id"] for s in self.rec.get("stages", [])]
        self.stage_of = {s["id"]: s for s in self.rec.get("stages", [])}
        self.hooks = {r["sets_flag"]: (r["thing_id"], r["hook"])
                      for r in w.query("SELECT * FROM thing_hook WHERE quest_id = ?", qid)}
        for h in (rec or {}).get("hooks") or []:     # a YAML view's hooks: its thing_hook rows once imported
            self.hooks.setdefault(h["setsFlag"], (h["thing"], h.get("hook") or "activate"))
        for p in (rec or {}).get("placements") or []:       # a thing whose reading is counted is its own hook
            if p.get("readSets"):
                self.hooks.setdefault(p["readSets"], (p["ref"], "read"))
        self.rows = {r["ref"]: dict(r) for r in w.query("SELECT * FROM quest_placement WHERE quest_id = ? ORDER BY ord",
                                                         qid)}
        self.things = {r["id"]: dict(r) for r in w.query("SELECT * FROM quest_thing WHERE quest_id = ? ORDER BY ord", qid)}
        if rec is not None and not self.rows:     # a new-world record is its YAML view: its rows come from the view
            view = quest_record.to_rows(rec).rows
            cols = {t: [c["name"] for c in w.query(f"PRAGMA table_info({t})")] for t in ("quest_placement", "quest_thing")}
            self.rows = {r["ref"]: {c: r.get(c) for c in cols["quest_placement"]}
                         for r in view.get("quest_placement", [])}
            self.things = {r["id"]: {c: r.get(c) for c in cols["quest_thing"]} for r in view.get("quest_thing", [])}
            for p in rec.get("placements") or []:     # a container's contents: no column of quest_placement holds them
                if p.get("contents") and p.get("ref") in self.rows:
                    self.rows[p["ref"]]["contents"] = p["contents"]
            for r in self.rows.values():          # a drafted place's own ref, `<place>:<its formids key>`
                if r["form_key"] and (fk := place_key(r["form_key"])):
                    r["place"], r["form_key"] = r["form_key"].split(":", 1)[0], fk
        self.movers: dict[tuple[str, str, int], list[tuple[int, list]]] = {}
        self.triggers: list[dict] = []
        self.must_live: dict[str, int] = {}
        self.must_live_at: dict[str, set[int]] = {}
        self.death_moves: dict[str, set[int]] = {}
        self.used_refs: dict[str, str] = {}
        self.kill_choice: set[str] = set()
        self.casts: dict[str, dict] = {}      # a cast trigger that sets a number a line is gated on, by number
        self.sequences: dict[tuple, dict] = {}   # things struck in an order: prerequisite, sets and wrong stages
        self.in_sight: dict[str, list[dict]] = {}    # a thing taken in a person's sight (takenInSight)
        self.zones: dict[str, str] = {}       # an arrival's trigger box: its ref id, the place or the ref it stands at
        self.kinds: set[str] = set()          # kinds of item a line asks for as one (item_kinds.json)
        self.perk_names: dict[str, str] = {}      # a given perk's form key: the name the player sees
        self.spell_names: dict[str, str] = {}     # a taught spell's form key: the name the player sees

    def refuse(self, term, where, hint):
        self.refused.append((term, where, hint))

    def use(self, ref, where):
        self.used_refs.setdefault(ref, where)
        return ref

    # -- items: one id for one thing ----------------------------------------------------------------------------
    def unique(self, ref) -> bool:
        """A thing of ours that is one of a kind (a new item on a template, or an item whose id is the thing's own):
        the form names it by its ref id. Any other placed item (gold, lockpicks) is stock, named by its base."""
        r = self.rows.get(ref)
        return r is not None and (r["base_kind"] == "template_item" or (r["base_kind"] == "item" and r["base"] == ref))

    def item(self, x, where) -> str:
        """The form's id for an item a record names: a unique thing by its ref id, a stock thing by its base, any
        other item as it is. Naming the base of a unique thing is refused (it would count every item of that base)."""
        if (fk := place_key(str(x))) is not None:      # a drafted place's own item (a room's key)
            return fk
        r = self.rows.get(x)
        if r is not None and r["base_kind"] in ("item", "template_item"):
            return self.use(x, where) if self.unique(x) else r["base"]
        owner = [ref for ref, row in self.rows.items() if row["base"] == x and self.unique(ref) and ref != x]
        if owner:
            self.refuse("item id", where, f"{x} is the base of the quest thing {owner[0]}: name the thing")
        return x

    # -- conditions --------------------------------------------------------------------------------------------
    def _core_first(self, rows) -> None:
        """Core exchange first (blocks.md): at a stage where a person offers a line marked `core`, that person offers
        no other player-chosen line of the quest; their general topics wait for the stage to move on. A greeting is
        no choice of the player's, so it stands beside the core lines."""
        core: dict[str, set] = {}
        for t in rows:
            if t.get("core"):
                core.setdefault(t["person"], set()).update(t.get("stages") or [])
        for t in rows:
            if t.get("core") or t.get("kind") == "greeting" or t["person"] not in core:
                continue
            clash = sorted(core[t["person"]] & set(t.get("stages") or []))
            if clash:
                self.refuse("core exchange first", f"topic {t['id']} ({t['person']})",
                            f"offered at stage(s) {clash}, where {t['person']} is in a core exchange: open it only "
                            "at the stages after the core exchange closes, or mark it `core` if the exchange needs it")

    def gate(self, c, where) -> list[dict]:
        """A condition as the form's gates (all must hold), or a refusal."""
        term, a = _one(c)
        a = _args(a)
        if term == "all":
            return [g for kid in a for g in self.gate(kid, where)]
        if term == "not":
            kt, ka = _one(a[0])
            if kt == "npcAlive":
                return [{"is": "dead", "ref": self.use(_args(ka)[0], where)}]
            if kt in ("speakerAt", "hasKind"):
                return [{**g, "not": True} for g in self.gate(a[0], where)]
            if kt == "counterAtLeast":          # a counter below a number: the one opposite a counter has
                ka = _args(ka)
                return [{"is": "number_compare", "number": ka[0], "op": "<", "value": int(ka[1])}]
            self.refuse("not", where, "a gate is never negated: use its opposite (alive or dead, a flag false, a "
                        "counter below a number) or a stage")
            return []
        if term == "questStage":
            q, op, n = a
            n = int(n)
            if op == "=":
                return [{"is": "stage_is", "quest": q, "stage": n}]
            if op in ("≥", ">"):
                return [{"is": "stage_at_least", "quest": q, "stage": n + (op == ">")}]
            self.refuse(f"questStage {op}", where, "a stage gate is 'is', 'at least' or 'done'")
            return []
        if term == "stageEverReached":
            return [{"is": "stage_done", "quest": a[0], "stage": int(a[1])}]
        if term == "flag":
            return [{"is": "number_compare", "number": a[0], "op": "=", "value": 1 if _on(a) else 0}]
        if term == "counterAtLeast":
            return [{"is": "number_compare", "number": a[0], "op": ">=", "value": int(a[1])}]
        if term in ("factionStandingAtLeast", "settlementStandingAtLeast"):
            return [{"is": "number_compare", "number": f"standing.{a[0]}", "op": ">=", "value": int(a[1])}]
        if term == "factionRankAtLeast":
            return [{"is": "rank_at_least", "faction": a[0], "rank": int(a[1])}]
        if term == "hasItem":
            return [{"is": "item_count_at_least", "item": self.item(a[0], where),
                     "count": int(a[1]) if len(a) > 1 else 1}]
        if term == "speakerAt":                 # the speaker stands at one named spot (blocks.md, "Designed, not built")
            return [{"is": "speaker_at", "ref": self.use(a[0], where)}]
        if term == "hasKind":
            return [{"is": "kind_count_at_least", "kind": self.kind(a[0], where), "count": int(a[1]) if len(a) > 1 else 1}]
        if term == "goldAtLeast":
            return [{"is": "gold_at_least", "gold": int(a[0])}]
        if term == "skillAtLeast":
            sk = skill_of(str(a[0]))
            if sk is None:
                self.refuse("skillAtLeast", where, f"{a[0]} is no Skyrim skill and maps to none: name one of the "
                            "form's skills (Speech, Sneak, Lockpicking, Pickpocket, Alchemy, OneHanded, ...)")
                return []
            return [{"is": "skill_at_least", "skill": sk, "value": int(a[1])}]
        if term == "npcAlive":
            return [{"is": "alive", "ref": self.use(a[0], where)}]
        if term == "dispositionAtLeast":
            if not -REGARD < int(a[1]) <= REGARD:
                self.refuse("dispositionAtLeast", where, f"regard is Skyrim's relationship rank, -{REGARD} to "
                            f"{REGARD}: ask for 1 to {REGARD}")
            return [{"is": "regard_at_least", "ref": self.use(a[0], where), "value": int(a[1])}]
        if term in ("spellCastNear", "spellCastBeside"):    # a spell of a school cast on the person, or (a summoning,
            # a bound weapon) anywhere beside them: a cast trigger sets a number
            sk, npc = skill_of(str(a[0])), self.use(a[1], where)
            if sk not in ("Alteration", "Conjuration", "Destruction", "Illusion", "Restoration"):
                self.refuse(term, where, f"{a[0]} is no school of magic")
                return []
            beside = term == "spellCastBeside"
            num = f"cast.{self.qid.rsplit('.', 1)[-1]}.{npc.rsplit('.', 1)[-1]}.{sk.lower()}{'.beside' if beside else ''}"
            self.casts[num] = {"id": f"cast.{npc}.{sk.lower()}{'.beside' if beside else ''}", "kind": "cast", "ref": npc,
                               "school": sk, "number": num} | ({"beside": True} if beside else {})
            return [{"is": "number_compare", "number": num, "op": "=", "value": 1}]
        if term in ("raceIs", "sexIs"):
            return [{"is": "race_is" if term == "raceIs" else "sex_is", "value": a[0]}]
        self.refuse(term, where, CUT.get(term, "an 'any' is not a gate: split it into one line per case"
                                         if term == "any" else HINT_OTHER))
        return []

    def mover(self, c, frm: int, to: int, where: str, fail: bool = False, until: int | None = None):
        """A successor's or fail-forward's condition: what moves stage `frm` to `to` (a trigger it makes closes at
        the record's `until`, when it states one)."""
        term, a = _one(c)
        a = _args(a)
        if term == "any":
            for kid in a:
                self.mover(kid, frm, to, where, fail, until)
        elif term == "all":
            lines = [k for k in a if _one(k)[0] == "topicHeardFrom"]
            if len(lines) != 1:
                self.refuse("all", where, "a trigger carries no condition: gate the stage before it, or make it a line")
                return
            gates = [g for k in a if k is not lines[0] for g in self.gate(k, where)]
            topic, npc = _args(_one(lines[0])[1])
            self.movers.setdefault((topic, self.use(npc, where), frm), []).append((to, gates))
        elif term == "topicHeardFrom":
            topic, npc = a
            self.movers.setdefault((topic, self.use(npc, where), frm), []).append((to, []))
        elif term == "hasItem":
            if len(a) > 1 and int(a[1]) > 1:
                self.refuse("hasItem count", where, "taking one named thing moves a stage; a count is a gate")
                return
            self.item(a[0], where)
            self._trigger("take", self.use(a[0], where), frm, to, until)
        elif term == "takenInSight":            # the same take while a person detects the player: another stage
            self.in_sight.setdefault(self.use(a[0], where), []).append(
                {"by": self.use(a[1], where), "sets": to, "until": until, "prerequisite": frm, "where": where})
        elif term == "not" and _one(a[0])[0] == "npcAlive":
            npc = self.use(_args(_one(a[0])[1])[0], where)
            if self.stage_of.get(to, {}).get("ending") == "failed":
                self.must_live.setdefault(npc, to)
                self.must_live_at.setdefault(npc, set()).add(frm)
            else:
                self.death_moves.setdefault(npc, set()).add(frm)
                self._trigger("death", npc, frm, to, until)
        elif term == "yielded":                 # the end of the fight a stage's `fightToYield` starts
            self._trigger("yield", self.use(a[0], where), frm, to, until)
        elif term in ("questStage", "stageEverReached"):
            q, n = (a[0], a[2]) if term == "questStage" else (a[0], a[1])
            if term == "questStage" and a[1] not in ("=", "≥"):
                self.refuse(f"questStage {a[1]}", where, "another quest's stage moves this one when it is set")
                return
            self.triggers.append({"kind": "quest_stage", "quest": q, "quest_stage": int(n),
                                  "prerequisite": frm, "sets": to})
        elif term == "flag" and a[0] in self.hooks and _on(a):
            thing, hook = self.hooks[a[0]]
            # `open`: the door opened (picked, keyed or unlocked), never only tried, as `activate` is on a locked door
            self._trigger("open" if hook == "open" else "use", self.use(thing, where), frm, to, until)
        elif term == "objectiveComplete" and a[0] == self.qid:
            obj = next((o for s in self.rec["stages"] for o in s.get("objectives") or [] if o["id"] == a[1]), None)
            if obj is None:
                self.refuse("objectiveComplete", where, f"no objective {a[1]} in the quest")
            else:
                self.mover(obj["completeWhen"], frm, to, where, fail, until)
        elif term == "flag":
            self.refuse("flag as a mover", where, "set the stage where the flag is set, by the same line or happening")
        elif term in ("sequenceStruck", "sequenceWrong"):
            # things struck in an order (a chime door): the whole order struck right moves to one stage, a wrong strike
            # (which resets the order) to another; one sequence per list of things
            things = tuple(self.use(x, where) for x in a)
            if len(things) < 2:
                self.refuse(term, where, "a sequence is two or more things struck in an order")
                return
            seq = self.sequences.setdefault(things, {})
            key = "sets" if term == "sequenceStruck" else "wrong"
            if key == "sets" and seq.get("sets") == to and seq.get("wrong") == frm:
                return      # struck right from the wrong stage: the same sequence, still open there (until its stage)
            came = [x["to"] for s in self.rec["stages"] if s["id"] == seq.get("prerequisite")
                    for x in s.get("successors") or []]
            if key in seq and seq[key] == to and frm in came and frm != seq.get("wrong"):
                return      # a next stage that asks for the same order (the way told): the sequence is still open there
            if key in seq or seq.get("prerequisite", frm) != frm:
                self.refuse(term, where, "one sequence of these things, from one stage, to one stage and one wrong stage")
                return
            seq["prerequisite"], seq[key] = frm, to
        elif term == "placeEntered":            # the player arriving at a place: a trigger box there moves it
            self._trigger("arrive", self.zone(a[0]), frm, to, until)
        elif term in CUT:
            self.refuse(term, where, CUT[term])
        else:
            self.refuse(f"{term} as a mover", where, "a gate moves nothing: a line, a take, a use, a death or "
                        "another quest's stage moves a stage")

    def zone(self, at: str) -> str:
        """The arrival's trigger box at a place, or at one of the record's own refs (a tablet, a landing)."""
        zone = f"zone.{self.qid.rsplit('.', 1)[-1]}.{at.rsplit('.', 1)[-1] if at in self.rows else at}"
        self.zones[zone] = at
        return zone

    def kind(self, k: str, where: str) -> str:
        if k not in KINDS:
            self.refuse("kind of item", where, f"{k} is no kind of tools/questform/item_kinds.json: {', '.join(KINDS)}")
        self.kinds.add(k)
        return k

    def closes_at(self, o: dict, done: list[int]) -> list[int]:
        """The stages that complete an objective. Leaving its stage completes it, but for an objective whose record says
        it is complete at this quest's stage N (`completeWhen: questStage: [this quest, ≥, N]`) where N is one of the
        stage's next stages: a step below N on the way there (stage 26, the jar paid for and still in the pack) leaves it
        open, and it completes at N or at whichever stage at or past N the quest reaches from that step."""
        cw = o.get("completeWhen") or {}
        q = cw.get("questStage") if isinstance(cw, dict) else None
        if not (isinstance(q, list) and len(q) == 3 and q[0] == self.qid and q[1] in ("≥", ">=") and q[2] in done):
            return done
        n, out, seen, todo = q[2], {x for x in done if x >= q[2]}, set(), [x for x in done if x < q[2]]
        while todo:
            x = todo.pop()
            if x in seen:
                continue
            seen.add(x)
            for y in (self.stage_of.get(x, {}).get("successors") or []) + (self.stage_of.get(x, {}).get("failForward") or []):
                to = y["to"]
                if self.stage_of.get(to, {}).get("ending") in ("complete", "failed"):
                    continue
                (out.add(to) if to >= n else todo.append(to))
        return sorted(out)

    def _trigger(self, kind, ref, frm, to, until=None):
        self.triggers.append({"kind": kind, "ref": ref, "prerequisite": frm, "sets": to}
                             | ({"until": int(until)} if until is not None else {}))

    def scan(self, c, where):
        """Refuse any term of a condition the form never carries (an objective's own completion test)."""
        term, a = _one(c)
        if term in ("all", "any"):
            for kid in _args(a):
                self.scan(kid, where)
        elif term == "not":
            self.scan(_args(a)[0], where)
        elif term in CUT:
            self.refuse(term, where, CUT[term])

    # -- actions -----------------------------------------------------------------------------------------------
    def results(self, acts, where) -> list[dict]:
        out = []
        clear = False                           # a fade to black is faded back in at the end of the stage's results
        for act in acts or []:
            if "endingScene" in act:            # the ending scene: the fade, its switches behind it, its messages
                out.append({"do": "fade", "to": "black"})
                out += self.results(act.get("before") or [], where)
                out += [{"do": "show_message", "text": m} for m in act.get("messages") or []]
                clear = True
                continue
            term, a = _one(act)
            a = _args(a)
            if term in DROPPED:
                continue
            if term == "setFlag":
                out.append({"do": "set_number", "number": a[0], "value": 1 if _on(a) else 0})
            elif term == "addCounter":
                out.append({"do": "add_number", "number": a[0], "value": int(a[1])})
            elif term in ("changeStanding", "changeSettlementStanding"):
                out.append({"do": "add_number", "number": f"standing.{a[0]}", "value": int(a[1])})
            elif term == "changeDisposition":
                if not 0 < abs(int(a[1])) <= REGARD:
                    self.refuse("changeDisposition", where, f"regard is Skyrim's relationship rank, -{REGARD} to "
                                f"{REGARD}: change it by 1 to {REGARD} (4 is as far as it goes)")
                out.append({"do": "change_regard", "ref": self.use(a[0], where), "by": int(a[1])})
            elif term == "giveOwnership":
                out.append({"do": "give_ownership", "ref": self.use(a[0], where)})
            elif term in ("enableRef", "disableRef"):
                out.append({"do": "switch_on" if term == "enableRef" else "switch_off", "ref": self.use(a[0], where)})
            elif term == "moveRef":
                self.refuse("moveRef", where, "nobody is moved for a quest, the player included: place the person "
                            "where they are needed, or switch one placement off and another on away from the player")
            elif term == "movePlayer":          # behind a fade, to a marker of the record (blocks.md, "Designed, not built")
                out.append({"do": "move_player", "to": self.use(a[0], where)})
            elif term == "movePerson":
                out.append({"do": "move_to", "ref": self.use(a[0], where), "to": self.use(a[1], where), "side": 0})
            elif term == "takeKind":
                out.append({"do": "take_kind", "kind": self.kind(a[0], where), "count": int(a[1]) if len(a) > 1 else 1})
            elif term == "setDoorAccess" and a[1] in ("locked", "unlocked"):
                out.append({"do": "lock_door" if a[1] == "locked" else "unlock_door", "ref": self.use(a[0], where)})
            elif term in ("giveGold", "takeGold"):
                out.append({"do": "give_gold" if term == "giveGold" else "take_gold", "amount": int(a[0])})
            elif term in ("giveItem", "takeItem"):
                out.append({"do": "give_item" if term == "giveItem" else "take_item", "item": self.item(a[0], where),
                            "count": int(a[1]) if len(a) > 1 else 1})
            elif term == "setFactionRank":
                out.append({"do": "set_rank", "faction": a[0], "rank": int(a[1])})
            elif term in ("grantAbility", "removeAbility"):
                if len(a) < 2 or not a[1]:
                    self.refuse(term, where, "name the spell as the player will see it: [<its form key>, <name>]")
                else:
                    self.spell_names[a[0]] = a[1]
                out.append({"do": "teach_spell" if term == "grantAbility" else "forget_spell", "spell": a[0]})
            elif term == "learnPower":          # a tree's communion: the word wall's look, then the power (blocks.md)
                if len(a) < 2 or not a[1]:
                    self.refuse(term, where, "name the power as the player will see it: [<its form key>, <name>]")
                else:
                    self.spell_names[a[0]] = a[1]
                out.append({"do": "learn_power", "spell": a[0]})
            elif term in ("grantPerk", "removePerk"):
                if len(a) < 2 or not a[1]:
                    self.refuse(term, where, "name the perk as the player will see it: [<its form key>, <name>]")
                else:
                    self.perk_names[a[0]] = a[1]
                out.append({"do": "add_perk" if term == "grantPerk" else "remove_perk", "perk": a[0]})
            elif term == "grantMapMarker":
                out.append({"do": "mark_on_map", "ref": self.use(a[0], where)})
            elif term == "setBounty":
                out.append({"do": "set_bounty", "faction": a[0], "amount": int(a[1])})
            elif term == "openRecipe":
                if len(a) < 3 or not a[2]:
                    self.refuse(term, where, "openRecipe is [<item>, <forge|cookpot|tanning|smelter>, [[<item>, <count>], ...]]")
                else:
                    out.append({"do": "open_recipe", "item": a[0], "at": a[1],
                                "needs": [{"item": n[0], "count": int(n[1])} for n in a[2]]})
            elif term == "learnIngredient":
                out.append({"do": "learn_ingredient", "item": a[0]})
            elif term == "giveHome":
                out.append({"do": "own_room", "cell": place_key(a[0]) or a[0]})
            elif term == "giveAlly":            # a called ally: two powers, one that brings the person, one that sends them home
                if len(a) != 3 or not all(a):
                    self.refuse(term, where, "giveAlly is [<person>, <the calling power's name>, <the sending power's name>]")
                else:
                    out.append({"do": "give_ally", "ref": self.use(a[0], where), "call": a[1], "dismiss": a[2]})
            elif term == "raiseSkill":
                sk = skill_of(str(a[0]))
                if sk is None:
                    self.refuse(term, where, f"{a[0]} is no Skyrim skill and maps to none: name one of the form's skills")
                else:
                    out.append({"do": "raise_skill", "skill": sk, "by": int(a[1])})
            elif term == "expel":
                out.append({"do": "leave_faction", "faction": a[0]})
            elif term == "joinFaction":         # the player made one of a camp's own (its town faction is its people's ally)
                out.append({"do": "join_faction", "faction": place_group(a[0])})
            elif term in ("makeEnemy", "makePeace"):
                out.append({"do": "make_enemy" if term == "makeEnemy" else "make_peace",
                            "faction": place_group(a[0])})
            elif term == "showMessage":
                out.append({"do": "show_message", "text": a[0]})
            elif term == "fadeToBlack":
                out.append({"do": "fade", "to": "black"})
                clear = True
            elif term == "fightToYield":        # a fight the person gives up when badly hurt; `yielded` moves on from it
                out.append({"do": "fight_to_yield", "ref": self.use(a[0], where)})
            elif term == "killNpc":
                out.append({"do": "kill", "ref": self.use(a[0], where)})
            elif term == "speakerHostile":      # a line's only: its speaker attacks the player (the rules refuse it on a stage)
                out.append({"do": "speaker_hostile"})
            elif term == "setPlayerName":
                out.append({"do": "character_menu"})
            elif term == "showChoice":
                out.append(self.choice(act["showChoice"], where))
            elif term == "setStage" and a[0] == self.qid:
                out.append({"do": "set_stage", "stage": int(a[1])})
            elif term == "setStage":
                out.append({"do": "start_quest", "quest": a[0], "stage": int(a[1])})
            else:
                self.refuse(term, where, HINT_OWED if term in OWED_BLOCKS else CUT.get(term, HINT_OTHER))
        if clear:
            out.append({"do": "fade", "to": "clear"})
        return out

    def choice(self, c: dict, where) -> dict:
        """A message box's choice: one button per case, each with its own gates; a button whose `when` is an
        `any` is one button per case, each case also holding the opposite of the cases before it, so no two of
        them show at once (conditions are only ever AND-ed: blocks.md)."""
        buttons = []
        for b in c.get("buttons") or []:
            w = b.get("when")
            cases = [w] if w is None or _one(w)[0] != "any" else _args(_one(w)[1])
            before: list[dict] = []
            for case in cases:
                gates = [] if case is None else self.gate(case, where)
                buttons.append({"label": b["label"], "stage": int(b["sets"]), "conditions": before + gates})
                if len(cases) > 1:
                    if len(gates) != 1:
                        self.refuse("showChoice any", where, "each case of a button's 'any' is one test")
                        continue
                    before = before + [_opposite(gates[0])]
        return {"do": "choice", "text": c["text"], "buttons": buttons}

    # -- the whole quest ---------------------------------------------------------------------------------------
    def start(self):
        q = self.rec
        first = q.get("start") or (self.stage_ids[0] if self.stage_ids else 0)
        sw = q.get("startWhen")
        if sw is None:
            if any(True for _ in self._started_by()):    # another quest's setStage of it: its start_quest result
                return {"by": "start_quest", "stage": first}
            if q.get("opening"):                # the game's opening: a new game wakes at this place ref, and starts it
                fk = place_key(q["opening"])
                if fk is None:
                    self.refuse("opening", "the quest", f"{q['opening']} is no ref of a drafted place")
                    return {"by": "game", "stage": first}
                return {"by": "game", "stage": first, "opening": fk}
            if q.get("start") is not None:      # a first stage and nothing that starts it: running from a new game
                return {"by": "game", "stage": first}
            self.refuse("start", "the quest", "the record does not say how the quest starts: a startWhen, or "
                        "another quest's setStage of it")
            return {"by": "game", "stage": first}
        term, a = _one(sw)
        a = _args(a)
        if term in ("questStage", "stageEverReached"):
            n = a[2] if term == "questStage" else a[1]
            return {"by": "quest_stage", "quest": a[0], "quest_stage": int(n), "stage": first}
        if term in ("topicHeardFrom", "hasItem", "any", "all", "not"):   # a quest found at its site: a take or a death
            self.mover(sw, 0, first, "startWhen")
            return {"by": "game", "stage": 0}
        self.refuse(term, "startWhen", CUT.get(term, HINT_OTHER))
        return {"by": "game", "stage": first}

    def _started_by(self):
        rows = self.w.query("SELECT a.list_id FROM action a JOIN action_arg x ON x.list_id = a.list_id AND x.ord = a.ord "
                            "AND x.arg_ord = 0 WHERE a.term = 'setStage' AND x.value = ?", self.qid)
        for r in rows:
            for s in self.w.query("SELECT quest_id, id FROM quest_stage WHERE on_enter = ?", r["list_id"]):
                if s["quest_id"] != self.qid:
                    yield s["quest_id"], s["id"]

    def compile(self) -> dict | None:
        q = self.rec
        if not self.stage_ids:
            self.refuse("stages", "the quest", "the record has no stages")
            return None
        start = self.start()
        endings = {e["id"]: e for e in q.get("endings") or []}
        stages, objectives = [], []
        if start["by"] == "game" and start["stage"] == 0 and 0 not in self.stage_of:
            stages.append({"number": 0, "shown": False, "journal": None, "ending": "none", "results": []})
        for s in q["stages"]:
            n, where = s["id"], f"stage {s['id']}"
            res = self.results(s.get("onEnter"), where)
            if s.get("endingId") in endings:
                e = endings[s["endingId"]]
                res += self.results(e.get("world"), f"{where} ending {e['id']}")
                res += self.results(e.get("rewards"), f"{where} ending {e['id']}")
            hidden = bool(s.get("hidden"))
            stages.append({"number": n, "shown": not hidden, "journal": s.get("journalText"),
                           "ending": {"complete": "completed", "failed": "failed"}.get(s.get("ending"), "none"),
                           "results": res})
            for i, succ in enumerate(s.get("successors") or []):
                self.mover(succ["when"], n, succ["to"], f"{where} successor to {succ['to']}", until=succ.get("until"))
                if succ.get("message") and "sequenceWrong" in succ["when"]:     # shown at every wrong strike
                    self.sequences[tuple(succ["when"]["sequenceWrong"])]["message"] = succ["message"]
            for ff in s.get("failForward") or []:
                self.mover(ff["when"], n, ff["to"], f"{where} fail-forward to {ff['to']}", fail=True,
                           until=ff.get("until"))
            # an objective is done when the quest leaves its stage, by a successor or a fail-forward; an ending is
            # never named (it closes every objective)
            done = sorted({x["to"] for x in (s.get("successors") or []) + (s.get("failForward") or [])
                           if self.stage_of.get(x["to"], {}).get("ending") not in ("complete", "failed")})
            for i, o in enumerate(s.get("objectives") or []):
                ow = f"{where} objective {o['id']}"
                done_o = self.closes_at(o, done)
                kept = sorted(x for x in done if x not in done_o)   # steps it stays open through: shown there too
                self.scan(o.get("completeWhen") or {"all": []}, ow)
                target = o.get("target")
                if not target or target == "none":
                    self.refuse("objective target", ow, "every objective names the person, thing, door or marker "
                                "its marker points at")
                if not o.get("objectiveText"):
                    self.refuse("objective text", ow, "write the objective's words (objectiveText)")
                targets = [t.strip() for t in (target or "").split(",") if t.strip() and t.strip() != "none"]
                objectives.append({"number": n + i, "text": o.get("objectiveText") or o["id"], "shown_at": [n] + kept,
                                   "completed_at": done_o, "targets": [self.use(t, ow) for t in targets]})
        objectives = _merged(objectives)
        for npc in sorted(set(self.death_moves) & set(self.must_live)):
            at = self.must_live_at.get(npc, set())
            lo, hi = min(at), max(at)
            if any(lo <= s <= hi for s in self.death_moves[npc]) or min(self.death_moves[npc]) < lo:
                self.refuse("death both ways", f"ref {npc}", "a person's death fails the quest (who must live) up to a "
                            "stage and may move it on only from the stage after; never both at one stage")
        self._held(stages)
        self._in_sight()
        lines = self.lines(q)
        triggers = [{"id": f"{t['kind']}.{t.get('ref') or t['quest']}"
                           f"{'@' + str(t['quest_stage']) if 'quest_stage' in t else ''}.{t['prerequisite']}-{t['sets']}", **t}
                    for t in self._one_per_ref(start)]
        triggers += [self.casts[n] for n in sorted(self.casts)]
        for p in self.rec.get("placements") or []:      # an arrival that is only counted, whether or not the quest is on it
            if p.get("arrivalSets"):
                zone = self.zone(p["ref"])
                triggers.append({"id": f"arrive.{zone}.counted", "kind": "arrive", "ref": zone, "number": p["arrivalSets"]})
        for things, seq in self.sequences.items():
            if "sets" not in seq:
                self.refuse("sequenceWrong", f"sequence {things[0]}", "a wrong strike's stage needs the sequence struck right")
                continue
            triggers.append({"id": f"sequence.{things[0]}.{seq['prerequisite']}-{seq['sets']}", "kind": "sequence",
                             "refs": list(things), "prerequisite": seq["prerequisite"], "sets": seq["sets"]}
                            | {k: seq[k] for k in ("wrong", "message") if k in seq})
        kind = q["group"] if q["group"] in ("main", "faction") else "minor"
        must_live = self.windows(stages, start, kind)
        self._unable_to_start(lines, must_live, start, stages)
        refs = self.refs()
        for t in triggers:
            if t["kind"] == "death" and t["ref"] in self.kill_choice:
                t["choice"] = True
        if self.refused:
            return None
        form = {"version": 1,
                "quest": {"id": q["id"], "editor_id": f"ARG_{q['code']}", "name": q["title"],
                          "kind": kind, "start": start},
                "stages": stages, "objectives": objectives, "refs": refs, "lines": lines, "triggers": triggers,
                "must_live": must_live}
        if q.get("waitsForPlace"):      # only its start is written: it rests at its last stage until that place is built
            form["quest"]["waits_for_place"] = q["waitsForPlace"]
        self._until(form)
        names, texts = self.item_names(form)
        names |= self.spell_names | self.perk_names
        if names:
            form["names"] = names
        if texts:
            form["texts"] = texts
        if self.kinds:
            form["kinds"] = {k: KINDS[k]["items"] for k in sorted(self.kinds)}
            form["names"] = {i: n for k in form["kinds"].values() for i in k if (n := self._any_name(i))} | form.get("names", {})
        places = self.places(refs)
        if places:
            form["places"] = places
        rumours = self.rumours()
        if rumours:
            form["rumours"] = rumours
        if self.refused:
            return None
        return form

    # -- a rumour: a place person who is not in the cast points at the quest while it can start (talk-write rule 6) ---
    def rumours(self) -> list[dict]:
        out = []
        for i, r in enumerate(self.rec.get("rumours") or []):
            where = f"rumour {i + 1}"
            src = NW_PLACES.parent / "sources" / "people" / f"{r.get('place')}.json"
            people = {p["id"] for p in json.loads(src.read_text())["people"]} if src.exists() else set()
            if r.get("person") not in people:
                self.refuse("rumour person", where, f"{r.get('person')} is not a person of {r.get('place')}'s people "
                            "source: name a place person by id")
                continue
            if not (r.get("text") or "").strip():
                self.refuse("rumour text", where, "write the rumour line (talk-write rule 6)")
                continue
            out.append({"place": r["place"], "person": r["person"], "text": r["text"].strip()})
        return out

    # -- a trigger that would come late closes when the step it replaces does --------------------------------------
    def _until(self, form):
        """A death, take or use trigger the quest can pass while it is still open (rules.late_triggers) applies only
        while the step it stands for is open: it closes (`until`) at the lowest other stage its prerequisite moves to,
        unless the record states its own `until`. One that is still late is refused."""
        late = rules.late_triggers(rules.Form(form))
        if not late:
            return
        exits = {s["id"]: {x["to"] for x in (s.get("successors") or []) + (s.get("failForward") or [])}
                 for s in self.rec["stages"]}
        for t in form["triggers"]:
            if t["id"] in late and "until" not in t:
                ex = sorted(x for x in exits.get(t["prerequisite"], ()) if x != t["sets"] and x > t["prerequisite"]
                            and self.stage_of.get(x, {}).get("ending") not in ("complete", "failed"))
                if ex:
                    t["until"] = ex[0]
        for tid, n in sorted(rules.late_triggers(rules.Form(form)).items()):
            self.refuse("late trigger", f"trigger {tid}", f"it can still fire at stage {n}, after the step it stands "
                        "for: state the stage from which it no longer fires (`until` on its successor or fail-forward)")

    # -- a thing taken in someone's sight: on the take trigger of the same thing ----------------------------------
    def _in_sight(self):
        """`takenInSight: [thing, person]` rides on the take the same stages have (`hasItem: [thing, 1]`): one event, two
        outcomes, so the take carries `seen` {by, sets, until}, and both close at their `until`."""
        for ref, rows in self.in_sight.items():
            where, ask = rows[0]["where"], {(r["by"], r["sets"], r["until"]) for r in rows}
            takes = [t for t in self.triggers if t["kind"] == "take" and t["ref"] == ref]
            frm = {t["prerequisite"] for t in takes}
            if len(ask) != 1 or rows[0]["until"] is None or not {r["prerequisite"] for r in rows} <= frm:
                self.refuse("takenInSight", where, "one person, one stage and one `until` for the thing, on stages that each "
                            "also move by hasItem of the same thing")
                continue
            by, sets, until = ask.pop()
            for t in takes:
                t["seen"] = {"by": by, "sets": sets, "until": until}

    # -- a thing already held: the take trigger's stage checks the count as it begins ----------------------------
    def _held(self, stages):
        """A take trigger moves the quest only when the thing is taken while it is open; a player who already holds it
        as its prerequisite stage begins is moved on by that stage's own result (set_stage if_held). So is a player who
        has read a thing whose reading is counted (`readSets`), or come to a spot whose arrival is (`arrivalSets`), before
        its stage waits for it (set_stage if_number)."""
        by = {s["number"]: s for s in stages}
        counted = {self.use(p["ref"], "readSets"): p["readSets"] for p in self.rec.get("placements") or [] if p.get("readSets")}
        counted |= {self.zone(p["ref"]): p["arrivalSets"] for p in self.rec.get("placements") or [] if p.get("arrivalSets")}
        for t in self.triggers:
            if t["kind"] in ("use", "arrive") and t["ref"] in counted and t["prerequisite"] in by:
                row = {"do": "set_stage", "stage": t["sets"], "if_number": counted[t["ref"]]}
                if row not in by[t["prerequisite"]]["results"]:
                    by[t["prerequisite"]]["results"].append(row)
            if t["kind"] == "take" and t["prerequisite"] in by:
                r = self.rows.get(t["ref"])
                item = t["ref"] if r is None or self.unique(t["ref"]) else r["base"]
                row = {"do": "set_stage", "stage": t["sets"], "if_held": item}
                if row not in by[t["prerequisite"]]["results"]:
                    by[t["prerequisite"]]["results"].append(row)

    # -- one trigger of a kind on a ref ------------------------------------------------------------------------
    def _one_per_ref(self, start) -> list[dict]:
        """A ref carries one trigger of a kind (a placed thing may also be taken towards a second stage: the builder
        puts that take on the thing itself). Two that set one stage are one trigger: the one with the lower
        prerequisite, when every way to the other's passes it (it is open whenever either is); otherwise refused, as
        any other pair is: the record must say it one way."""
        succ = {}
        for s in self.rec["stages"]:
            succ[s["id"]] = {x["to"] for x in (s.get("successors") or []) + (s.get("failForward") or [])}
        if start["stage"] not in succ:
            succ[start["stage"]] = {t["sets"] for t in self.triggers if t["prerequisite"] == start["stage"]}

        def passes(lo, hi) -> bool:       # every way from the start to `hi` passes `lo`
            if lo == start["stage"]:
                return True
            seen, todo = {start["stage"]}, [start["stage"]]
            while todo:
                n = todo.pop()
                for m in succ.get(n, ()):
                    if m != lo and m not in seen:
                        seen.add(m)
                        todo.append(m)
            return hi not in seen
        out = []
        for t in self.triggers:
            same = [x for x in out if x["kind"] == t["kind"] and x.get("ref") is not None and x.get("ref") == t.get("ref")
                    and (t["kind"] != "take" or x["sets"] == t["sets"])]
            if not same:
                out.append(t)
                continue
            x = same[0]

            lo, hi = sorted((x, t), key=lambda y: y["prerequisite"])
            if x["sets"] == t["sets"] and passes(lo["prerequisite"], hi["prerequisite"]):
                out[out.index(x)] = lo
            else:
                self.refuse("trigger", f"ref {t['ref']}", f"two {t['kind']} triggers (stage {x['prerequisite']} to "
                            f"{x['sets']}, stage {t['prerequisite']} to {t['sets']}): a ref carries one trigger of a "
                            "kind; let one take, use or death move the quest, and the stage it sets decide the rest")
                out.append(t)
        return out

    # -- who must live, and when -------------------------------------------------------------------------------
    def windows(self, stages, start, kind) -> list[dict]:
        """A who-must-live row holds over the stages whose fail-forwards name the person, never before the quest's
        first shown stage (a quest still hidden has not begun for the player). `from` and `to` are written only
        where they narrow the quest's own span."""
        shown = sorted(s["number"] for s in stages if s["shown"] and s["ending"] == "none")
        live = sorted(s["number"] for s in stages if s["ending"] == "none")
        first = shown[0] if shown else (live[0] if live else start["stage"])
        out = []
        for r, n in sorted(self.must_live.items()):
            at = sorted(self.must_live_at.get(r, set()))
            row = {"ref": r, "fail_stage": n, "main_message": kind != "minor"}
            lo, hi = max(at[0], first), at[-1]
            # the guard is "stage `from` done": open at the latest stage every way to the window passes, never at a
            # stage one way skips (a trade pick among several)
            lo = max(max((c for c in self._dominators(start, at) if c <= lo), default=first), first)
            if lo > start["stage"]:
                row["from"] = lo
            if live and hi < live[-1]:
                row["to"] = hi
            out.append(row)
        return out

    def _dominators(self, start, at) -> set:
        """The stages every way from the start to each stage of `at` passes (the start counts as passed)."""
        succ = {}
        for s in self.rec["stages"]:
            succ[s["id"]] = {x["to"] for x in (s.get("successors") or []) + (s.get("failForward") or [])}
        if start["stage"] not in succ:
            succ[start["stage"]] = {t["sets"] for t in self.triggers if t["prerequisite"] == start["stage"]}

        def reach(skip) -> set:
            seen, todo = {start["stage"]}, [start["stage"]]
            while todo:
                for m in succ.get(todo.pop(), ()):
                    if m != skip and m not in seen:
                        seen.add(m)
                        todo.append(m)
            return seen
        out = {start["stage"]}
        for c in set(succ) | {x for v in succ.values() for x in v}:
            if c != start["stage"] and not (set(at) - {c}) & reach(c):
                out.add(c)
        return out

    def _unable_to_start(self, lines, must_live, start, stages):
        """A who-must-live person dead before the quest is shown leaves it unable to start, saying nothing: every line
        that moves the quest on from its hidden start stage is gated on that person being alive."""
        hidden = next((s for s in stages if s["number"] == start["stage"] and not s["shown"]), None)
        if hidden is None:
            return
        for m in must_live:
            if m.get("from", start["stage"]) <= start["stage"]:
                continue
            for ln in lines:
                if ln["first_stage"] <= start["stage"] <= ln["last_stage"] and \
                        any(r["do"] == "set_stage" for r in ln["results"]):
                    g = {"is": "alive", "ref": m["ref"]}
                    if g not in ln["conditions"]:
                        ln["conditions"].append(g)

    # -- lines -------------------------------------------------------------------------------------------------
    def _written(self, code):
        return written_lines(code)

    def lines(self, q) -> list[dict]:
        """One line per stage window of each topic: a line that moves a stage carries its successor's gates; a stage
        whose movers are all gated has no ungated copy, only the record's own fallback (its written `fail` info, else
        the topic's `fallback` gist), which a check of skill or gold must have. A topic's `when` gates all its lines."""
        written = self._written(q["code"])
        rows = [dict(t) for t in q.get("topics") or []]
        have = {(t["id"], t["person"]) for t in rows}
        self._core_first(rows)
        for (topic, npc, frm) in self.movers:
            if (topic, npc) not in have:
                lab = self.w.query("SELECT label FROM topic WHERE id = ?", topic)
                rows.append({"id": topic, "person": npc, "stages": [frm],
                             "label": lab[0]["label"] if lab else topic, "intent": lab[0]["label"] if lab else topic})
                have.add((topic, npc))
            else:
                row = next(t for t in rows if (t["id"], t["person"]) == (topic, npc))
                if frm not in (row.get("stages") or []):
                    row["stages"] = sorted(set(row.get("stages") or []) | {frm})
        self.people = {}
        for t in rows:
            self.people.setdefault(t["id"], set()).add(t["person"])
        # an exchange in order (blocks.md: core exchange first): a topic the record or its written line names as a
        # reply is offered only as an answer to that line, never as a topic of its own
        replies = {r for v in written.values() for info in v["infos"] for r in info.get("replies", [])} | \
            {r for t in rows for r in t.get("replies") or []}
        order = sorted(set(self.stage_ids) | {0})
        # an optional step in a chain (blocks.md: core exchange first): a reply gated on what the player holds whose own
        # replies the line before also offers (the report, the jar if carried, then the choice). As Bethesda pairs a
        # topic's responses, each later step is said two ways: once the optional step is said (a number it sets, which
        # the line before resets), and when its gate does not hold; so the optional step alone follows the line before
        by_row = {(t["id"], t["person"]): t for t in rows}
        after_opt, opt_flag, resets = {}, {}, {}
        for t in rows:
            for r in t.get("replies") or []:
                o = by_row.get((r, t["person"]))
                if not o or not o.get("when"):
                    continue
                later = [x for x in o.get("replies") or [] if x in (t.get("replies") or [])]
                if not later:
                    continue
                g = self.gate(o["when"], f"topic {r} (an optional step)")
                if len(g) != 1:
                    self.refuse("optional step", f"topic {r}", "an optional step in a chain has one gate that the player "
                                "meets or not (hasItem, goldAtLeast, a skill, a flag): the steps after it are said when it "
                                "does not hold")
                    continue
                flag = f"chain.{r.split('.', 1)[-1]}"
                opt_flag[(r, t["person"])] = flag
                resets.setdefault((t["id"], t["person"]), set()).add(flag)
                for x in later:
                    other = {**g[0], "op": {"=": "!=", "!=": "=", "<": ">=", ">=": "<", ">": "<=", "<=": ">"}[g[0]["op"]]} \
                        if g[0]["is"] == "number_compare" else {**g[0], "not": not g[0].get("not", False)}
                    after_opt[(x, t["person"])] = (flag, other)
        out, ids_of = [], {}
        for t in rows:
            topic, npc = t["id"], self.use(t["person"], f"topic {t['id']}")
            where = f"topic {topic} ({npc})"
            when = self.gate(t["when"], where) if t.get("when") else []
            text, prompt, ok, answers = self._text(written, t)
            answers = answers + [r for r in t.get("replies") or [] if r not in answers]
            kind = "answer" if topic in replies else {"greeting": "greeting", "speaks-first": "topic"}.get(
                t.get("kind"), "topic")
            base = {"speaker": npc, "kind": kind, "prompt": None if kind == "greeting" else prompt, "text": text,
                    "written": ok, "answers": answers}
            if t.get("core"):     # a line of the person's core exchange (blocks.md: core exchange first)
                base["core"] = True
            if t.get("leads"):    # the person takes the initiative here: a speaks-first line or a greeting opens it
                base["leads"] = True
            if t.get("passing"):  # a speaks-first line with nothing to follow: said in passing (a threat before a fight)
                base["passing"] = True
            made, fall = [], []
            st = sorted(t.get("stages") or [])
            plain = [s for s in st if (topic, npc, s) not in self.movers]
            for s in st:
                moves = self.movers.get((topic, npc, s), [])
                for to, gates in moves:
                    made.append({**base, "conditions": when + gates, "results": [{"do": "set_stage", "stage": to}],
                                 "first_stage": s, "last_stage": s})
                if moves and all(g for _, g in moves):
                    fall.append((s, s, [when + g for _, g in moves]))
            for a, b in _runs(sorted(plain), order):
                made.append({**base, "conditions": list(when), "results": [], "first_stage": a, "last_stage": b})
                if when:
                    fall.append((a, b, [when]))
            # what saying the line does besides a stage: its `grants` actions (a bare topic id there grants a topic,
            # which the line's stage window already opens)
            grants = self.results([g for g in t.get("grants") or [] if isinstance(g, dict)], f"{where} grants")
            if (topic, t["person"]) in opt_flag:
                grants = grants + [{"do": "set_number", "number": opt_flag[(topic, t["person"])], "value": 1}]
            grants = grants + [{"do": "set_number", "number": f, "value": 0} for f in sorted(resets.get((topic, t["person"]), ()))]
            for m in made:
                m["results"] = grants + m["results"]
            if (topic, t["person"]) in after_opt:
                flag, ungated = after_opt[(topic, t["person"])]
                made = [x for m in made for x in (
                    {**m, "conditions": m["conditions"] + [{"is": "number_compare", "number": flag, "op": "=", "value": 1}]},
                    {**m, "conditions": m["conditions"] + [ungated]})]
            for a, b, gate_sets in fall:
                hard = any(_bare_hard(gs, gate_sets) for gs in gate_sets)
                fb = self._text(written, t, fail=True)
                if fb is None:
                    if hard:
                        self.refuse("fallback", where, "a check of skill or gold has a line for when it fails: write "
                                    "its `fail` info, or the topic's `fallback` gist")
                    continue
                # said when the line's check fails: every gate but its skill or gold check, or, with neither, but
                # the thing it asks the player to hold
                fails = HARD if any(g["is"] in HARD for gs in gate_sets for g in gs) else FAILS
                soft = [g for g in gate_sets[0] if g["is"] not in fails and g.get("number") not in self.casts
                        and all(_key(g) in {_key(x) for x in gs} for gs in gate_sets)]
                if any({_key(g) for g in soft} == {_key(g) for g in gs} for gs in gate_sets):
                    self.refuse("unsaid line", f"{where} fallback at stage {a}", "the fallback has every gate of the "
                                "line before it, so it is never said: gate the line on a check the player can fail "
                                "(skill, gold, a thing held), or drop the fallback")
                    continue
                ftext, fprompt, fok, fanswers = fb
                made.append({**base, "text": ftext, "written": fok, "answers": fanswers, "prompt": base["prompt"],
                             "conditions": soft, "results": [], "first_stage": a, "last_stage": b})
            # a check shows on the prompt as Skyrim's do; its fallback (the same prompt) shares the label
            want = sorted({c for m in made for c in rules.checks(m["conditions"])}, key=lambda c: (c[0] != "skill", str(c)))
            for m in made:
                if m["prompt"]:
                    m["prompt"] = rules.labelled(m["prompt"], want)
            if t.get("kind") == "speaks-first" and made:     # a quest has one speaks-first line, open at every stage
                # the topic holds: its window from the first held stage to the last, less each stage between that the
                # topic skips (GetStage != n, on the line and on its package), as Skyrim gates a line off a stage
                held = {n for m in made for n in order if m["first_stage"] <= n <= m["last_stage"]}
                lo, hi = min(held), max(held)
                skip = [{"is": "stage_is", "quest": self.qid, "stage": n, "not": True}
                        for n in order if lo < n < hi and n not in held]
                # the person's own opening line and nothing else: it leads, and the player's choices answer it
                # (Skyrim's force-greets are Blocking start topics with no player-prompted copy)
                made = [{**made[0], "kind": "speaks_first", "prompt": None, "first_stage": lo, "last_stage": hi,
                         "conditions": made[0]["conditions"] + skip}]
            for i, m in enumerate(made):
                m["id"] = f"{topic}@{npc}#{m['first_stage']}-{m['last_stage']}" + (f".{i}" if len(made) > 1 else "")
                ids_of.setdefault(topic, []).append(m)
            out += made
        for m in out:      # an answer names the answer lines of the same speaker open at an overlapping stage, or,
            # for a line that moves the stage, open at the stage it moves to (its links are offered once it has said it)
            goes = {r["stage"] for r in m["results"] if r.get("do") == "set_stage"}
            m["answers"] = [a["id"] for t in m["answers"] for a in ids_of.get(t, [])
                            if a["speaker"] == m["speaker"] and ((a["first_stage"] <= m["last_stage"]
                            and m["first_stage"] <= a["last_stage"])
                            or any(a["first_stage"] <= g <= a["last_stage"] for g in goes))]
        return [{k: m[k] for k in ("id", "speaker", "kind", "prompt", "text", "written", "conditions", "results",
                                   "first_stage", "last_stage", "answers")} | ({"core": True} if m.get("core") else {})
                | ({"passing": True} if m.get("passing") else {}) | ({"leads": True} if m.get("leads") else {})
                for m in out]

    def _text(self, written, t, fail: bool = False):
        """(words, prompt, written, answers) of a topic's line, or of its fallback (None when the record has none)."""
        w = written.get(f"{t['id']}@{t['person']}") or written.get(t["id"])   # a topic two people answer: one key each
        if w and (w.get("speaker") == t["person"] or len(self.people.get(t["id"], ())) == 1):
            if not fail:
                for i in w["infos"]:
                    if i.get("variant", "main") not in VARIANTS:
                        self.refuse("variant", f"topic {t['id']}", f"the written variant `{i['variant']}` is never "
                                    "said: the form carries a topic's line and its fallback only; give these words "
                                    "a topic of their own with the condition that says when (spoken before, "
                                    "regard, a death)")

            infos = [i for i in w["infos"] if (i.get("variant", "main") == "fail") == fail]
            if infos:
                info = infos[0]
                return " ".join(x.strip() for x in info.get("lines") or []).strip() or t["intent"], info.get("prompt") or t["label"], True, \
                    list(info.get("replies") or [])
        if fail:
            return (t["fallback"], t["label"], False, []) if t.get("fallback") else None
        rows = self.w.query("SELECT words FROM dialogue_line WHERE keys_topic = ? AND speaker = ? AND status = "
                            "'written' ORDER BY id", t["id"], t["person"])
        if rows:
            return rows[0]["words"], t["label"], True, []
        return t.get("intent") or t["label"], t["label"], False, []

    def _caught(self) -> None:
        """A record that promises a fight when the player is caught taking a thing (its `goesWrong`) has it built:
        the thing's owner, or its container's, is a person of a band (`band`: no crime faction, so the owner and
        the band answer a theft they see themselves) or hostile. A person under a place's law only reports a theft to
        that law, which is a bounty and no fight."""
        said = str((self.rec.get("shapeData") or {}).get("goesWrong") or "").lower()
        if not (re.search(r"\b(seen|caught|catch|catches)\b", said) and re.search(r"\b(fight|set on|attack)", said)):
            return
        boxes = {r["container"] for r in self.rows.values() if r["container"]}
        for ref, r in self.rows.items():
            if ref in boxes:      # the container is opened, never taken: its contents are the theft
                continue
            box = self.rows.get(r["container"] or "") if r["kind"] == "thing" else None
            owner = r["owner"] or (box or {}).get("owner")
            o = self.rows.get(owner or "")
            if not (r["kind"] == "thing" and o and o["kind"] == "person"):
                continue
            if not (o.get("band") or o["hostile"]):
                self.refuse("caught", f"placement {ref}", f"goesWrong promises a fight when the player is caught "
                            f"taking it, but its owner {owner} keeps a place's law (a seen theft is a bounty, no "
                            f"fight): give {owner} and the people who fight beside them `band: <a faction id of "
                            "ours>`")

    # -- refs: every row of the record's placements --------------------------------------------------------------
    def _sound(self, ref: str) -> str | None:
        """The sound a named thing makes when it is used (the view's `placements[].base.sound`: a chime)."""
        return next((p["base"].get("sound") for p in (self.rec or {}).get("placements") or []
                     if p.get("ref") == ref and isinstance(p.get("base"), dict)), None)

    def _made_model(self, ref: str) -> str | None:
        """A made model of ours for a new item (the view's `placements[].base.model`, a path under meshes/argonia/ that
        tools.newart.eye and its like build on the machine; quests-on-a-world.md, "Things of ours")."""
        for p in (self.rec or {}).get("placements") or []:
            if p.get("ref") == ref and isinstance(p.get("base"), dict):
                return p["base"].get("model")
        return None

    def _view_word(self, ref: str, field: str) -> str | None:
        """A placement's field the view carries and the database does not (`fightsAs`)."""
        return next((p.get(field) for p in (self.rec or {}).get("placements") or [] if p.get("ref") == ref), None)

    def _enchantment(self, ref: str) -> str | None:
        """An enchantment of the load order's for a new weapon of ours (the view's `placements[].base.enchantment`, a form
        key; quests-on-a-world.md, "Things of ours")."""
        for p in (self.rec or {}).get("placements") or []:
            if p.get("ref") == ref and isinstance(p.get("base"), dict):
                return p["base"].get("enchantment")
        return None

    def refs(self) -> list[dict]:
        for ref, where in sorted(self.used_refs.items()):
            if ref not in self.rows:
                self.refuse("placement", where, f"{ref}: add a placements row (an existing reference by form key, "
                            "or a base and an anchor)")
        self._caught()
        out = []
        for ref in sorted(self.rows):
            r = self.rows[ref]
            where = f"placement {ref}"
            cast = _cast_actor(r["place"], ref) if r["kind"] == "person" and r["place"] and not r["form_key"] else None
            if cast:      # the place's own person, cast as the quest's (quests-on-a-world.md §4): its built actor
                placement = {"existing": cast}
            elif r["form_key"]:
                placement = {"existing": r["form_key"]}
            else:
                placement = {"base": {"kind": r["base_kind"], "id": form_key_of(r["base"])}}
                model = self._made_model(ref)
                if model:
                    if r["base_kind"] != "template_item":
                        self.refuse("placement", where, f"{ref}: a made model (base.model) goes on a template_item only")
                    if not re.fullmatch(r"argonia/[A-Za-z0-9_/]+\.nif", model):
                        self.refuse("placement", where, f"{ref}: a made model is a path argonia/<path>.nif, not {model!r}")
                    placement["base"]["model"] = model
                ench = self._enchantment(ref)
                if ench:
                    if r["base_kind"] != "template_item" or not re.fullmatch(r"[0-9A-Fa-f]{6}:[^:]+\.es[mpl]", form_key_of(ench)):
                        self.refuse("placement", where, f"{ref}: an enchantment (base.enchantment) is a form key on a "
                                    f"template_item weapon, not {ench!r}")
                    placement["base"]["enchantment"] = form_key_of(ench)
                if sound := self._sound(ref):
                    placement["base"]["sound"] = form_key_of(sound)
                if r["near"] or r["place"]:
                    placement["anchor"] = ({"near": r["near"]} if r["near"] else {"place": r["place"]}) | \
                        {"rule": r["rule"]}
                if r["container"]:
                    placement["container"] = r["container"]
                if r["carried_by"]:
                    placement["carried_by"] = r["carried_by"]
            for box in (r["container"], r["carried_by"], r["owner"] if r["owner"] in self._all_refs() else None):
                if box and box not in self.rows:
                    self.refuse("placement", where, f"{box}: add a placements row for it")
            o = {"id": ref, "kind": r["kind"], "placement": placement, "enabled": bool(r["enabled"])}
            if r["hostile"]:
                o["hostile"] = True
            if (r["kind"] == "person" and r["place"] and not r["form_key"] and _hostile_held(r["place"])
                    and not ((NW_PLACES / r["place"]).is_dir() and _cast_actor(r["place"], r["ref"]))):
                # a person placed in a hostile-held place stands with its people, as Skyrim's bandits share one
                # faction and hold their captives as friends (BanditFaction: CaptiveFaction, dunPrisonerFaction
                # friends): the place's town faction, from its draft
                # (a place with no people has no town faction and nobody to spare; a place not drafted yet has no
                # faction to give, and the form stays unbuilt on the person's `not-placed` until it is)
                if ((NW_PLACES / r["place"] / "formids.json").exists()
                        and (fac := _place_faction(r["place"], "town")) is not None):
                    o["allies"] = [fac]
            elif r.get("band"):
                # a band outside the place's law keeps a law of its own, as Skyrim's caravans and hirelings do
                # (CrimeFactionKhajiitCaravans, MS07BanditFaction: Track Crime, no arrest, attack on sight): the
                # band's faction of ours is its members' crime faction, so a theft one of them sees is a bounty with
                # the band, and the band sets on the thief; the place's law never hears of it
                if r["kind"] != "person" or r["form_key"] or cast or r["hostile"] or r.get("held"):
                    self.refuse("placement", where, f"{ref}: band is for a new person of ours who is not hostile")
                o["crime_faction"] = r["band"]
            elif (r["kind"] == "person" and r["place"] and not r["form_key"] and not cast and not r["hostile"]
                  and (crime := _place_faction(r["place"], "crime")) is not None):
                # a new person at a drafted place keeps that place's law, as its own people do (its crime faction:
                # a murder there is the place's bounty, served by its jail or the Owing), never its template's hold
                o["crime_faction"] = crime
            if r["kill_choice"]:
                self.kill_choice.add(ref)
            if self._view_word(ref, "parent"):  # one marker of ours switches a whole set (blocks.md, a place that changes)
                o["parent"] = self.use(self._view_word(ref, "parent"), where)
                if self._view_word(ref, "parentOpposite"):
                    o["parent_opposite"] = True
            if r["lock_level"]:
                o["lock"] = {"level": r["lock_level"]}
                if r["lock_key"]:
                    o["lock"]["key"] = self.item(r["lock_key"], where)
            if r["owner"]:
                o["owner"] = r["owner"]
            if r["count"]:
                o["count"] = r["count"]
            if r["level"]:
                o["level"] = r["level"]
            if r.get("contents"):
                # a new container's contents, built as our own copy of its base holding exactly these (QuestForm.Contents)
                if r["kind"] != "thing" or r["form_key"]:
                    self.refuse("placement", where, f"{ref}: contents are a new container's, a thing of ours")
                o["contents"] = [{"item": form_key_of(c["item"]), "count": int(c.get("count") or 1)} for c in r["contents"]]
            if r.get("outfit"):
                # "none": no outfit and none of the template's inventory, only the weapons given (bare bones)
                o["outfit"] = "none" if r["outfit"] == "none" else place_key(r["outfit"]) or form_key_of(r["outfit"])
            if r.get("outfit") or r.get("weapons"):
                # with an outfit, the person's own kit; alone, carried beside the template's kit
                o["weapons"] = [place_key(w.strip()) or form_key_of(w.strip()) for w in (r.get("weapons") or "").split(",") if w.strip()]
            fights = self._view_word(ref, "fightsAs")
            if fights:
                # her looks from one person, her class, combat style, spells and perks from another (QuestForm.Person)
                if r["kind"] != "person" or r["form_key"]:
                    self.refuse("placement", where, f"{ref}: fightsAs is for a new person of ours")
                o["fights_as"] = form_key_of(fights)
            if r.get("held"):
                if r["kind"] != "person" or r["form_key"] or r["hostile"]:
                    self.refuse("placement", where, f"{ref}: held is for a new person of ours who does not fight (a captive)")
                o["held"] = True
            if r.get("falls"):
                if r["kind"] != "thing" or r["form_key"] or r["container"] or r["carried_by"]:
                    self.refuse("placement", where, f"{ref}: falls is for a loose thing the quest places in the world")
                o["falls"] = True
            if r.get("picked"):
                if r["kind"] != "thing" or r["base_kind"] != "template_item" or r["container"] or r["carried_by"] or not r.get("place"):
                    self.refuse("placement", where, f"{ref}: picked is for a new item thing of ours placed at a place, picked from a plant")
                o["picked"] = r["picked"]
            if r.get("freed_stage") is not None:
                # a freed captive leaves as her last line ends, behind a fade (the stage that line sets: fadeToBlack, then
                # disableRef her, and enableRef where the story has her next); a walk out of her cage is not built
                self.refuse("placement", where, f"{ref}: freed is retired: the stage her last line sets fades to black and "
                            "switches her off (onEnter: fadeToBlack, disableRef), and on where the story has her next")
            if r.get("waits_from") is not None:
                # a person the player comes back to waits at her post while those stages are open, as Skyrim's quest-givers
                # do (an alias sandbox at a ref on the quest's stage: MG02 Tolfdir, TG01 Brynjolf), whatever her routine
                if r["kind"] != "person" or r.get("held") or r["hostile"]:
                    self.refuse("placement", where, f"{ref}: waits is for a person who talks with the player (not held, not hostile)")
                if r["waits_from"] > r["waits_to"]:
                    self.refuse("placement", where, f"{ref}: waits from stage {r['waits_from']} past stage {r['waits_to']}")
                at = place_key(r["waits_at"]) or (r["waits_at"] if r["waits_at"] in self.rows else None)
                if at is None:
                    self.refuse("placement", where, f"{r['waits_at']}: where {ref} waits is neither a place's own ref "
                                f"(<place>:ref:<id>) nor a placements row")
                o["waits"] = {"from": r["waits_from"], "to": r["waits_to"], "at": at or r["waits_at"]}
            self._moves_about(o, ref, where)
            at = self._at(r)
            if at:
                o["at"] = at
            self._name(o, r)
            text = r["text"] or (self.things.get(ref) or {}).get("text")
            if text:
                o["text"] = text
            out.append(o)
        for zone, place in sorted(self.zones.items()):   # each arrival's trigger box, a marker of the form at the place
            own = place in self.rows
            z = {"id": zone, "kind": "marker", "enabled": True,
                 "placement": {"base": {"kind": "existing_base", "id": ZONE_BASE},
                               "anchor": {"near" if own else "place": place, "rule": "surface"}}}
            if not own and (NW_PLACES / place).is_dir() and (at := spot_at(self.qid, zone, place)):
                z["at"] = at                    # its spot in the place's quests.jsonl, as any other placement's
            out.append(z)
        return out

    def _moves_about(self, o: dict, ref: str, where: str) -> None:
        """What only the view says of a placement that the quest moves about or works again and again: a person's day and
        errands, what a person sells, and a thing's uses (blocks.md, "Designed, not built")."""
        if day := self._view_word(ref, "day"):
            o["day"] = [{"from": d["from"], "to": d["to"], "at": self.use(d["at"], where)} for d in day]
        if errands := self._view_word(ref, "errands"):
            o["errands"] = [{"while": e["while"], "at": self.use(e["at"], where), "hours": e["leftFor"]["hours"],
                             "metres": e["leftFor"]["metres"], "then": self.results(e["then"], f"{where} errand")} for e in errands]
        if uses := self._view_word(ref, "uses"):
            o["uses"] = [{"conditions": self.gate(u["when"], f"{where} use") if u.get("when") else [],
                          "results": self.results(u["does"], f"{where} use")} for u in uses]
        if flag := self._view_word(ref, "readSets"):        # words that can be read: a stone shows them, a book opens by itself
            shows = [] if (self.things.get(ref) or {}).get("kind") == "item" else [{"showMessage": (self.rows[ref].get("text") or (self.things.get(ref) or {}).get("text") or "")}]
            count = self._view_word(ref, "readCounts")
            o["uses"] = [{"conditions": self.gate({"flag": [flag, False]}, f"{where} read"), "results": self.results(
                shows + [{"setFlag": [flag, True]}] + ([{"addCounter": [count, 1]}] if count else []), f"{where} read")}]
            if shows:
                o["uses"].append({"conditions": [], "results": self.results(shows, f"{where} read")})
        if sells := self._view_word(ref, "sells"):
            o["sells"] = list(sells)

    def _any_name(self, i: str) -> str | None:
        got = self.w.query("SELECT name FROM item WHERE id = ?", i)
        return (got[0]["name"] if got else None) or _load_order_name(i) or self._stock_name(i)

    def _all_refs(self):
        return set(self.rows) | set(self.used_refs)

    # -- the names the player sees: a person's, a thing's, a door's and where it leads, a marker's place ------------
    def _name(self, o: dict, r) -> None:
        q = self.w.query
        key = r["form_key"] or r["base"]
        # a place's own thing is named as the place names it: the place owns it, so a renaming there never fails a read-back
        placed = (place_ref_name(r["place"], r["form_key"])
                  if r.get("place") and str(r["form_key"] or "").endswith(NW_PLACES_PLUGIN) else None)
        own = placed or r.get("name") or (self.things.get(o["id"]) or {}).get("name") or self._thing_name(o["id"])
        got = [{"n": own}] if own else None
        if o["kind"] == "person" and not got:
            got = (q("SELECT name AS n FROM npc WHERE id = ?", o["id"])
                   or q("SELECT known_as AS n FROM talker WHERE id = ?", key)
                   or q("SELECT n.name AS n FROM bmv_placement p JOIN bmv_npc n ON n.id = p.npc WHERE p.id = ?", key)
                   or q("SELECT name AS n FROM bmv_npc WHERE id = ?", key))
        elif o["kind"] == "thing" and not got:
            got = (q("SELECT name AS n FROM item WHERE id = ?", key) or q("SELECT name AS n FROM bmv_book WHERE id = ?", key))
        elif o["kind"] == "door":
            got = got or q("SELECT base_name AS n FROM bmv_door WHERE id = ?", key)
            to = self._door_to(key, r)
            if to and to.get("name"):
                o["destination"] = to["name"]
        elif o["kind"] == "marker" and o.get("at") and not got:
            got = [{"n": self._place(o["at"]["cell"]).get("name")}]
        if got and got[0]["n"]:
            o["name"] = got[0]["n"]

    def _thing_name(self, thing_id) -> str | None:
        """A thing's name as another quest's record gives it (a thing two quests place, like a container MQ01 puts
        out for MQ03)."""
        got = self.w.query("SELECT name FROM quest_thing WHERE id = ? AND name IS NOT NULL", thing_id)
        return got[0]["name"] if got else None

    def _place(self, cell) -> dict:
        """A cell as the player knows it: the census's place, named by a placement's `place_name` where it gives one
        (a door's names where it leads)."""
        out = place(self.w, cell)
        own = next((r["place_name"] for r in self.rows.values() if r["place_name"] and r["kind"] != "door"
                    and self._cell(r) == cell), None)
        if own:
            out = {**out, "name": own}
        if out and "interior" not in out:      # a new-world cell the census does not hold: as its spots say
            at = next((a for r in self.rows.values() if (a := self._at(r)) and a["cell"] == cell), None)
            out = {**out, "interior": bool(at and at["interior"])}
        return out

    def _door_to(self, key, r=None) -> dict | None:
        """Where a door leads, as a place: {cell, name, interior, entrance}. A door into a worldspace's persistent cell
        (which has no grid) is named by the cell of the grid square it opens on. The door's own `place_name` names it."""
        if not key:
            return None
        t = self.w.query("SELECT t.cell AS c, t.x, t.y FROM bmv_door d JOIN bmv_door t ON t.id = d.target "
                         "WHERE d.id = ?", key)
        if not t:
            return None
        cell = t[0]["c"]
        out = self._place(cell)
        if out and not out["interior"] and not out.get("name"):
            ws = self.w.query("SELECT worldspace FROM bmv_cell WHERE id = ? AND grid_x IS NULL", cell)
            if ws and t[0]["x"] is not None:
                g = self.w.query("SELECT id FROM bmv_cell WHERE worldspace = ? AND grid_x = ? AND grid_y = ?",
                                 ws[0]["worldspace"], int(t[0]["x"] // 4096), int(t[0]["y"] // 4096))
                if g:
                    out = {**out, "name": self._place(g[0]["id"]).get("name")}
        if r is not None and r.get("place_name"):
            out = {**out, "name": r["place_name"]}
        return {"cell": cell, **out} if out else None

    def _cell(self, r):
        at = self._at(r)
        return at["cell"] if at else None

    def places(self, refs) -> dict:
        """Every cell the form's refs stand in or lead to, as the player knows it: {cell: {name, interior,
        entrance}}. A cell with no name the player could know is refused."""
        cells = {r["at"]["cell"] for r in refs if r.get("at")}
        doors = {}
        for r in refs:
            if r["kind"] == "door":
                to = self._door_to(r["placement"].get("existing"), self.rows[r["id"]])
                if to:
                    doors[to.pop("cell")] = to
        out = {}
        for c in sorted(cells | set(doors)):
            p = self._place(c) if c in cells else doors[c]
            if c in cells and c in doors and not p.get("name"):
                p = doors[c]
            if not p:
                continue
            if not p.get("name"):
                self.refuse("place name", f"cell {c}", "the census names no place for it: give a placement standing "
                            "there its placeName")
                continue
            out[c] = p
        return out

    def item_names(self, form: dict) -> tuple[dict, dict]:
        """The name (and a readable item's words) of every item id the form names that is not a ref: a result's, a
        condition's, a stock thing's base, a lock's key. A thing of any quest's record names it first, then the item
        table."""
        ids = {r["placement"]["base"]["id"] for r in form["refs"]
               if r["placement"].get("base", {}).get("kind") == "item"}
        ids |= {x["item"] for s in form["stages"] for x in s["results"] if "item" in x}
        ids |= {n["item"] for s in form["stages"] for x in s["results"] for n in x.get("needs", [])}
        ids |= {x["if_held"] for s in form["stages"] for x in s["results"] if "if_held" in x}
        for ln in form["lines"]:
            ids |= {x["item"] for x in ln["results"] + ln["conditions"] if "item" in x}
        ids |= {r["lock"]["key"] for r in form["refs"] if r.get("lock", {}).get("key")}
        ids -= {r["id"] for r in form["refs"]}
        names, texts = {}, {}
        for i in sorted(ids):
            th = self.w.query("SELECT name, text FROM quest_thing WHERE id = ? AND (name IS NOT NULL OR text IS NOT "
                              "NULL) ORDER BY quest_id = ? DESC", i, self.qid)
            got = self.w.query("SELECT name FROM item WHERE id = ?", i)
            own = next((t for t in self.rec.get("things") or [] if t.get("id") == i and t.get("name")), None)
            n = ((th[0]["name"] if th else None) or (own["name"] if own else None) or (got[0]["name"] if got else None)
                 or _load_order_name(i) or self._stock_name(i))
            if n:
                names[i] = n
            if th and th[0]["text"]:
                texts[i] = th[0]["text"]
        return names, texts

    def _stock_name(self, key: str) -> str | None:
        """A Bethesda item's name by its editor id in the item table, as the read-back takes it (its master's own names
        lie in string tables neither reads)."""
        from tools.questform import baseindex
        if ":" not in str(key) or not (edid := (baseindex.new_world().get(form_key_of(key)) or {}).get("edid")):
            return None
        got = self.w.query("SELECT i.name FROM item_asset_record a JOIN item i ON i.id = a.item_id WHERE a.ord = 0 AND "
                           "a.value = ? COLLATE NOCASE AND i.name IS NOT NULL ORDER BY a.item_id", edid)
        return got[0]["name"] if got else None

    def _at(self, r):
        if r["place"] and (NW_PLACES / r["place"]).is_dir():
            if str(r["form_key"]).endswith(NW_PLACES_PLUGIN):                  # the place's own ref: where the place's files stand it
                return place_ref_at(r["place"], r["form_key"])
            if r["kind"] == "person" and _cast_actor(r["place"], r["ref"]):
                return cast_at(r["place"], r["ref"])
            return spot_at(self.qid, r["ref"], r["place"])
        if r["cell"] is not None and r["x"] is not None:
            return {"cell": r["cell"], "interior": bool(r["interior"]), "x": r["x"], "y": r["y"], "z": r["z"]}
        if r["form_key"]:
            for sql in ("SELECT p.cell, c.interior, p.x, p.y, p.z FROM bmv_placement p JOIN bmv_cell c "
                        "ON c.id = p.cell WHERE p.id = ?",
                        "SELECT d.cell, c.interior, d.x, d.y, d.z FROM bmv_door d JOIN bmv_cell c "
                        "ON c.id = d.cell WHERE d.id = ?"):
                got = self.w.query(sql, r["form_key"])
                if got:
                    return {**dict(got[0]), "interior": bool(got[0]["interior"])}
        return None


def _hostile_held(place: str) -> bool:
    """A place its own people hold against the player (its law row: no law, hostile), as a bandit camp is."""
    p = db.REPO / "newworld/story/data/db/place_law.jsonl"
    try:
        rows = [json.loads(ln) for ln in p.read_text().splitlines() if f'"{place}"' in ln]
    except OSError:
        return False
    return any(r["place_id"] == place and r["law_id"] == "none" and "hostile" in (r.get("why") or "") for r in rows)


def _place_faction(place: str, kind: str, places: Path = NW_PLACES) -> str | None:
    """A drafted place's faction of a kind (`town`: its people) as a form key of the places' plugin, or None."""
    try:
        local = json.loads((places / place / "formids.json").read_text()).get(f"fact:{kind}")
    except (OSError, ValueError):
        return None
    return None if local is None else f"{local:06X}:{NW_PLACES_PLUGIN}"


GROUP = re.compile(r"(town|guard):([a-z0-9@-]+)")


def place_group(name: str, places: Path = NW_PLACES) -> str:
    """The faction a record writes as `guard:<place>` (its watch) or `town:<place>` (all its people), by its form key
    once the place is drafted; as written while it is not (the rules report it as not placed), and any other id as is."""
    m = GROUP.fullmatch(str(name))
    return (m and _place_faction(m.group(2), m.group(1), places)) or name


# Bethesda's masters keep their names in string tables, which the read-back does not read: their items stay unnamed
LOCALIZED = {"Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"}


def _load_order_name(key: str) -> str | None:
    """The name the game shows for an item of the new world's load order named by its form key (a new-world
    record's items are the load order's own), from the base index; None for any other id."""
    if not re.fullmatch(r"[0-9A-F]{6}:.+\.es[mpl]", str(key)) or key.split(":", 1)[1] in LOCALIZED:
        return None
    from tools.questform import baseindex
    return (baseindex.new_world().get(key) or {}).get("name")


def form_key_of(key: str) -> str:
    """A load-order key as the form names it, `<hex id>:<plugin>`; a record may write it the other way round, as its
    items are named (`Skyrim.esm:027FE8`)."""
    m = re.fullmatch(r"(.+\.(?:esm|esp|esl)):([0-9A-Fa-f]{6,8})", str(key))
    return f"{m.group(2)[-6:].upper()}:{m.group(1)}" if m else key


def place_key(key: str, places: Path = NW_PLACES) -> str | None:
    """A drafted place's own ref named as `<place id>:<its formids.json key>` (`outpost-m13-m65:door:01dock3to4-in`):
    its form key in the places plugin, or None when the key is not of that kind or not allotted."""
    place, _, local = key.partition(":")
    if not local or not (places / place / "formids.json").exists():
        return None
    from tools.places import formids     # every part of the place's form ids (formids.json, formids.1.json, ...)
    got = formids.read(places / place).get(local)
    return None if got is None else f"{got:06X}:{NW_PLACES_PLUGIN}"


def place_ref_name(place: str, form_key: str, places: Path = NW_PLACES) -> str | None:
    """The name a drafted place gives its own ref (its row's `name` in spaces/<space>/refs.jsonl), or None."""
    from tools.places import formids
    if not (places / place).is_dir():
        return None
    ids = formids.read(places / place)
    local = int(form_key.split(":", 1)[0], 16)
    rid = next((k[4:] for k, v in ids.items() if k.startswith("ref:") and v == local), None)
    for f in sorted((places / place / "spaces").glob("*/refs.jsonl")) if rid else []:
        for ln in f.read_text(encoding="utf-8").splitlines():
            row = json.loads(ln) if ln.strip() else {}
            if row.get("id") == rid:
                return row.get("name") or None
    return None


def place_ref_at(place: str, form_key: str, places: Path = NW_PLACES) -> dict | None:
    """Where a drafted place's own ref stands (its row in the place's spaces/<space>/refs.jsonl), as a form's `at`."""
    from tools.places import formids
    ids = formids.read(places / place)
    local = int(form_key.split(":", 1)[0], 16)
    rid = next((k[4:] for k, v in ids.items() if k.startswith("ref:") and v == local), None)
    for f in sorted((places / place / "spaces").glob("*/refs.jsonl")) if rid else []:
        for ln in f.read_text(encoding="utf-8").splitlines():
            row = json.loads(ln) if ln.strip() else {}
            if row.get("id") != rid or len(row.get("pos") or []) != 3:
                continue
            x, y, z = (float(v) for v in row["pos"])
            rz = float((row.get("rot") or [0, 0, 0])[2])
            if f.parent.name == "exterior":
                from tools.newworld import worldspaces
                cell, x, y = worldspaces.exterior(x, y)
                return {"cell": cell, "interior": False, "x": x, "y": y, "z": z, "rz": rz}
            sp = ids.get(f"space:{f.parent.name}")
            return None if sp is None else {"cell": f"{sp:06X}:{NW_PLACES_PLUGIN}", "interior": True,
                                             "x": x, "y": y, "z": z, "rz": rz}
    return None


def _cast_person(place: str, ref: str) -> str | None:
    """The id of the place's person its people source casts as a quest's person (`cast: <ref>`), or None."""
    from tools.places import quest_spots
    row = quest_spots._cast(place, quest_spots.SOURCES).get(ref)
    return row.get("id") if row else None


def _cast_actor(place: str, ref: str, places: Path = NW_PLACES) -> str | None:
    """The form key of the built actor of the place's person cast as a quest's person, or None (not cast, or the
    place not drafted yet)."""
    pid = _cast_person(place, ref)
    try:
        local = json.loads((places / place / "formids.json").read_text()).get(f"actor:{pid}") if pid else None
    except (OSError, ValueError):
        return None
    return None if local is None else f"{local:06X}:{NW_PLACES_PLUGIN}"


_ACTORS: dict[str, dict[int, tuple]] = {}


def _built_actors(plugin: Path) -> dict[int, tuple]:
    """The places plugin's placed people: local form id -> (x, y, z, rz, local id of the cell holding it, whether that
    cell is an interior: no world's children group above it)."""
    key = f"{plugin}:{plugin.stat().st_mtime_ns}" if plugin.exists() else ""
    if key not in _ACTORS:
        import struct
        from tools.argonia_world.esm import Plugin
        out = {}
        for r in Plugin.read(plugin, {"CELL", "WRLD"}).records("ACHR") if key else []:
            x, y, z, _, _, rz = struct.unpack("<6f", r.sub("DATA"))
            cell = next((lab for t, lab in reversed(r.parents) if t in (6, 8, 9)), 0)
            out[r.formid & 0xFFFFFF] = (x, y, z, rz, cell & 0xFFFFFF, not any(t == 1 for t, _ in r.parents))
        _ACTORS[key] = out
    return _ACTORS[key]


def cast_at(place: str, ref: str, places: Path = NW_PLACES) -> dict | None:
    """Where the place's person cast as a quest's person stands: where the built places plugin
    (out/places/plugin/ArgoniaNWPlaces.esp, the main tree's) holds its actor, as the plugin read back holds it; before
    the place is built, their work spot (people.jsonl, moved with the People tool). None where neither is known."""
    return person_at(place, _cast_person(place, ref), places)


def actor_at(form_key: str, places: Path = NW_PLACES) -> dict | None:
    """Where the place's person whose built actor is this form key stands (a record's `formKey: <place>:actor:<person>`)."""
    from tools.places import formids
    local = int(form_key.split(":", 1)[0], 16)
    for d in sorted(p for p in places.iterdir() if (p / "formids.json").exists()):
        who = next((k[6:] for k, v in formids.read(d).items() if k.startswith("actor:") and v == local), None)
        if who:
            return person_at(d.name, who, places)
    return None


def person_at(place: str, person: str | None, places: Path = NW_PLACES) -> dict | None:
    """Where a person of the place stands, as cast_at says."""
    from tools.places import quest_spots
    try:
        ids = json.loads((places / place / "formids.json").read_text())
    except (OSError, ValueError):
        ids = {}
    local = ids.get(f"actor:{person}")
    got = _built_actors(PLACES_ESP).get(local) if local is not None else None
    if got:
        x, y, z, rz, cell, interior = got
        if interior:      # a room of the place's own, or a source cell it carries whole (Helstrom's)
            return {"cell": f"{cell:06X}:{NW_PLACES_PLUGIN}", "interior": True, "x": x, "y": y, "z": z}
        from tools.newworld import worldspaces
        wc, x, y = worldspaces.exterior(x, y)
        return {"cell": wc, "interior": False, "x": x, "y": y, "z": z}
    spot = quest_spots._person_spot(places / place, person)
    if not spot or len(spot["pos"]) != 3:
        return None
    x, y, z = (float(v) for v in spot["pos"])
    if spot["space"] == "exterior":
        from tools.newworld import worldspaces
        cell, x, y = worldspaces.exterior(x, y)
        return {"cell": cell, "interior": False, "x": x, "y": y, "z": z, "rz": 0.0}
    try:
        from tools.places import formids
        local = formids.read(places / place).get(f"space:{spot['space']}")
    except (OSError, ValueError):
        local = None
    if local is None:
        return None
    return {"cell": f"{local:06X}:{NW_PLACES_PLUGIN}", "interior": True, "x": x, "y": y, "z": z, "rz": 0.0}


def spot_at(qid: str, ref: str, place: str, places: Path = NW_PLACES) -> dict | None:
    """The form's `at` of a placement at a new-world place: its row of the place's quests.jsonl (set in the studio's
    Quests layer), or None when it is not placed yet (no row, or a room whose cell has no form id yet). An exterior
    spot names the new world's worldspace as its cell (the builder takes the cell holding x, y); `rz` is its heading."""
    from tools.places import quest_spots
    row = next((r for r in quest_spots.read(places / place) if r.get("id") == quest_spots.spot_id(qid, ref)), None)
    if row is None or len(row.get("pos") or []) != 3:
        return None
    space = row.get("space") or "exterior"
    x, y, z = (float(v) for v in row["pos"])
    if space == "exterior":
        # an exterior spot on an isle is in the isle's worldspace, at its numbers (docs/design/worldspaces.md)
        from tools.newworld import worldspaces
        cell, x, y = worldspaces.exterior(x, y)
        interior = False
    else:
        try:
            from tools.places import formids
            local = formids.read(places / place).get(f"space:{space}")
        except (OSError, ValueError):
            local = None
        if local is None:
            return None
        cell, interior = f"{local:06X}:{NW_PLACES_PLUGIN}", True
    rot = row.get("rot") or [0, 0, 0]
    # a thing fixed by hand on a wall or a trunk has a turn about x or y too, and stays exactly as set
    tilt = {k: float(v) for k, v in zip(("rx", "ry"), rot) if abs(v) > 1e-6} if len(rot) > 2 else {}
    return {"cell": cell, "interior": interior, "x": x, "y": y, "z": z, **tilt, "rz": float(rot[2] if len(rot) > 2 else 0)}


def _merged(objectives) -> list[dict]:
    """One objective for the same words, targets and completion shown at several stages (a branch's twin stages):
    the engine closes each objective on every ending, so each one costs rows."""
    out = []
    for o in objectives:
        twin = next((x for x in out if (x["text"], x["targets"], x["completed_at"]) ==
                     (o["text"], o["targets"], o["completed_at"])), None)
        if twin is None:
            out.append(o)
        else:
            twin["shown_at"] = sorted(set(twin["shown_at"]) | set(o["shown_at"]))
    return out


def _bare_hard(gates, gate_sets) -> bool:

    """A line gated on skill or gold whose failure no other line of the stage catches: no other line's gates are all
    among its own without the skill or gold (the line that haggles when the persuasion fails)."""
    if not any(g["is"] in HARD for g in gates):
        return False
    soft = {_key(g) for g in gates if g["is"] not in HARD}
    return not any(gs is not gates and {_key(g) for g in gs} <= soft for gs in gate_sets)


def _runs(stages, order):
    """Stages grouped into runs that are consecutive in the quest's stage order, as (first, last)."""
    out = []
    for s in stages:
        if out and s in order and out[-1][1] in order and order.index(s) == order.index(out[-1][1]) + 1:
            out[-1] = (out[-1][0], s)
        else:
            out.append((s, s))
    return out


def compile_quest(w: db.World, qid: str) -> tuple[dict | None, list[tuple[str, str, str]]]:
    """A quest's form from its one source (quest_record.load: the new world's YAML view, else the database's rows)."""
    view = quest_record.view_path(qid)
    c = Compiler(w, qid, quest_record.load_yaml(view) if view else None)
    form = c.compile()
    return form, c.refused


def lint_view(w: db.World, path: Path) -> tuple[list[tuple[str, str, str]], list[tuple[str, str, str]]]:
    """A record kept as its YAML view (its places not in the story database yet) compiled as far as it can be:
    (refused, owed). `refused` is every term outside the form's vocabulary and every fault of the record's own; what
    only the built places supply (a placement's form row, a place's name) is left out, and an owed block's term is
    in `owed`, not refused."""
    import yaml
    rec = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    c = Compiler(w, rec["id"], rec)
    try:
        c.compile()
    except Exception as e:                      # a value of the wrong kind stops the compile: the record's fault
        c.refuse("record", "the quest", f"the compile stopped: {type(e).__name__}: {e}")
    rest = [r for r in c.refused if r[0] not in FROM_PLACES]
    owed = [r for r in rest if r[0] in OWED_BLOCKS]
    return [r for r in rest if r[0] not in OWED_BLOCKS], owed


def staged_quests(w: db.World) -> list[str]:
    return [r["quest_id"] for r in w.query("SELECT DISTINCT quest_id FROM quest_stage ORDER BY quest_id")]


def write(form: dict, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / f"{form['quest']['id']}.json"
    p.write_text(json.dumps(form, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p
