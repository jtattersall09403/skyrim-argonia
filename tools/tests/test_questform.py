"""The quest form (tools/questform): the schema, each structural rule on a broken copy of the example, the compiler."""
import json
from pathlib import Path

import pytest

from tools.questform import compile as qc
from tools.questform import rules, validate

EXAMPLE = Path(__file__).resolve().parents[1] / "questform" / "examples" / "opening.json"


def example():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def stage(f, n):
    return next(s for s in f["stages"] if s["number"] == n)


def line(f, i):
    return next(ln for ln in f["lines"] if ln["id"] == i)


def failed_rules(f):
    return {r for r, _ in rules.check(f)}


def test_example_passes():
    assert rules.check(example()) == []


def no_journal(f):
    stage(f, 20)["journal"] = ""


def target_off(f):
    next(r for r in f["refs"] if r["id"] == "npc.example.contact")["enabled"] = False


def switch_beside_speaker(f):
    stage(f, 20)["results"].append({"do": "switch_off", "ref": "npc.example.roll-man"})


def switch_on_a_death(f):
    stage(f, 90)["results"].append({"do": "switch_off", "ref": "door.example.hold"})


def kill_a_bystander(f):
    f["triggers"].append({"id": "death.roll-man", "kind": "death", "ref": "npc.example.roll-man",
                          "prerequisite": 10, "sets": 20})


def ungated_hand_in(f):
    line(f, "contact.yes")["results"].append({"do": "take_item", "item": "item.example.letter", "count": 1})


def offer_outlives_ending(f):
    line(f, "contact.ask")["last_stage"] = 40


def speaks_first_moves_with_answers(f):
    first = next(ln for ln in f["lines"] if ln["id"] == "roll-man.first")
    first["answers"] = ["contact.yes"]


def speaks_first_unmarked_passing(f):
    next(ln for ln in f["lines"] if ln["id"] == "roll-man.first").pop("passing")


def arrival_round_its_opener(f):
    door = next(r for r in f["refs"] if r["id"] == "door.example.hold")
    f["refs"].append({**door, "id": "zone.here", "at": {**door["at"], "x": 1300.0}})
    f["triggers"].append({"id": "arrive.here", "kind": "arrive", "ref": "zone.here", "prerequisite": 20, "sets": 30})


def leads_with_no_opening(f):
    line(f, "contact.work")["leads"] = True


def test_leads_answered_by_a_greeting():
    f = example()
    work = line(f, "contact.work")
    work["leads"] = True
    f["lines"].append({**work, "id": "contact.hello", "kind": "greeting", "prompt": None, "answers": [], "results": []})
    f["lines"][-1].pop("leads")
    assert "leads" not in failed_rules(f)


def speaks_first_copied(f):
    first = next(ln for ln in f["lines"] if ln["id"] == "roll-man.first")
    f["lines"].append({**first, "id": "roll-man.copy", "kind": "topic", "prompt": "You wanted me?"})


def too_many_results(f):
    stage(f, 40)["results"] += [{"do": "give_gold", "amount": 1}] * rules.MAX_STAGE_RESULTS


def minor_with_message(f):
    f["quest"]["kind"] = "minor"


def curly_quote_in_a_line(f):
    line(f, "contact.ask")["text"] += " “The roll” — ask anyone…"


def prompt_names_its_speaker(f):
    next(r for r in f["refs"] if r["id"] == "npc.example.contact")["name"] = "Okeeh"
    line(f, "contact.work")["prompt"] = "Are you Okeeh?"


@pytest.mark.parametrize("breaks, rule", [
    (no_journal, "journal-text"),
    (prompt_names_its_speaker, "prompt-self"),
    (curly_quote_in_a_line, "text-ascii"),
    (minor_with_message, "main-message"),
    (too_many_results, "result-limits"),
    (target_off, "objective-target-on"),
    (switch_beside_speaker, "away"),
    (switch_on_a_death, "switch-cause"),
    (kill_a_bystander, "death-hostile"),
    (ungated_hand_in, "hand-in"),
    (offer_outlives_ending, "line-window"),
    (speaks_first_copied, "speaks-first-leads"),
    (leads_with_no_opening, "leads"),
    (arrival_round_its_opener, "arrival"),
    (speaks_first_moves_with_answers, "speaks-first-leads"),
    (speaks_first_unmarked_passing, "speaks-first-leads"),
])
def test_each_broken_copy_fails_exactly_its_rule(breaks, rule):
    f = example()
    breaks(f)
    assert failed_rules(f) == {rule}
    assert rule in rules.RULES


def test_vocabularies_are_closed():
    f = example()
    stage(f, 40)["results"].append({"do": "teleport_player", "ref": "door.example.hold"})
    line(f, "contact.work")["conditions"].append({"is": "time_of_day", "value": "night"})
    got = rules.check(f)
    assert {r for r, _ in got} == {"vocabulary"} and len(got) == 2
    assert any("unknown word 'teleport_player'" in m for _, m in got)


def test_nothing_else_may_appear():
    f = example()
    f["scenes"] = []
    f["refs"][0]["package"] = "walk"
    got = validate.errors(f)
    assert len(got) == 2 and all("is not a field of the form" in e for e in got)


def test_unreachable_stage_and_dead_end():
    f = example()
    f["stages"].append({"number": 50, "shown": False, "journal": None, "ending": "none", "results": []})
    assert failed_rules(f) == {"way-out", "reachable"}


def test_lines_and_refs_must_exist():
    f = example()
    line(f, "contact.ask")["answers"].append("contact.maybe")
    f["objectives"][0]["targets"].append("npc.example.nobody")
    assert failed_rules(f) == {"refs-exist"}


def test_compiles_a_record_once_its_people_are_placed():
    from tools.argonia_world import db
    w = db.load()
    qid = "quest.local.lq25"
    w.delete("quest_placement", quest_id=qid)
    c = qc.Compiler(w, qid)
    c.compile()
    assert {t for t, _, _ in c.refused} == {"placement"}
    for i, r in enumerate(sorted(c.used_refs)):
        w.insert("quest_placement", {"quest_id": qid, "ord": i, "ref": r, "enabled": True,
                                     "kind": "person" if r.startswith(("npc", "creature")) else "thing",
                                     "base_kind": "existing_base", "base": "000001:Example.esp", "place": "p",
                                     "rule": "navmesh", "cell": f"cell{i}", "x": 0.0, "y": 0.0, "z": 0.0,
                                     "interior": True})
    form, refused = qc.compile_quest(w, qid)
    assert refused == [] and form is not None
    assert validate.errors(form) == []
    assert form["quest"]["editor_id"] == "ARG_LQ25"


def test_an_objective_may_name_several_targets():
    """A record objective's `target` "a, b" is one marker on each (the form's targets list)."""
    from tools.argonia_world import db
    w = db.load()
    qid = "quest.local.lq25"
    two = "npc.hist-heartland.helstrom.lq25-crew-poler, npc.hist-heartland.helstrom.boat-captain"
    c = qc.Compiler(w, qid)
    obj = next(o for s in c.rec["stages"] for o in s.get("objectives") or [])
    obj["target"] = two
    form = c.compile()
    assert {"npc.hist-heartland.helstrom.lq25-crew-poler", "npc.hist-heartland.helstrom.boat-captain"} <= set(c.used_refs)
    if form is not None:
        assert form["objectives"][0]["targets"] == [t.strip() for t in two.split(",")]


# -- a lock, an owner, a carried thing, a container's contents, Skyrim's skill names --------------------------------

def chest(**kw):
    return {"id": "thing.example.chest", "kind": "thing", "enabled": True,
            "placement": {"base": {"kind": "existing_base", "id": "09424C:Skyrim.esm"},
                          "anchor": {"near": "0A0020:Example.esp", "rule": "surface"}},
            "at": {"cell": "0A0100:Example.esp", "interior": False, "x": 1050.0, "y": 2000.0, "z": 50.0}, **kw}


def carried(holder="npc.example.contact", **kw):
    return {"id": "thing.example.pouch", "kind": "thing", "enabled": True,
            "placement": {"base": {"kind": "item", "id": "00000A:Skyrim.esm"}, "carried_by": holder}, **kw}


def with_refs(*refs, door=None, contact=None):
    f = example()
    f["refs"] += list(refs)
    for ref, change in (("door.example.hold", door), ("npc.example.contact", contact)):
        if change:
            next(r for r in f["refs"] if r["id"] == ref).update(change)
    return f


LOCKED_OWNED = {"lock": {"level": "key", "key": "10BEFF:Skyrim.esm"}, "owner": "npc.example.contact",
                "contents": [{"item": "00000F:Skyrim.esm", "count": 50}, {"item": "item.example.letter", "count": 1}]}


def test_the_new_fields_pass():
    assert rules.check(with_refs(chest(**LOCKED_OWNED), carried(), door={"lock": {"level": "master"}})) == []
    assert rules.check(with_refs(chest(owner="faction.example"))) == []
    assert rules.check(with_refs(chest(contents=[]))) == []


@pytest.mark.parametrize("make, rule", [
    (lambda: with_refs(door={"lock": {"level": "impossible"}}), "schema"),
    (lambda: with_refs(chest(contents=[{"item": "x", "count": 0}])), "schema"),
    (lambda: with_refs(chest(lock={"level": "key", "key": "npc.example.contact"})), "lock"),
    (lambda: with_refs(contact={"lock": {"level": "novice"}}), "lock"),
    (lambda: with_refs(chest(owner="door.example.hold")), "owner"),
    (lambda: with_refs(door={"owner": "npc.example.contact"}), "owner"),
    (lambda: with_refs(chest(contents=[{"item": "npc.example.contact", "count": 1}])), "contents"),
    (lambda: with_refs(door={"contents": []}), "contents"),
    (lambda: with_refs(carried("door.example.hold")), "placement"),
    (lambda: with_refs(carried() | {"placement": {**carried()["placement"], "container": "thing.example.chest"}}, chest()), "placement"),
    (lambda: with_refs(carried("npc.example.nobody")), "refs-exist"),
])
def test_each_broken_new_field_fails_its_rule(make, rule):
    f = make()
    assert rule in failed_rules(f), rules.check(f)


def test_skills_are_skyrims_names_only():
    f = example()
    line(f, "contact.work")["conditions"].append({"is": "skill_at_least", "skill": "Speech", "value": 5})
    line(f, "contact.work")["prompt"] += " (Persuade)"
    assert rules.check(f) == []
    line(f, "contact.work")["conditions"][-1]["skill"] = "speechcraft"
    assert rules.check(f)


# -- a check the player can see coming: its label on the prompt -------------------------------------------------------

def _checked(f, *conds, prompt="I was told you have work."):
    line(f, "contact.work")["conditions"] = list(conds)
    line(f, "contact.work")["prompt"] = prompt
    return f


SPEECH = {"is": "skill_at_least", "skill": "Speech", "value": 25}
ALCHEMY = {"is": "skill_at_least", "skill": "Alchemy", "value": 25}
GOLD = {"is": "gold_at_least", "gold": 20}


@pytest.mark.parametrize("conds, prompt, ok", [
    ((SPEECH,), "I was told you have work. (Persuade)", True),
    ((SPEECH,), "(Intimidate) I was told you have work.", True),
    ((ALCHEMY,), "(Alchemy) I was told you have work.", True),
    ((SPEECH, GOLD), "I was told you have work. (Persuade) (20 gold)", True),
    ((), "I was told you have work. (from the docks)", True),          # brackets that are no label
    ((SPEECH,), "I was told you have work.", False),                   # no label
    ((SPEECH,), "I was told you have work. (Speech 25)", False),       # a threshold shown
    ((ALCHEMY,), "I was told you have work. (Persuade)", False),       # another check's label
    ((GOLD,), "I was told you have work. (30 gold)", False),           # another amount
    ((), "I was told you have work. (Persuade)", False),               # a label with no check
])
def test_a_check_is_labelled_on_its_prompt_as_skyrim_does(conds, prompt, ok):
    f = _checked(example(), *conds, prompt=prompt)
    assert (failed_rules(f) == set()) is ok and failed_rules(f) <= {"check-label"}


def test_a_fallback_shares_its_checks_label():
    f = _checked(example(), SPEECH, prompt="I was told you have work. (Persuade)")
    f["lines"].insert(3, {**line(f, "contact.work"), "id": "contact.work.fail", "conditions": [], "results": [],
                          "text": "Not for you."})
    assert rules.check(f) == []


def test_the_compiler_appends_a_missing_label_and_keeps_one_written():
    assert rules.labelled("Hear me out.", [("skill", "Speech")]) == "Hear me out. (Persuade)"
    assert rules.labelled("(Persuade) Hear me out.", [("skill", "Speech")]) == "(Persuade) Hear me out."
    assert rules.labelled("Buy it.", [("skill", "Restoration"), ("gold", 50)]) == "Buy it. (Restoration) (50 gold)"
    assert rules.labelled("Swing.", [("skill", "OneHanded")]) == "Swing. (One-handed)"


# -- a trigger that would come late: until --------------------------------------------------------------------------

def _late_death(f, until=None):
    """The roll-man's death as a step that replaces speaking to him: stage 25, open from stage 10."""
    f["stages"].insert(2, {"number": 25, "shown": True, "ending": "none", "results": [],
                           "journal": "The man with the roll is dead. I'm to find Sample-Contact in Lilmoth."})
    f["objectives"][0]["completed_at"].append(25)
    f["objectives"][1]["shown_at"].append(25)
    line(f, "contact.work")["last_stage"] = 25
    t = {"id": "death.roll-man", "kind": "death", "ref": "npc.example.roll-man", "prerequisite": 10, "sets": 25,
         "choice": True}
    f["triggers"].append(t | ({"until": until} if until is not None else {}))
    return f


def test_a_trigger_the_quest_can_pass_while_it_is_open_needs_until():
    late = rules.check(_late_death(example()))
    assert [r for r, _ in late] == ["late-trigger"] and "once the quest is at stage 30" in late[0][1]
    assert rules.check(_late_death(example(), until=20)) == []
    assert rules.late_triggers(rules.Form(_late_death(example(), until=20))) == {}
    assert failed_rules(_late_death(example(), until=10)) == {"late-trigger", "reachable"}    # never open


def test_a_trigger_whose_stage_still_comes_next_needs_no_until():
    f = _late_death(example())
    f["triggers"][0]["sets"] = 20                   # the death sets the step it replaces: always next
    f["stages"] = [s for s in f["stages"] if s["number"] != 25]
    f["objectives"][0]["completed_at"].remove(25)
    f["objectives"][1]["shown_at"].remove(25)
    line(f, "contact.work")["last_stage"] = 20
    assert rules.check(f) == []


# -- a key is not a theft: what a giver lets the player have ----------------------------------------------------------

def test_give_ownership_names_an_owned_thing_with_a_reference():
    f = with_refs(chest(owner="npc.example.contact"))
    stage(f, 30)["results"].append({"do": "give_ownership", "ref": "thing.example.chest"})
    assert "owner" not in failed_rules(f) and "created" not in failed_rules(f)
    f = with_refs(chest())
    stage(f, 30)["results"].append({"do": "give_ownership", "ref": "thing.example.chest"})
    assert "owner" in failed_rules(f)
    made = carried(owner="npc.example.contact") | {
        "placement": {"base": carried()["placement"]["base"], "container": "thing.example.chest"}}
    f = with_refs(chest(owner="npc.example.contact"), made)
    stage(f, 30)["results"].append({"do": "give_ownership", "ref": made["id"]})
    assert "created" in failed_rules(f)


@pytest.mark.parametrize("word, skill", [("Speechcraft", "Speech"), ("mercantile", "Speech"), ("security", "Lockpicking"),
                                         ("sneak", "Sneak"), ("pickpocket", "Pickpocket"), ("marksman", "Archery"),
                                         ("short-blade", "OneHanded"), ("spear", "TwoHanded"), ("skill.Heavy Armor", "HeavyArmor"),
                                         ("OneHanded", "OneHanded"), ("armorer", "Smithing")])
def test_a_records_skill_names_map_to_skyrims(word, skill):
    assert qc.skill_of(word) == skill
    assert skill in validate.SCHEMA["$defs"]["skill"]["enum"]


def test_an_unknown_skill_is_refused_and_a_known_one_is_mapped():
    from tools.argonia_world import db
    c = qc.Compiler(db.load(), "quest.local.lq25")
    assert c.gate({"skillAtLeast": ["speechcraft", 25]}, "x") == [{"is": "skill_at_least", "skill": "Speech", "value": 25}]
    assert c.gate({"skillAtLeast": ["mysticism", 25]}, "x") == []
    assert [t for t, _, _ in c.refused] == ["skillAtLeast"]


def test_the_record_terms_of_gifts_compile_to_their_results():
    from tools.argonia_world import db
    c = qc.Compiler(db.load(), "quest.local.lq25")
    got = c.results([{"grantAbility": ["017122:Skyrim.esm", "Shadow"]}, {"removeAbility": ["017122:Skyrim.esm", "Shadow"]},
                     {"expel": ["faction.reed"]}, {"makeEnemy": ["039F26:Skyrim.esm"]},
                     {"makePeace": ["039F26:Skyrim.esm"]}], "x")
    assert [r["do"] for r in got] == ["teach_spell", "forget_spell", "leave_faction", "make_enemy", "make_peace"]
    assert c.spell_names == {"017122:Skyrim.esm": "Shadow"} and not c.refused
    c.results([{"grantAbility": ["017122:Skyrim.esm"]}], "x")
    assert [t for t, _, _ in c.refused] == ["grantAbility"]


def test_a_gift_names_a_spell_or_faction_of_the_load_order():
    f = example()
    stage(f, 30)["results"] += [{"do": "teach_spell", "spell": "017122:Skyrim.esm"},
                                {"do": "make_enemy", "faction": "039F26:Skyrim.esm"}]
    assert "spell" in failed_rules(f)                       # no name the player sees
    f["names"] = {**f.get("names", {}), "017122:Skyrim.esm": "Shadow"}
    assert "spell" not in failed_rules(f) and "enemy" not in failed_rules(f)
    stage(f, 30)["results"] += [{"do": "forget_spell", "spell": "shadow"}, {"do": "make_peace", "faction": "faction.reed"}]
    assert {"spell", "enemy"} <= set(failed_rules(f))


def test_the_compiler_names_what_the_player_sees():
    from tools.argonia_world import db
    w = db.load()
    c = qc.Compiler(w, "quest.local.lq25")
    person = {"id": "p", "kind": "person"}
    c._name(person, {"form_key": "00AC8E:Black Marsh.esm", "base": None})
    assert person["name"] == "Reads-The-Shallows"
    thing = {"id": "t", "kind": "thing"}
    c._name(thing, {"form_key": None, "base": "item.alto-wine"})
    assert thing["name"] == "Alto Wine"
    door = dict(w.query("SELECT d.id FROM bmv_door d JOIN bmv_door t ON t.id = d.target JOIN bmv_cell c ON c.id = t.cell "
                        "WHERE c.name IS NOT NULL LIMIT 1")[0])
    o = {"id": "d", "kind": "door"}
    c._name(o, {"form_key": door["id"], "base": None})
    assert o["name"] and o["destination"]
    form = {"refs": [{"id": "r", "placement": {"base": {"kind": "item", "id": "item.alto-wine"}}}], "stages": [],
            "lines": [{"results": [{"do": "give_item", "item": "item.alto-wine", "count": 1}], "conditions": []}]}
    assert c.item_names(form) == ({"item.alto-wine": "Alto Wine"}, {})


# -- the builder's refusals and the engine's facts, as rules (code review C1) --------------------------------------

def _set_lower(f):
    line(f, "contact.ask")["results"] = [{"do": "set_stage", "stage": 20}]


def _two_deaths(f):
    f["triggers"] = [{"id": f"death.c.{p}", "kind": "death", "ref": "npc.example.contact", "prerequisite": p,
                      "sets": 40, "choice": True} for p in (20, 30)]


def _two_speak_first(f):
    f["lines"].append({**line(f, "roll-man.first"), "id": "roll-man.first.2"})


def _orphan_answer(f):
    line(f, "contact.ask")["answers"] = ["contact.yes"]


def _no_prompt(f):
    line(f, "contact.work")["prompt"] = None


def _door_speaks(f):
    line(f, "contact.after")["speaker"] = "door.example.hold"


def _hostile_existing(f):
    next(r for r in f["refs"] if r["id"] == "door.example.hold")["hostile"] = True


def _shadowed(f):
    f["lines"].insert(3, {**line(f, "contact.work"), "id": "contact.work.2", "text": "Never said."})


def _regard(f):
    line(f, "contact.work")["results"].append({"do": "change_regard", "ref": "npc.example.contact", "by": 10})


def _left(f):
    f["objectives"][1]["completed_at"] = []


@pytest.mark.parametrize("breaks,rule", [(_set_lower, "stage-order"), (_two_deaths, "trigger"),
                                         (_two_speak_first, "speaks-first"), (_orphan_answer, "answer"),
                                         (_no_prompt, "prompt"), (_door_speaks, "speaker"),
                                         (_hostile_existing, "hostile"), (_shadowed, "line-said"),
                                         (_regard, "regard-range"), (_left, "objective-left")])
def test_each_builder_and_engine_rule(breaks, rule):
    f = example()
    breaks(f)
    assert rule in failed_rules(f)


def test_the_row_limit_counts_rows_as_the_builder_does():
    f = example()
    n = rules.built_rows(rules.Form(f))
    # the start check 1; results 1; objectives completed 3 and shown 3; SetActive 1; each ending: closing, Stop
    assert n == 1 + 1 + 6 + 1 + 2 + 2
    stage(f, 20)["results"] = [{"do": "give_gold", "amount": 1}] * (rules.MAX_STAGE_RESULTS - n + 1)
    assert "result-limits" in failed_rules(f)


def _started_later(contact_on_by_starter: bool | None):
    """The example started by another quest's stage 90, its contact off until that stage switches it on (as MQ01's
    ending switches on the lockbox MQ03's objectives point at)."""
    f = example()
    f["quest"]["start"] = {"by": "quest_stage", "quest": "quest.example.starter", "quest_stage": 90, "stage": 10}
    next(r for r in f["refs"] if r["id"] == "npc.example.contact")["enabled"] = False
    starter = {"quest": {"id": "quest.example.starter"}, "stages": [{"number": 90, "results": []}]}
    if contact_on_by_starter is not None:
        starter["stages"][0]["results"] = [{"do": "switch_on", "ref": "npc.example.contact"}] + (
            [] if contact_on_by_starter else [{"do": "switch_off", "ref": "npc.example.contact"}])
    return f, starter


def test_every_target_of_a_shown_objective_is_on():
    """As questcheck's target-on: each target of an active objective is on, not only one of them."""
    f = example()
    f["refs"].append({**next(r for r in f["refs"] if r["id"] == "npc.example.contact"), "id": "npc.example.off",
                      "enabled": False})
    f["objectives"][1]["targets"].append("npc.example.off")
    assert "objective-target-on" in failed_rules(f)


def test_a_target_switched_on_by_the_starting_stage_is_on():
    """As questcheck's target-on: a target the stage that starts the quest leaves on is on from its start; alone, a
    form whose starter is not among the forms checked cannot pass on that target."""
    f, starter = _started_later(True)
    assert rules.check(f, [starter]) == []
    alone = [m for r, m in rules.check(f) if r == "objective-target-on"]
    assert alone and "not among the forms checked" in alone[0]
    for how in (False, None):
        g, starter = _started_later(how)
        assert "objective-target-on" in {r for r, _ in rules.check(g, [starter])}


def test_the_record_terms_of_powers_compile_to_their_results():
    from tools.argonia_world import db
    c = qc.Compiler(db.load(), "quest.local.lq25")
    c.rows = {}
    got = c.results([{"grantPerk": ["0BE123:Skyrim.esm", "Agility"]}, {"removePerk": ["0BE123:Skyrim.esm", "Agility"]},
                     {"grantMapMarker": ["marker.a"]}, {"setBounty": ["10CEE9:Skyrim.esm", 0]},
                     {"giveHome": ["0AA665:Black Marsh.esm"]}, {"raiseSkill": ["skill.speechcraft", 3]}], "x")
    assert [r["do"] for r in got] == ["add_perk", "remove_perk", "mark_on_map", "set_bounty", "own_room", "raise_skill"]
    assert got[-1] == {"do": "raise_skill", "skill": "Speech", "by": 3} and got[3]["amount"] == 0
    assert c.perk_names == {"0BE123:Skyrim.esm": "Agility"} and not c.refused
    c.results([{"grantPerk": ["0BE123:Skyrim.esm"]}, {"raiseSkill": ["mysticism", 2]}], "x")
    assert [t for t, _, _ in c.refused] == ["grantPerk", "raiseSkill"]


def test_the_powers_name_what_the_load_order_holds():
    f = example()
    f["refs"].append({"id": "marker.hill", "kind": "marker", "enabled": True,
                      "placement": {"base": {"kind": "existing_base", "id": "00003B:Skyrim.esm"},
                                    "anchor": {"near": "0AA837:Black Marsh.esm", "rule": "navmesh"}}})
    stage(f, 30)["results"] += [{"do": "add_perk", "perk": "0BE123:Skyrim.esm"},
                                {"do": "mark_on_map", "ref": "marker.hill"},
                                {"do": "set_bounty", "faction": "10CEE9:Skyrim.esm", "amount": 50},
                                {"do": "own_room", "cell": "0AA665:Black Marsh.esm"},
                                {"do": "raise_skill", "skill": "Sneak", "by": 2}]
    assert failed_rules(f) & {"perk", "map-marker", "bounty", "room"} == {"perk"}    # the perk has no name
    f["names"] = {**f.get("names", {}), "0BE123:Skyrim.esm": "Agility"}
    assert not failed_rules(f) & {"perk", "map-marker", "bounty", "room"}
    stage(f, 30)["results"] += [{"do": "mark_on_map", "ref": "npc.example.contact"},
                                {"do": "set_bounty", "faction": "faction.reed", "amount": 0},
                                {"do": "own_room", "cell": "cell.mine"}, {"do": "remove_perk", "perk": "agility"}]
    assert {"perk", "map-marker", "bounty", "room"} <= failed_rules(f)
    stage(f, 30)["results"] += [{"do": "raise_skill", "skill": "Mysticism", "by": 2}]
    assert failed_rules(f) & {"schema", "vocabulary"}


def test_the_record_terms_of_recipes_compile_to_their_results():
    from tools.argonia_world import db
    c = qc.Compiler(db.load(), "quest.local.lq25")
    c.rows = {}
    got = c.results([{"openRecipe": ["064B3A:Skyrim.esm", "cookpot", [["034D22:Skyrim.esm", 1], ["034CDF:Skyrim.esm", 2]]]},
                     {"learnIngredient": ["04B0BA:Skyrim.esm"]}], "x")
    assert got == [{"do": "open_recipe", "item": "064B3A:Skyrim.esm", "at": "cookpot",
                    "needs": [{"item": "034D22:Skyrim.esm", "count": 1}, {"item": "034CDF:Skyrim.esm", "count": 2}]},
                   {"do": "learn_ingredient", "item": "04B0BA:Skyrim.esm"}]
    assert not c.refused
    c.results([{"openRecipe": ["064B3A:Skyrim.esm", "cookpot", []]}], "x")
    assert [t for t, _, _ in c.refused] == ["openRecipe"]


def test_a_recipe_has_one_to_six_needs_at_a_known_bench_and_opens_from_a_stage():
    f = example()
    need = {"item": "034D22:Skyrim.esm", "count": 1}
    ok = {"do": "open_recipe", "item": "064B3A:Skyrim.esm", "at": "cookpot", "needs": [need]}
    stage(f, 30)["results"] += [ok, {"do": "learn_ingredient", "item": "04B0BA:Skyrim.esm"}]
    assert not failed_rules(f) & {"schema", "vocabulary", "recipe"}
    stage(f, 30)["results"].append({**ok, "needs": [{**need, "item": f"0{i}:Skyrim.esm"} for i in range(7)]})
    assert "recipe" in failed_rules(f)
    f = example()
    stage(f, 30)["results"].append({**ok, "needs": [need, need]})
    assert "recipe" in failed_rules(f)                                  # one thing named twice
    f = example()
    stage(f, 30)["results"].append({**ok, "at": "anvil"})
    assert failed_rules(f) & {"schema", "vocabulary"}
    f = example()
    line = next(ln for ln in f["lines"] if ln["results"])
    line["results"].append(ok)
    assert "vocabulary" in failed_rules(f)                              # a recipe opens when a stage is done


def test_a_speaks_first_line_holds_its_answers():
    """A speaker who leads asks the question himself: his speaks-first line's answers are answers of a line."""
    import json
    from pathlib import Path
    f = json.loads(Path("tools/questform/provingground/forms/pg02.json").read_text())
    assert not [m for k, m in rules._builder(rules.Form(f)) if k == "answer"]
    for ln in f["lines"]:
        if ln["kind"] == "speaks_first":
            ln["answers"] = []
    assert [m for k, m in rules._builder(rules.Form(f)) if k == "answer"]


def test_the_players_arrival_may_switch_an_enemy_on():
    import copy
    f = example()
    first = copy.deepcopy(stage(f, 10))
    first.update({"number": 15, "shown": False, "journal": None, "ending": "none",
                  "results": [{"do": "switch_off", "ref": "door.example.hold"}]})
    f["stages"].append(first)
    f["stages"].sort(key=lambda x: x["number"])
    f["triggers"].append({"id": "arrive.zone", "kind": "arrive", "ref": "door.example.hold", "prerequisite": 10,
                          "sets": 15})
    assert "switch-cause" not in failed_rules(f)
    # a chime door's strikes are the player's own hand on the thing: allowed as a use is, and never an unknown cause
    strikes = f["triggers"].pop()
    f["triggers"].append({"id": "sequence.x", "kind": "sequence", "refs": ["door.example.hold"], "prerequisite": 10,
                          "sets": 15})
    assert "switch-cause" not in failed_rules(f)
    f["triggers"][-1] = strikes
    f["triggers"][-1]["kind"] = "death"
    assert "switch-cause" in failed_rules(f)


def test_a_step_asking_for_another_copy_of_a_given_spell_fails():
    f = example()
    f.setdefault("names", {}).update({"000001:Skyrim.esm": "Flames", "800001:Argonia.esp": "Flames"})
    stage(f, 20)["results"].append({"do": "teach_spell", "spell": "800001:Argonia.esp"})
    f["triggers"].append({"id": "cast.x", "kind": "cast", "ref": "npc.example.contact", "school": "Destruction",
                          "effect": "000001:Skyrim.esm", "prerequisite": 20, "sets": 30})
    assert any(r == "same-thing" for r, _ in rules.check_set([f]))
    f["triggers"][-1]["effect"] = "800001:Argonia.esp"
    assert not any(r == "same-thing" for r, _ in rules.check_set([f]))


def test_a_prompt_may_call_its_speaker_by_name_to_address_them():
    f = example()
    next(r for r in f["refs"] if r["id"] == "npc.example.contact")["name"] = "Okeeh"
    line(f, "contact.work")["prompt"] = "Okeeh, I was told you have work."
    assert "prompt-self" not in failed_rules(f)


def test_acquainted_finds_a_met_person_with_no_greeting_after():
    from tools.questform import rules as R
    st = lambda n, e="none": {"number": n, "shown": False, "journal": "", "ending": e, "results": []}
    ln = lambda kind, a, b, sets=None: {"id": f"{kind}{a}", "speaker": "npc.v", "kind": kind, "conditions": [],
                                        "results": [{"do": "set_stage", "stage": sets}] if sets else [],
                                        "first_stage": a, "last_stage": b}
    form = {"quest": {"id": "q"}, "stages": [st(10), st(20), st(90, "completed")], "refs": [], "triggers": [],
            "lines": [ln("topic", 10, 10, 20), ln("topic", 20, 20, 90), ln("greeting", 20, 20)]}
    assert R.acquainted(R.Form(form)) == ["q npc.v stage 90 (met by stage 20)"]
    form["lines"].append(ln("greeting", 90, 90))
    assert R.acquainted(R.Form(form)) == []


def test_a_quest_never_places_a_door():
    """#126: MN05's door thing built a new auto-load door with no teleport over the Boatmen's Lodge ship. A door is the
    place's own, by its formKey; a new one is refused, naming the ref."""
    f = example()
    d = next(r for r in f["refs"] if r["kind"] == "door")
    d["placement"] = {"base": {"kind": "existing_base", "id": "031897:Skyrim.esm"}, "anchor": {"place": "helstrom", "rule": "surface"}}
    out = rules.check(f)
    assert ("door-new" in {r for r, _ in out}) and any(d["id"] in m for _, m in out)


def test_two_exterior_refs_are_away_by_distance_not_by_their_shared_worldspace_cell():
    """2026-12-14 (update-126): an exterior ref's cell read as the worldspace (000800), so any two exterior refs were
    "the same cell" and a switch 30,000 units away was refused; exteriors are measured by distance in game units."""
    class F:
        def __init__(self, at):
            self.at = at

        def position(self, k):
            return self.at[k]
    ws = {"cell": "000800", "interior": False}
    far = F({"a": {**ws, "x": 0, "y": 0, "z": 0}, "b": {**ws, "x": 30000, "y": 0, "z": 0}})
    near = F({"a": {**ws, "x": 0, "y": 0, "z": 0}, "b": {**ws, "x": 500, "y": 0, "z": 0}})
    room = F({"a": {"cell": "c1", "interior": True, "x": 0, "y": 0, "z": 0},
              "b": {"cell": "c1", "interior": True, "x": 0, "y": 0, "z": 0}})
    assert rules._away_one(far, "a", "b", "stage 10") == []
    assert [r for r, _ in rules._away_one(near, "a", "b", "stage 10")] == ["away"]
    assert "same cell" in rules._away_one(room, "a", "b", "stage 10")[0][1]


def test_a_sequence_trigger_moves_to_its_stage_and_its_wrong_stage():
    # MN15's chime door (blocks.md, a sequence): the order struck right sets one stage, a wrong strike another
    f = example()
    things = [r["id"] for r in f["refs"] if r["kind"] == "thing"][:2]
    if len(things) < 2:
        f["refs"] += [{"id": f"thing.example.chime-{i}", "kind": "thing", "enabled": True,
                       "placement": {"base": {"kind": "existing_base", "id": "0A0030:Example.esp"},
                                     "anchor": {"near": "0A0020:Example.esp", "rule": "surface"}},
                       "at": {"cell": "0A0100:Example.esp", "interior": False, "x": 1200.0 + i, "y": 2000.0, "z": 50.0}}
                      for i in (1, 2)]
        things = ["thing.example.chime-1", "thing.example.chime-2"]
    fm = rules.Form({**f, "triggers": f["triggers"] + [{"id": "sequence.t", "kind": "sequence", "refs": things,
                                                          "prerequisite": 20, "sets": 30, "wrong": 40}]})
    assert {30, 40} <= fm.edges(20)


def test_every_schema_keyword_is_read_by_the_checker():
    """A keyword the checker does not read stops every check of a form that reaches it (a `pattern` on base.model
    stopped MN06's check, 2026-12-19): the whole schema is walked here, not only the parts the example reaches."""
    from tools.questform import validate

    def walk(s, path="$"):
        if isinstance(s, dict):
            last = path.rsplit(".", 1)[-1]
            assert not (set(s) - validate.KNOWN) or last in ("properties", "$defs", "patternProperties"), \
                f"{path}: {sorted(set(s) - validate.KNOWN)}"
            for k, v in s.items():
                walk(v, f"{path}.{k}")
        elif isinstance(s, list):
            for i, v in enumerate(s):
                walk(v, f"{path}[{i}]")
    walk(validate.SCHEMA)
