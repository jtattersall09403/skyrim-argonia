# Implement the rest of the major quests

Implement the rest of the quests for the main quest and the faction quests, in their entirety including scripting (and dialogue and loot and rewards etc etc and everything else), using all of the skills developed so far. Do as much as possible in parallel for speed.

## Added by the lead from the owner's rulings

- **The endings' staged scenes** (owner, story explorer notes, 2026-11-16: "I'd like us to create/record cutscenes for
  them (we can do this much later, put a line in it for a later phase where appropriate)"). The main quest's three
  endings each show the trees across the province parting or healing as one staged scene (a fade to black, the
  ending's music, the trees shown changing), the block approved in #71. What the scene cannot show (the cellar
  opened, the Toh-Reel-Ka's rage) stays as the messages after it. Until the scenes are made, messages carry the whole
  vision
  ([main-plot](../../story/design/quests/lines/main-plot.md), section 8).
- **The final guardian's music**: one boss track from a composer whose licence allows it, set on the hydra's fight.

## Magic in this phase (added by the lead)

- The endings change communion powers (Use: stronger copies; Take and Give: taken) (M31); the final fight's helps get their spells (M32); the Sisei-Xul's rank sellers, the Shadowscales' and Cardruhn's spells, where not built in nw-08 (M33, M34). The rows are in [nw-magic](nw-magic.md).

## New art in this phase (added by the lead)

- Main quests 6 and 19 name the made Eye, its setting and the glass copy in place of the garnet and the pedestal (A9). The rows are in [nw-art](nw-art.md).

## Sick Hist in the villages (owner, 2026-12-05)

Planned, trigger: when Helstrom's stories and hearings are authored, and whenever a main-quest stage or any line names
a village's sick Hist. The owner's words: "the actual trees in the actual villages they say they are from will need to
fall sick in game as well as the main quest progresses to fit with this."

- **The schedule** is `story/data/sick-hist-schedule.jsonl`: each village whose Hist is sick, and the main-quest stage
  from which it is. As built: Jal-Veesa and Teel-Fen Weir's young Hist are sick from the game's start (their default
  states). A village whose tree falls sick later is a row naming the quest and stage, with a sick state of that place
  set by that stage (`place-story`, Quest states), carried by the main quest's stages and the one generic builder.
- **Every line** of talk, hearing, rumour or journal that names a village's sick tree is a row in
  `story/data/sick-hist-lines.jsonl` with the stage it speaks from, and is said only from that stage on.
- **The check** is `python3 -m tools.places.sick_hist` (test `tools/tests/test_sick_hist.py`): it fails on a scheduled
  village without its sick state, a line for a village that is not scheduled, and a line before its tree is sick.
- Helstrom's hearings, once the owner authors them, change with this schedule; they never carry a quest's weight.
