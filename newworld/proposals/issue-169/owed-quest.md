## Main quest 5, The House of the Eye: the quest in the game

Ordered by the owner on issue #169. The record is written, compiles and plays on paper; nothing of it is in the game. The quest that is in the game now is the
old one, "Among Secret Warriors" (ArgoniaQuests.esp, quest 0x8001A0, on the play machine since 10 December). This section takes the old one out, puts the new one
in, and mends his save. The places' own work (Truowa, Xal-Bok, the lake, the boats) is in `newworld/proposals/issue-169/owed-place.md` and comes first.

What is there to work from:

| What | Where |
|---|---|
| The story | `story/design/quests/lines/main-plot.md`, "5. The House of the Eye" |
| The record | `newworld/story/quests/main/mn05.yaml` (record id `quest.main.mn05`, title "The House of the Eye", endings 90 and 95) |
| The dungeon | `newworld/sources/dungeons/outpost-9-m85/page/xalbok.js`; its design is in `newworld/proposals/issue-169/paper/xalbok/design.md` |
| The new blocks, each with its plan and its trial | `docs/design/blocks.md`, "Designed, not built" |
| How a save is carried | `docs/design/save-carry.md` |

### 1. Measure first, before anything is changed

1. Copy his newest save and read it (`python -m tools.savecarry.update_check --seal <the set>` copies it into `~/.argonia/carry/saves/` and never writes to it; then
   `infra/gpu-box/carry_plugin.sh capture` and `fetch`, in a walk session he has asked for). Write down: main quest 4's stage; old quest 5's stage and its stages done; main
   quest 6's and 7's stages; whether he's in the factions `faction.toh-reel-ka-contact` and `faction.toh-reel-ka`; whether he holds the jar, the order's four pieces of armour and the two keys; whether
   Keel-Raa or either of his two hired hands is dead. That says which case of section 5 he's in. His save of 27 December was inside the old quest.
2. Trial 1 of `save-carry.md` on a copy: what a load does with a record that the save holds and the new files don't make. Here those are Keel-Raa, his two hired hands, his
   pack, the jar, his band's faction and the package he waited by.
3. Trial 2 of `save-carry.md` on a copy: what a load does with a quest that is running and whose record has changed.
4. Read the drinks of the pinned load order on the build machine: every potion with alcohol in it that a player can carry, the meads first. Add them to
   `tools/questform/item_kinds.json`, and delete its `owed` line.

### 2. Take the old quest out of the built files

The sources are already clean: the old record, its lines, its paper runs, its people's spots, promises, tie and need, and the save move for Keel-Raa are gone.

1. `tooling/job_guard.sh run quests -- bash tools/ArgoniaPlugin/plugin.sh quests quest.main.mn05` makes the file without them, once section 3 is done. Until then the
   new record is refused by `block-owed` and `not-placed`, so leave the built file as it is. Never build a file with quest 5 missing: quest 4 starts it and quest 6 waits on it.
2. `newworld/story/quests/formids.json` is never pruned by hand. The ids of what is gone stay there dead, and new people and things take new ones. Alias ids 0 to 73
   belong to the old quest for life. If the new quest stays on the old quest's id, its new aliases start at 74. If it gets an id of its own (section 5), its aliases start at 0.
3. `tools/savecarry/gone.jsonl` has the eleven rows for the old people, pack, jar, band and package. After the seed, run `python -m tools.savecarry.compat --base origin/main`. It names
   every key that the seed dropped (the old topics, branches and lines). Write a row for each one.
4. Read `out/ArgoniaQuests.esp` back and search it for "Keel-Raa", "Varus Atrius", "Ah-Meesei", "jar of sap" and "Among Secret Warriors". It must find none.
5. Take the old quest's film off Helstrom's page: its entry for MN05 in the walk-film index on the build machine (`STILLS/walkfilm/index.json`, `tools/ingame/walkfilm.py`).
6. `spaces/01Ship/refs.jsonl` of Helstrom has a reason that still speaks of Keel-Raa (the reference `LOOK110PLACE`). Nobody sees it and nothing is built from it. Reword it the next time that the
   room is edited for something else. Nothing else in Helstrom changes: the Runners' Room, its chest, the spare mat and the two keys stay for the new quest.

### 3. Build the blocks

In this order, each with its builder, its reader and its test in one commit, and its word taken off `NOT_BUILT` in `tools/questform/rules.py`:

1. An arrival that's only counted. Everything that the player saw before they were sent hangs on it.
2. A line said at one spot only, with the person's day compared to the place's routine.
3. Any item of a kind: the list, the count and the taking.
4. The player moved behind a fade, with a person and a boat.
5. A thing worked again and again (the boat, when Nedhiel is dead).
6. A person's errand.

The files are `tools/ArgoniaPlugin/QuestForm.cs` and `QuestFormRead.cs`, `papyrus/ARG_Effects.psc` and `ARG_AliasEffects.psc`. Skill `quest-build` has the steps. The form, its schema, its rules and
both paper games have all six already, and `tools/tests/test_playtest_moves_about.py` says how each must behave.

An errand counts a player who is anywhere inside the place of its spot as near. So Nedhiel waits on the island for as long as the player is inside Xal-Bok, and goes home with
her boat once they've been away from the island for the hours that the record gives.

### 4. Finish and build the new quest

1. **Places.** Truowa and Xal-Bok stand first. Then: cast Nedhiel, Hums-at-Dusk, Sounds-the-Lake and the five others in Truowa's people (`place-npcs`) and give the record their form
   keys; bind the five tablets, the four smaller things to read, the jar, the three dead Unbound and the letter to Xal-Bok's own; give every `need` in the record its measured spot. The table spot in the Half-Stair, the berth, the island's landing, the foot
   of the stone face and the front door are markers of the quest.
2. **Nedhiel's day** in Truowa's routine is the record's: her boat from six to eighteen, her seat in the Half-Stair from eighteen to midnight, her loft until six.
3. **The review and the paper run** (skills `quest-review`, `quest-playtest`), then quest 6 played again after it, because quest 6 was played with what the old quest 5 taught.
4. **The words** (skill `dialogue-write`): every topic without lines in `story/data/quest_lines/mn05.json`. Sixty-nine rows are kept from before: who Nesh-Deeka is, the order, its ranks, the Xeech-Leel, Umbriel, Gideon, Cheeval-Xu and
   Helstrom's directions to her. Then `python3 -m tools.questform.directions check quest.main.mn05` must be at zero.
   They weren't written with the design, because a person's lines are written once from the Morrowind corpus, which is only on the build machine, and `brief.py` makes no brief until the new blocks are built. What each line has to say is in its topic's intent, which has passed the review and the paper run. The words on the tablets and the smaller things are written in full on the dungeon's page and go in as they stand.
5. `python3 -m tools.questform compile quest.main.mn05`, `check`, `reach`, then `plugin.sh quests`, with the read-back at zero. The whole `python -m tools.places promises --check helstrom` needs the build machine.
6. **The walk**, in a walk session he has asked for. By the main way: report, the boat to Truowa, ask for the island, Nedhiel by day, the Half-Stair in the evening, three drinks, the word that stings, the walk down, the crossing, the door, the
   five tablets, out by the front door, the crossing back, Nesh-Deeka. Then only what the blocks' trials ask for: wander off and ask again; swim; go before being sent; Nedhiel dead before the crossing, on the island and after; and the dead man's letter
   left unread, which must change nothing.

### 5. Mend his save

What it has to do: he plays the new quest from its start; he isn't paid twice; nothing of the old quest is left in his journal, his pack or the world; quest 6 and what follows go on working.

**What he has told us** (chat, 2027-01-01): "when I was actually playing I never managed to get to the end because nesh deeka had disappeared so I never got this stuff; don't know if an agent added it to my save or not later but I don't think so". So expect the row "inside the old quest 5" below: stage 10 to 30, no armour, no gold from her, no keys, not in the order. His save is still read first (section 1), because that's the only proof.

**Nesh-Deeka has to be there.** She was missing because the old quest's aliases had slipped by one, and Keel-Raa stood in her place in the Xanmeer (#131 item 28; `docs/design/save-carry.md`, "An alias of a quest keeps its id for life"). The fix was put in after his save of 27 December. So the repair also checks, at the load, that she is alive, in the world and following her own day, with no alias of the old quest still holding her. If not, she's put back at her table in the Runners' Room. The trials look for her there by eye, on a copy of his own save, before anything else of the new quest is tried.

**The way to do it, tried on a copy first.**

1. The new quest gets a form id of its own, and its record id stays `quest.main.mn05`. Then nothing that his save holds about the old quest (stages, objectives, people) can lie over the new one, and
   every other record still finds quest 5 by the same name. The builder needs one small thing for that: the key in `formids.json` that a record's quest is made under, given by the record. If trial 2 shows that a stopped
   and reset quest takes the new record cleanly on the old id, keep the old id instead.
2. `skse/ArgoniaCatchUp` learns two new kinds of row, written by `tools/savecarry/catchup.py` from `newworld/sources/save_moves.json` and run once after a load:
   - **stop a quest**: its objectives taken down, its aliases cleared, the quest stopped. It's for the old quest 5. If trial 1 shows that the record has to exist for that, an empty quest stays on the old id.
   - **start a quest at a stage, once**: only if another quest has done a stage and this one has never run. It's for the new quest 5, when quest 4 has done stage 90. Quest 4's own row can't do it, because his quest 4 is over.
3. A number, `flag.mn05.paid-before`, is 0 for everybody and set to 1 by the repair if the old quest's stage 90 is done. The results of stage 90 that give armour, gold and keys run only while it's 0. Skyrim's scripts of ours already
   have a row that asks a number (`IfNumberIs`). The form has no word for it on a gift, so this is a seventh small block: `if_number` on a stage's `give_item` and `give_gold`.

| Where his save is | What the repair does |
|---|---|
| Before the old quest 5 (quest 4 not finished) | Nothing. Quest 4 starts the new quest when it ends |
| Inside the old quest 5 (stages 10 to 30) | The old quest is stopped. The jar is taken from his pack if he has it. If stage 26 is done he paid Keel-Raa, so he gets his hundred gold back. He's taken out of the contact faction, so that Nesh-Deeka talks to him as somebody she hasn't sent out yet. The new quest starts at its stage 10 |
| After the old quest 5 (stage 90), quest 6 not begun | As above without the gold. He's also taken out of the order, `faction.toh-reel-ka`, and gets the rank back at the new stage 90. `paid-before` is 1. His armour, his gold, his keys, the chest with what's in it and the mat stay his. Quest 6 must wait for the new quest 5's stage 90 |
| After it, with quest 6 or 7 running | The same, apart from the rank, which he keeps, because quest 6's lines ask for it. Quest 6 and 7 stay at their stages. When the new quest 5 reaches 90 it must not start quest 6 again or set its stage |
| Nesh-Deeka is dead (stage 95) | Nothing is repaired. The main quest is over in that save, and he's asked which earlier save he wants |
| Keel-Raa or his hands are dead | No difference. Their records are gone, and no bounty or grudge may stay from their band |

**Trials, each on a fresh copy of a save, never on his own file.** One save for each row above: his own for the row it's in, and a machine's save put at the right stages by console for the others. In each:

1. Load, stand still for ten seconds, open the journal. The new quest is there at its first entry, and the old one isn't among the active quests. Write down what the journal shows of the old one under finished
   quests. If its entries stay there, look for the way to take them out before calling this done.
2. Count the gold, the armour, the jar and the keys before and after the load.
3. Save, load again, and count again: the repair hasn't run twice.
4. Go to Nesh-Deeka. She has the new report and none of the old lines. With quest 6 running she has its lines as well, and neither shuts the other out.
5. Put the quest to stage 70 by console, tell her what the tablets showed, and count again: with `paid-before` at 1 nothing is paid, and at 0 everything is paid once.
6. Go to the far end of the hold in the Boatmen's Lodge. Nobody of Keel-Raa's is there, nor his pack.
7. With quest 6 running: its stage is what it was, and its next step works.

Then `python -m tools.savecarry.update_check` on the files that are to go to the play machine. It lists every record his save holds that the new files don't make. Each line of it must be one that trial 1 has
shown to do no harm. Write what trials 1 and 2 show as rules with their checks into `docs/design/save-carry.md`, which says nothing on either until then.

### 6. Afterwards

- Mark the cards: `quest:MN05:fit`, `dialogue`, `built`, `deployed` and `walked` are open again, and so is `ask:final-walk-mn05`.
- The Atlas and the story explorer are owed by the landing (`python3 tooling/pages.py owed`).
- Move each block out of "Designed, not built" in `docs/design/blocks.md` as its trial passes, and the words "designed and not yet built" out of the ceiling's table in the skill `quest-system`.
