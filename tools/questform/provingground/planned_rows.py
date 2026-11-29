"""The planned shapes and adjacencies no record holds yet, as data with their sources: writes planned.json.

Sources: the faction outlines (story/design/quests/lines/*.md, read for their mechanics 2026-11-29), the communion
deeds (docs/research/magic/PROPOSAL.md section 8), the opening (teach a load-order spell) and the place quest states
(the Hist's living and dead enable-parent swap). Edit the lists here when a plan changes, then run it and the tally.

    python3 -m tools.questform.provingground.planned_rows
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FACTIONS = "story/design/quests/lines/*.md: the faction outlines"
MAGIC = "docs/research/magic/PROPOSAL.md section 8: the communion deeds"
OPENING = "the opening: teach a load-order spell (blocks.md teach_spell; MN01)"
STATES = "the place quest states: the Hist's living and dead enable-parent swap (newworld/places/*/states.jsonl)"

SHAPES = {
    FACTIONS: [
        "trigger.take:thing@inside", "trigger.take:container@inside", "trigger.take:thing@outside", "trigger.use:door@inside", "trigger.use:door@outside",
        "trigger.use:container@inside", "trigger.use:container@outside", "trigger.use:read:book@inside",
        "trigger.use:activator@inside", "trigger.use:activator@outside", "trigger.death:person@inside",
        "trigger.death:person@outside", "trigger.death:creature@inside", "trigger.death:creature@outside",
        "trigger.line:speaks_first:person@outside", "trigger.line:answer:person@outside", "start.line", "trigger.quest_stage",
        "result.speaker_hostile", "result.give_item", "result.take_item", "result.give_gold", "result.take_gold",
        "result.set_number", "result.join_faction", "result.set_rank", "result.leave_faction",
        "result.change_regard:person@outside", "result.switch_on:person@outside", "result.switch_off:person@outside",
        "result.give_ownership:container@inside", "result.teach_spell:load_order_spell",
        "result.mark_on_map:marker@outside", "result.set_bounty", "result.own_room", "result.open_recipe",
        "result.raise_skill", "result.show_message", "result.start_quest", "result.make_enemy", "result.make_peace",
        "gate.stage", "gate.number", "gate.item", "gate.gold", "gate.skill", "gate.alive", "gate.dead",
        "owed.choice_box", "owed.hearing_fade", "owed.yield_fight", "owed.ally_power", "owed.kill_npc",
        "owed.place_change", "owed.defence_hour", "owed.spell_test", "owed.potion_handin", "owed.theft_start",
        "owed.rest_visitor", "owed.fade_gone",
    ],
    MAGIC: [
        "owed.learn_power", "owed.start_found:take", "owed.start_found:death", "owed.yield_fight", "owed.spell_test",
        "owed.potion_handin", "owed.choice_box", "result.open_recipe", "result.unlock_door:door@outside",
        "result.switch_on:creature@inside", "result.give_item", "trigger.take:thing@outside",
        "trigger.use:activator@outside", "trigger.death:creature@outside", "trigger.death:creature@inside",
    ],
    OPENING: ["result.teach_spell:load_order_spell"],
    STATES: ["result.switch_off:enable_parent@outside"],
}

ADJACENCIES = {
    FACTIONS: [
        "trigger.use:container@inside > trigger.take:container@inside",
        "trigger.death:person@outside > trigger.take:thing@outside",
        "trigger.death:creature@inside > trigger.take:thing@inside",
        "trigger.line:speaks_first:person@outside > trigger.line:topic:person@outside",
        "trigger.use:door@inside > owed.fade_gone",
        "trigger.take:thing@inside > trigger.use:container@inside",
        "owed.choice_box > owed.hearing_fade",
        "trigger.take:thing@inside > trigger.use:read:book@inside",
        "trigger.take:thing@inside > trigger.use:door@inside",
        "trigger.take:thing@outside > trigger.line:topic:person@outside",
        "trigger.line:speaks_first:person@outside > trigger.line:answer:person@outside",
        "trigger.take:thing@inside > owed.choice_box",
        "trigger.use:door@inside > trigger.take:thing@inside",
        "trigger.use:door@inside > trigger.death:creature@inside",
        "result.teach_spell:load_order_spell + trigger.death:person@outside",
        "trigger.use:activator@inside > trigger.death:person@inside",
        "result.switch_on:person@inside + trigger.death:person@inside",
        "result.open_recipe + trigger.take:thing@inside",
        "trigger.line:answer:person@outside > trigger.death:person@outside",
        "start.line > trigger.line:topic:person@outside",
    ],
    MAGIC: [
        "result.unlock_door:door@outside + trigger.use:door@outside",
        "result.switch_on:creature@inside + trigger.death:creature@inside",
        "owed.start_found:take > trigger.line:topic:person@outside",
        "owed.start_found:death > trigger.line:topic:person@outside",
        "trigger.line:topic:person@outside > owed.learn_power",
        "trigger.take:thing@outside > trigger.use:activator@outside",
        "owed.yield_fight > trigger.line:topic:person@outside",
        "owed.spell_test > trigger.take:thing@outside",
    ],
}


def main() -> None:
    out = {"shapes": [{"shape": s, "by": by} for by, rows in SHAPES.items() for s in rows],
           "adjacencies": [{"pair": p, "by": by} for by, rows in ADJACENCIES.items() for p in rows]}
    (HERE / "planned.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
