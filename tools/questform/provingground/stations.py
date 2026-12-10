"""The proving ground's stations: each a tiny quest in the one quest form, with its expected state per step.

A station proves the shapes it covers (tally.py): its own block in its simplest form, or a joint of two blocks as
they meet in real quests. The table below is the whole proving ground; `write` turns it into ordinary quest forms
(`forms/<id>.json`, built by the one generic builder like any quest) and the recorder's station files
(`expect/<id>.txt`, read by ArgoniaRecorder in game), and `check` holds the table to the tally: every shape and
adjacency the quests use or plan is covered by a station, and every station covers something the tally holds.

A station starts at its keeper's "Begin" line, takes a minute or two, and ends completed; it is walked again
alone on a new game of its own (the travel power's Proving ground button, then that station: none depends on
another, and the recorder records only on a new game, where no old script instance can hide a change).

What the place must have standing (its draft, by the place skills; the stations place everything else themselves):
- a path past posts 1 to 10 outside, about 400 units apart west to east, each post marked (a stake or lantern), and
  a clear arrival point for the travel power at post 1;
- one hall (a room of one carried hut) by the path, its door the hall's only way in: formids.json keys `space:hall`
  (its cell), `door:hall` (the outer face) and `door:hall-in` (the inner face); posts 11 to 13 along its walls;
- at post 9, a young Hist and its dead twin on one enable parent (the living one enabled by it, the dead one its
  opposite), as the Hist places' living and dead states are made (place-story), the parent's formids.json key
  `ref:hist-parent`; station 12 switches the parent off;
- open ground about 1,800 units north of post 6 (station 6's bandit and mudcrab) with navmesh to it.

    python3 -m tools.questform.provingground.stations write
    python3 -m tools.questform.provingground.stations check
    python3 -m tools.questform.provingground.stations ready <dir>   the forms whose things all have spots
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from tools.questform.provingground import tally as tl

HERE = Path(__file__).resolve().parent
FORMS = HERE / "forms"
EXPECT = HERE / "expect"
PLACE = "proving-ground"
PLUGIN = "ArgoniaProvingGround.esp"
NW_WORLD = "000800:ArgoniaNewWorld.esm"
# the proving ground's centre in the map's own numbering (frame.source_cell: game cell (1, -115) at shift zero), Valley
# of Storms, measured by its place draft: flat dry ground at 200 to 224 over source x 5200..9200 (posts 1 to 10), no
# water, trees or rocks on the strip, outside the margin band, 369 m from the nearest place and about 585 m from
# Stormhold; made the world's through the origin at use (centre()), so a move of the origin moves it too
SOURCE_CENTRE = (7200.0, -469700.0)


def centre() -> tuple[float, float]:
    """The ground's centre in world units: the map's numbering moved by the world's origin (tools/newworld/frame)."""
    from tools.newworld import frame
    return SOURCE_CENTRE[0] + frame.SHIFT_UNITS[0], SOURCE_CENTRE[1] + frame.SHIFT_UNITS[1]
PERSON = "01412F:Skyrim.esm"                   # an Argonian base (Neetrenaza), templated under each keeper's own name
CREATURE = "0E4011:Skyrim.esm"                 # a mudcrab
DEER = "0CF89D:Skyrim.esm"                     # a deer (EncDeer), the marsh's own prey: it flees, and nothing fights it
CHEST = "06B30E:Skyrim.esm"                    # a chest (NobleChest01); the builder gives each its own exact contents
TRAPDOOR = "0E9E07:Skyrim.esm"                 # a trapdoor (FarmBTrapdoor01): station 5's own door to unlock
LEVER = "0F13AC:Skyrim.esm"                    # a lever (defaultPuzzleLever01NoFurn)
MARKER = "00003B:Skyrim.esm"                   # an XMarker
BEDROLL = "036ED3:Skyrim.esm"                  # a bed roll (Bedroll01): where the player sleeps outside
ALCHEMY = "0BAD0C:Skyrim.esm"                  # an alchemy lab (CraftingAlchemyWorkbench)
RESTORE_HEALTH = "03EB15:Skyrim.esm"           # AlchRestoreHealth: the effect of a made healing potion
ITEMS = {"token": "00000A:Skyrim.esm", "lockpick": "00000A:Skyrim.esm", "salt": "034CDF:Skyrim.esm",
         "garlic": "034D22:Skyrim.esm", "note": "0E1640:Skyrim.esm",
         "stew": "064B3A:Skyrim.esm", "flower": "077E1C:Skyrim.esm", "wheat": "04B0BA:Skyrim.esm",
         "healing": "03EADD:Skyrim.esm", "amethyst": "06851E:Skyrim.esm",
         "jar": "0FBC3A:Skyrim.esm"}
BOOKS = {ITEMS["note"]}                        # items the game holds as books: the reader's item table names none
# the names the player sees of the items a station gives, takes or asks for, as the game shows them (the reader
# names them from the game; base_faults holds this table to the load order's own names)
ITEM_NAMES = {"00000A:Skyrim.esm": "Lockpick", "034CDF:Skyrim.esm": "Salt Pile", "034D22:Skyrim.esm": "Garlic",
              "0E1640:Skyrim.esm": "Ulfr's Book", "077E1C:Skyrim.esm": "Blue Mountain Flower", "04B0BA:Skyrim.esm": "Wheat",
              "03EADD:Skyrim.esm": "Potion of Minor Healing", "06851E:Skyrim.esm": "Flawless Amethyst",
              "0FBC3A:Skyrim.esm": "Torchbug in a Jar",
              "000804:Magic.esp": "Spell Tome: Mark",
              "000803:Magic.esp": "Spell Tome: Recall", "900029:Argonia.esp": "Spell Tome: Conjure Mudcrab"}
# Magic Expanded's tomes of Mark and Recall and the spells they teach (station 35): the magic plan's two spells, whose
# sellers (Stormhold, Thorn, Soulrest) are not built yet; the patch plugin re-costs the spells to 40 magicka
TOME_MARK, TOME_RECALL = "000804:Magic.esp", "000803:Magic.esp"
SPELL_MARK, SPELL_RECALL = "000A8C:Magic.esp", "000A8E:Magic.esp"
# and our own summon of a marsh creature, a tome of the magic patch in Argonia.esp (Conjure Mudcrab, Novice, 107)
TOME_SUMMON, SPELL_SUMMON = "900029:Argonia.esp", "900028:Argonia.esp"
POTION_MAGICKA = "03EAF7:Skyrim.esm"           # FortifyMagicka01, Potion of Extra Magicka: more magicka for a minute
SPELL = "02B96B:Skyrim.esm"                    # Frostbite: a load-order spell taught under our name
SPELL_NAME = "Proving Frost"
# a trade's pick (MN01's battlemage): three load-order spells taught in one stage, each after its school's skill
PICK = [("Destruction", "900000:Argonia.esp", "Sludge"), ("Alteration", "900060:Argonia.esp", "Lesser Swift Swim"),
        ("Conjuration", "900028:Argonia.esp", "Conjure Mudcrab")]


def taught(spell):
    """The spell the player holds once SPELL is taught under SPELL_NAME: the builder's copy carrying that name, by its
    key in the stations' formids.json (`spell:<form key>`), so the recorder asks for the spell the player learns."""
    ids = json.loads(Path(__file__).with_name("formids.json").read_text())
    got = ids["ids"]["questform"].get("spell:" + spell)
    if got is None:   # taught under the winning record's own name (no copy: the spell itself), or not built yet
        return spell
    return f"{int(got, 16) & 0xFFFFFF:06X}:{PLUGIN}"
BOUNTY_FACTION = "10CEE9:Skyrim.esm"
ENEMY_FACTION = "039F26:Skyrim.esm"

# --- the stations ------------------------------------------------------------------------------------------------
# post: where the keeper stands, numbered west to east along the ground's path (outside) or the hall's wall (inside)
# steps: [what the player does, the stage the step's `when` waits for, [expect lines]]
# covers: the shapes and adjacencies the station proves (tally ids)

STATIONS = [
    {"id": "pg01", "post": 1, "title": "Talk and what it gives",
     "why": "the most used block: a line outside moves a stage, and the stage's results run, each read back",
     "covers": ["trigger.line:topic:person@outside", "start.line", "result.give_item", "result.give_gold",
                "result.set_number", "result.add_number", "result.join_faction", "result.set_rank",
                "result.raise_skill", "result.show_message", "result.change_regard:person@outside",
                "result.mark_on_map:marker@outside", "result.make_enemy", "result.set_bounty", "result.take_item",
                "result.take_gold", "result.leave_faction", "result.make_peace", "gate.number",
                "gate.item", "gate.gold", "gate.skill", "gate.stage", "gate.alive", "objective.marker:person",
                "objective.marker:marker", "result.set_stage",
                "trigger.line:topic:person@outside > trigger.line:topic:person@outside",
                "start.line > trigger.line:topic:person@outside", "line.results"]},
    {"id": "pg02", "post": 2, "title": "Speaks first, and answers",
     "why": "the one force-greet package and a question's answers, as the opening and the faction joins use them",
     "covers": ["trigger.line:speaks_first:person@outside", "trigger.line:answer:person@outside",
                "trigger.line:speaks_first:person@outside > trigger.line:topic:person@outside",
                "trigger.line:speaks_first:person@outside > trigger.line:answer:person@outside",
                "trigger.line:topic:person@outside > trigger.line:speaks_first:person@outside",
                "trigger.line:topic:person@inside > trigger.line:speaks_first:person@outside"]},
    {"id": "pg03", "post": 3, "title": "Take a thing outside and hand it in",
     "why": "the take alias on a thing lying in the open, then a line gated on holding it",
     "covers": ["trigger.take:thing@outside", "objective.marker:thing",
                "trigger.take:thing@outside > trigger.take:container@outside",
                "trigger.line:topic:person@outside > trigger.take:thing@outside",
                "trigger.take:thing@outside > trigger.line:topic:person@outside"]},
    {"id": "pg04", "post": 4, "title": "Open a chest outside, take from it, tell the hall",
     "why": "a use on a container in the open, a take from it, then a line from a person in the room",
     "covers": ["trigger.use:container@outside", "trigger.take:container@outside", "objective.marker:container",
                "trigger.line:topic:person@outside > trigger.take:container@outside",
                "trigger.take:container@outside > trigger.line:topic:person@inside",
                "trigger.take:container@outside > trigger.line:topic:person@outside",
                "trigger.take:container@outside > trigger.take:container@outside",
                "trigger.line:topic:person@inside > trigger.line:topic:person@outside",
                "trigger.line:topic:person@outside > trigger.line:topic:person@inside"]},
    {"id": "pg05", "post": 11, "title": "The hall: a chest, a thing, a book, a recipe and a room of your own",
     "why": "the same blocks in an interior cell, where the builder lays aliases and markers in another cell",
     "covers": ["trigger.line:topic:person@inside", "trigger.use:container@inside", "trigger.take:container@inside",
                "trigger.use:read:book@inside", "result.give_ownership:container@inside", "result.give_ownership:thing@inside",
                "result.give_ownership:activator@inside", "result.own_room",
                "result.open_recipe", "objective.marker:book",
                "trigger.line:topic:person@inside > trigger.line:topic:person@inside",
                "trigger.line:topic:person@inside > trigger.take:container@outside",
                "trigger.line:topic:person@inside > trigger.take:thing@outside",
                "trigger.use:container@inside > trigger.take:container@inside",
                "trigger.take:thing@inside > trigger.use:container@inside",
                "trigger.take:thing@inside > trigger.use:read:book@inside",
                "result.open_recipe + trigger.take:thing@inside",
                "trigger.take:thing@outside > trigger.line:topic:person@inside"]},
    {"id": "pg06", "post": 5, "title": "Unlock the hall door and go in",
     "why": "an unlock result opening the door (a trapdoor of the station's own) that the next stage's use trigger waits on",
     "covers": ["result.unlock_door:door@outside", "trigger.use:door@inside", "trigger.use:door@outside",
                "trigger.take:thing@inside", "trigger.use:activator@outside > trigger.use:door@outside",
                "objective.marker:door", "result.unlock_door:door@outside + trigger.use:door@outside",
                "trigger.line:topic:person@outside > trigger.use:door@outside",
                "trigger.use:door@inside > trigger.take:thing@inside",
                "trigger.take:thing@inside > trigger.use:door@inside"]},
    {"id": "pg07", "post": 12, "title": "A creature let loose in the hall",
     "why": "a creature switched on away from the player, killed, and its body searched",
     "covers": ["result.switch_on:creature@inside", "trigger.death:creature@inside", "objective.marker:creature",
                "result.switch_on:creature@inside + trigger.death:creature@inside",
                "trigger.use:door@outside > trigger.death:creature@inside",
                "trigger.use:door@inside > trigger.death:creature@inside",
                "trigger.death:creature@inside > trigger.take:thing@inside",
                "trigger.line:topic:creature@inside",
                "trigger.line:topic:person@outside > trigger.line:topic:creature@inside"]},
    {"id": "pg08", "post": 6, "title": "A bandit who speaks first and draws",
     "why": "a person switched on outside who speaks first, turns hostile on an answer, dies and is searched",
     "covers": ["result.switch_on:person@outside", "result.speaker_hostile", "trigger.death:person@outside",
                "result.teach_spell:load_order_spell", "trigger.death:creature@outside", "result.switch_on:creature@outside",
                "result.switch_on:person@outside + trigger.line:speaks_first:person@outside",
                "trigger.line:topic:person@outside > trigger.death:person@outside",
                "trigger.line:answer:person@outside > trigger.death:person@outside",
                "trigger.death:person@outside > trigger.take:thing@outside",
                "result.teach_spell:load_order_spell + trigger.death:person@outside"]},
    {"id": "pg09", "post": 13, "title": "A lever, and a person in the hall",
     "why": "an activator used inside, and a person switched on inside who is then killed",
     "covers": ["trigger.use:activator@inside", "result.switch_on:person@inside", "trigger.death:person@inside",
                "objective.marker:activator", "result.switch_off:activator@inside",
                "trigger.use:activator@inside > trigger.death:person@inside",
                "result.switch_on:person@inside + trigger.death:person@inside", "trigger.line:speaks_first:person@inside"]},
    {"id": "pg10", "post": 7, "title": "Things outside: a note, a shrine and a switch",
     "why": "a book read in the open, a thing switched on and then used, an activator used outside",
     "covers": ["trigger.use:read:book@outside", "result.switch_on:thing@outside", "result.switch_on:container@outside",
                "trigger.use:activator@outside", "result.switch_off:person@outside",
                "result.switch_on:thing@outside + trigger.use:read:book@outside",
                "trigger.use:read:book@outside > trigger.take:container@outside",
                "trigger.take:thing@outside > trigger.use:activator@outside", "trigger.use:container@outside"]},
    {"id": "pg11", "post": 8, "title": "One quest moving another",
     "why": "a stage starting a second quest, a third started by the first's stage, the first completing",
     "covers": ["result.start_quest", "trigger.quest_stage", "start.quest_stage", "start.game", "ending.completed",
                "trigger.quest_stage > trigger.quest_stage", "trigger.quest_stage > trigger.line:topic:person@outside"],
     "parts": 3},
    {"id": "pg12", "post": 9, "title": "The Hist's two states",
     "why": "a place quest state: one enable parent switched off shows the dead twin, as the Hist's endings do",
     "covers": ["result.switch_off:enable_parent@outside"]},
    {"id": "pg14", "post": 14, "title": "A chest by the hall door",
     "why": "a container opened in a room, then the room's door used to leave it",
     "covers": ["trigger.use:container@inside > trigger.use:door@inside"]},
    {"id": "pg15", "post": 15, "title": "A choice on a message box, then a hearing after a fade",
     "why": "a take in the hall opens a message box whose buttons are shown by condition; one button's stage fades to "
            "black for a hearing and back",
     "covers": ["result.choice", "result.fade", "result.choice > result.fade",
                "trigger.take:thing@inside > result.choice"]},
    {"id": "pg16", "post": 16, "title": "A fade to black after which a person is gone",
     "why": "leaving the hall by its door fades the screen; behind the black a person is switched off, then it fades "
            "back in",
     "covers": ["result.fade_gone", "trigger.use:door@inside > result.fade_gone"]},
    {"id": "pg17", "post": 17, "title": "A stage that kills one named person",
     "why": "a stage's row kills a person in the hall, and the death moves the quest on as any death does",
     "covers": ["result.kill:person@inside"]},
    {"id": "pg18", "post": 21, "title": "The character menu at a stage",
     "why": "a line's stage opens the character menu, where the player gives their name, as a new game's does",
     "covers": ["result.character_menu"]},
    {"id": "pg19", "post": 22, "title": "The ending vision",
     "why": "the main quest's ending: the fade, switches behind the black, the vision's messages in turn, the fade back",
     "covers": ["result.ending_scene"]},
    {"id": "pg20", "post": 23, "title": "An arrival moves the quest",
     "why": "the player walking into a trigger box at a place moves the quest on; the next step is in the hall",
     "covers": ["trigger.arrive:marker@outside", "trigger.arrive:marker@outside > trigger.line:topic:person@inside"]},
    {"id": "pg21", "post": 24, "title": "A fight that ends in a yield",
     "why": "a line starts a fight; beaten, the person drops to a knee and yields instead of dying, which moves the "
            "quest, and they talk again, no longer hostile",
     "covers": ["trigger.yield:person@outside", "trigger.yield:person@outside > trigger.line:topic:person@outside"]},
    {"id": "pg22", "post": 25, "title": "A spell cast in front of a person as a test",
     "why": "an Illusion spell cast at the person opens their line; a Frostbite at another sets the next stage, after "
            "which a thing is taken",
     "covers": ["gate.cast", "trigger.cast:person@outside", "trigger.cast:person@outside > trigger.take:thing@outside"]},
    {"id": "pg23", "post": 26, "title": "A power learnt with the word wall's look",
     "why": "a line's stage plays the word-giving effect and the word wall's sound, then teaches the power",
     "covers": ["result.learn_power", "trigger.line:topic:person@outside > result.learn_power"]},
    {"id": "pg24", "post": 27, "title": "A quest found by a take or a death",
     "why": "two quests with no giver: one starts when a thing at its site is taken, one when a creature there dies; "
            "each then sends the player to a person",
     "covers": ["start.found:take", "start.found:death", "start.found:take > trigger.line:topic:person@outside",
                "start.found:death > trigger.line:topic:person@outside"],
     "parts": 2},
    {"id": "pg25", "post": 28, "title": "A place that changes after a line ends",
     "why": "two sets of things on two markers, each switched behind a fade as days pass: the first line swaps the old "
            "crate for two new ones, the second adds a trader and her crate, as a post grows in steps",
     "covers": ["ref.enable_set"]},
    {"id": "pg26", "post": 29, "title": "An ending scene with speakers",
     "why": "a stage plays a scene: two people speak their lines in turn, each by their own alias, and the last line ends "
            "the quest",
     "covers": ["result.play_scene"]},
    {"id": "pg27", "post": 30, "title": "An ally called by one power and sent home by another",
     "why": "a stage teaches two powers: the call brings the ally beside you to follow you, the other sends them home",
     "covers": ["result.give_ally"]},
    {"id": "pg28", "post": 31, "title": "Your first theft starts a quest; a visitor wakes you",
     "why": "a quest with no giver starts on the player's first theft; sleeping then brings a visitor beside the player, "
            "who speaks first",
     "covers": ["trigger.theft", "trigger.wake", "result.bring_to_player", "trigger.theft > trigger.wake",
                "trigger.wake > trigger.line:speaks_first:person@outside"]},
    {"id": "pg29", "post": 32, "title": "A defence with an hour to prepare",
     "why": "a line's stage shows a message and starts an hour's clock; at its end the raiders are switched on away from "
            "the player and come; their leader's death ends it",
     "covers": ["trigger.timer", "trigger.timer > trigger.death:person@outside"]},
    {"id": "pg30", "post": 33, "title": "A potion you made, handed in",
     "why": "a potion the player brews at the lab is taken for the stage; a bought potion of the same effect is not",
     "covers": ["result.take_made_potion"]},
    {"id": "pg31", "post": 34, "title": "A raider who stands with his camp",
     "why": "a hostile raider and a camp's keeper share the camp's group: the raider fights the player and never the "
            "keeper, as a bandit camp's fighters share one faction with everyone in it",
     "covers": ["ref.allies"]},
    {"id": "pg32", "post": 35, "title": "The tomes of Mark, Recall and a summon, to test the spells",
     "why": "the spell tomes of the magic plan's checks (Mark, Recall, and one summon of ours) lie in a chest outside until "
            "their sellers are built: taken one after the other, then read, so the player can test the spells",
     "covers": ["trigger.take:container@outside", "objective.marker:container",
                "trigger.line:topic:person@outside > trigger.take:container@outside",
                "trigger.take:container@outside > trigger.take:container@outside",
                "trigger.take:container@outside > trigger.line:topic:person@outside"]},
    {"id": "pg33", "post": 36, "title": "Two townsfolk talk when they meet",
     "why": "a town scene started as Skyrim's are, by the Actor Dialogue event: the two people at the post talk of their "
            "own accord when they stand together awake, near their spot and in their hours; walk away and the scene "
            "ends; a day later they can talk again",
     "covers": ["start.actor_dialogue"]},
    {"id": "pg34", "post": 37, "title": "A hearing heard the first time you come in",
     "why": "an overheard scene in a room started as Understone Keep's court is: a quest hidden from the game's start, "
            "a set-stage box just inside the hall's door sets the stage that plays the scene, the two people speak in "
            "turn where they stand, and coming in again plays nothing",
     "covers": ["trigger.arrive:marker@inside", "trigger.arrive:marker@inside > result.play_scene"]},
    {"id": "pg35", "post": 38, "title": "A chest and a mat given to you",
     "why": "a line's stage makes the keeper's chest and the place's sleeping mat by post 38 the player's, as a quest "
            "gives a room's chest and bed: taking from the chest is no theft, and sleeping on the mat is allowed",
     "covers": ["result.give_ownership:container@outside", "result.give_ownership:thing@outside"]},
    {"id": "pg36", "post": 39, "title": "A locked door that moves the quest only once it is open",
     "why": "a trapdoor with a Novice lock: trying it and backing out of the lock moves nothing; picking it and opening "
            "it moves the stage, as a cage door a quest waits on",
     "covers": ["trigger.open:door@outside", "trigger.line:topic:person@outside > trigger.open:door@outside",
                "trigger.arrive:marker@outside > trigger.open:door@outside",
                "trigger.arrive:marker@outside > trigger.line:topic:person@outside",
                "trigger.open:door@outside > trigger.line:topic:person@outside"]},
    {"id": "pg37", "post": 40, "title": "A captive who stays in her cage",
     "why": "a held person (a captive of ours who does not fight) stands inside Skyrim's metal cage with its door Novice-"
            "locked; a mudcrab switched on beside it fights, hours pass, and she stays on her spot as Skyrim's caged "
            "captives do; her talk opens through the bars; the cage opened, she walks out by its door and away to a "
            "marker; the ending switches her away",
     "covers": ["ref.held", "ref.held.freed"]},
    {"id": "pg38", "post": 41, "title": "Regard raised indoors",
     "why": "a person in the hall whose stage raises her regard of the player by one: a stranger before, a friend after",
     "covers": ["result.change_regard:person@inside"]},
    {"id": "pg39", "post": 42, "title": "Ask around: the way told at once",
     "why": "while a stage sends the player to a place, two people by the post hold a topic named for it and tell the way "
            "at once; it is gone once the player arrives; a teller with a core line open offers only that line until it "
            "is said (blocks.md \"Ask around\": direct)",
     "covers": ["line.tells"]},
    {"id": "pg40", "post": 43, "title": "Ask around: a hint, then the telling",
     "why": "the giver names only where to ask; two people there hint and offer a (Persuade) answer at Speech 50 with its "
            "fallback, a (25 gold) answer that takes the gold, and a way to leave; the telling sets the told stage whose "
            "journal writes the way down (blocks.md \"Ask around\": hint, then tell)",
     "covers": ["stage.told"]},
    {"id": "pg41", "post": 44, "title": "A place's own person leaves his post and leads",
     "why": "a person the places plugin stands (Ashgate's Naa-wulm, a cutter whose day's sandbox is 1,600 units west of "
            "the way in), held by no other quest: an item taken at the way in sets stage 10; he walks the gap and speaks "
            "first, the menu open on his opening with two answers and none of his place talk; the stage stays 10 until "
            "an answer; walked away from, he greets again; after the answer sets 20 his routine and place talk return",
     "covers": ["line.leads:existing"]},
    {"id": "pg42", "post": 45, "title": "An exchange in order: a report, a hand-in, a choice",
     "why": "a report topic whose reply goes on to a hand-in offered only while the player holds the jar, then two "
            "choices that each set the stage; the report's reply also goes straight to the choices for a player without "
            "the jar; no step of the chain is a topic of its own, so walking away mid-chain leaves only the report "
            "(MQ104 05DD45, MS05 0534DF; mn03's Heem-Jasa)",
     "covers": ["line.chain"]},
    {"id": "pg43", "post": 46, "title": "A quest starts with a thing made in a pack",
     "why": "a quest started by another quest's stage holds a thing created in a container it places, listed before the "
            "container as MN05's jar in Keel-Raa's pack is: the builder fills the container's alias first, so the quest "
            "starts (MN04 stage 90 starting MN05)",
     "covers": ["start.quest_stage", "ref.created:container"]},
    {"id": "pg13", "post": 10, "title": "Who must live (walk last: it kills)",
     "why": "a person the quest cannot go on without, and one needed only until a stage; the failed ending",
     "covers": ["must_live.fail", "must_live.until", "gate.dead", "ending.failed"]},
]

# shapes a record holds that the form refuses: no station; the record is rewritten (quest-write)
REFUSED = ["result.refused.door_access"]


# --- building one station's form ---------------------------------------------------------------------------------
def _posts() -> dict:
    """The place's posts (newworld/places/proving-ground/posts.json), each as the form's `at`: the one source of where a
    station stands; empty before the place has marked them."""
    try:
        return json.loads((tl.REPO / "newworld/places" / PLACE / "posts.json").read_text())["posts"]
    except (OSError, ValueError, KeyError):
        return {}


NEEDS: list[str] = []      # spots a station needs that posts.json lacks: `stations check` names them


def _spot(post: int, inside: bool, dx: float = 0.0, dy: float = 0.0, thing: bool = False, side: str | None = None) -> dict | None:
    """A station's spot from the place's posts.json, never a computed placeholder: outside a keeper or person at the
    post's `at`, a thing at its `things`; inside the hall a keeper at `at`, what stands beside them at `beside`. A
    second thing of one post is (dx, dy) off that spot. A post posts.json lacks is a need the place agent seats by
    hand (NEEDS, named by `stations check`)."""
    row = _posts().get(str(post))
    side = side or ("beside" if inside and (dx or dy) else "things" if thing and not inside else "at")
    if not row or side not in row or bool(row[side].get("interior")) != inside:
        NEEDS.append(f"post {post}{' (hall)' if inside else ''} has no `{side}` spot in posts.json")
        return None
    at = dict(row[side])
    if side != "beside":
        at["x"], at["y"] = at["x"] + dx, at["y"] + dy
    at.pop("rz", None)
    return at



def _ground(name: str) -> dict | None:
    """A spot named in posts.json, never arithmetic on another entry: a top-level entry's `at` (`trigger_ground`,
    `brawl`), or a post's own entry (`post:24` its keeper's `at`, `post:24.things` its things' spot). A name
    posts.json lacks is a need (NEEDS), named by `stations check`."""
    try:
        doc = json.loads((tl.REPO / "newworld/places" / PLACE / "posts.json").read_text())
    except (OSError, ValueError):
        doc = {}
    if name.startswith("post:"):
        n, _, side = name[5:].partition(".")
        spot = (doc.get("posts", {}).get(n) or {}).get(side or "at")
    else:
        spot = (doc.get(name) or {}).get("at") if isinstance(doc.get(name), dict) else None
    if not isinstance(spot, dict):
        NEEDS.append(f"posts.json has no `{name}` ground")
        return None
    at = dict(spot)
    at.pop("rz", None)
    return at


def _spot_of(qid: str, ref: str) -> dict | None:
    """The spot the place studio holds for a station's thing (the place's quests.jsonl row), as a form's `at`."""
    from tools.questform.compile import spot_at
    return spot_at(qid, ref, PLACE)


def _formid(key: str) -> str | None:
    """A form of the drafted place by its formids.json key (`space:hall`, the hall's cell; `door:hall`, its outer
    door; `door:hall-in`, its inner face), or None before the place is drafted."""
    f = tl.REPO / "newworld/places" / PLACE / "formids.json"
    try:
        local = json.loads(f.read_text()).get(key)
    except (OSError, ValueError):
        return None
    return None if local is None else f"{local:06X}:ArgoniaNWPlaces.esp"


def place_ref(key: str) -> dict | None:
    """The place's own row (spaces/<space>/refs.jsonl) of the thing its formids.json `key` names, with its space."""
    d = tl.REPO / "newworld/places" / PLACE
    try:
        ids = json.loads((d / "formids.json").read_text())
    except (OSError, ValueError):
        return None
    want = ids.get(key)
    rid = next((k[4:] for k, v in ids.items() if v == want and k.startswith("ref:") and k != key), None)
    for f in sorted((d / "spaces").glob("*/refs.jsonl")):
        for ln in f.read_text().splitlines():
            if ln.strip() and json.loads(ln).get("id") == rid:
                return json.loads(ln) | {"space": f.parent.name}
    return None


def _row_at(row: dict) -> dict | None:
    x, y, z = (float(v) for v in row["pos"])
    if row["space"] == "exterior":
        return {"cell": NW_WORLD, "interior": False, "x": x, "y": y, "z": z, "rz": float(row.get("rot", [0, 0, 0])[2])}
    cell = _formid(f"space:{row['space']}")
    return {"cell": cell, "interior": True, "x": x, "y": y, "z": z, "rz": float(row.get("rot", [0, 0, 0])[2])} if cell else None


def existing_faults() -> list[str]:
    """Every station form's use of a thing the place stands (an `existing` placement) against the place's own row:
    the same spot (within 2 units) and the same lock. A form that guesses a door's place or gives it a lock of its
    own would build a door that differs from the one the player meets, and a lock one station sets binds every
    station that walks through it."""
    d = tl.REPO / "newworld/places" / PLACE
    try:
        ids = json.loads((d / "formids.json").read_text())
    except (OSError, ValueError):
        return []
    by_id = {f"{v:06X}:ArgoniaNWPlaces.esp": k for k, v in ids.items() if not k.startswith("ref:")}
    out = []
    import math
    for f in sorted(FORMS.glob("*.json")):
        form = json.loads(f.read_text())
        for r in form["refs"]:
            key = by_id.get((r["placement"] or {}).get("existing", ""))
            if key is None:
                continue
            row = place_ref(key)
            if row is None:
                out.append(f"{f.name}: {r['id']} names {key}, which the place has no row for")
                continue
            at, want = r.get("at"), _row_at(row)
            if not at or not want or math.dist((at["x"], at["y"], at["z"]), (want["x"], want["y"], want["z"])) > 2:
                out.append(f"{f.name}: {r['id']} stands at {at and (at['x'], at['y'], at['z'])}, the place's {key} at "
                           f"{want and (want['x'], want['y'], want['z'])}")
            if (r.get("lock") or None) != (row.get("lock") or None):
                out.append(f"{f.name}: {r['id']} has lock {r.get('lock')}, the place's {key} {row.get('lock')}")
    return out


def _room_cell() -> str | None:
    return _formid("space:hall")


UNDRAFTED = "000000:ArgoniaNWPlaces.esp"    # a form the place's draft has not made yet: the form check refuses it


class Form:
    def __init__(self, st: dict, part: str = ""):
        self.sid = st["id"] + part
        self.qid = f"quest.pg.{self.sid}"
        self.edid = f"ARG_PG_{self.sid.upper()}"
        self.form = {"version": 1, "names": {}, "quest": {"id": self.qid, "editor_id": self.edid,
                     "name": f"Proving Ground {st['post']:02d}{part.upper()}: {st['title']}", "kind": "minor",
                     "start": {"by": "game", "stage": 0}},
                     "stages": [], "objectives": [], "refs": [], "lines": [], "triggers": [], "must_live": []}
        self.st = st
        self.inside: set[str] = set()
        self.steps: list[tuple[str, list[str], list[str]]] = []
        self.posts_spot: dict[str, dict | None] = {}     # each outside or hall ref's spot as posts.json now holds it
        self.offset_spot: dict[str, bool] = {}

    def ref(self, rid, kind, base_kind, base, inside=False, dx=0.0, dy=0.0, **extra):
        r = {"id": rid, "kind": kind, "enabled": extra.pop("enabled", True),
             "placement": {"base": {"kind": base_kind, "id": base}, "anchor": {"place": PLACE, "rule": extra.pop("rule", "navmesh" if kind == "person" else "surface")}}}
        if "container" in extra:
            r["placement"] = {"base": {"kind": base_kind, "id": base}, "container": extra.pop("container")}
        elif "carried_by" in extra:
            r["placement"] = {"base": {"kind": base_kind, "id": base}, "carried_by": extra.pop("carried_by")}
        else:
            post, side = extra.pop("post", self.st["post"]), extra.pop("side", None)
            ground = extra.pop("ground", None)
            row_at = _spot_of(self.qid, rid)
            mark = len(NEEDS)
            want = _ground(ground) if ground else _spot(post, inside, dx, dy, thing=kind != "person", side=side)
            self.posts_spot[rid] = want
            # a spot (dx, dy) off its post's entry keeps that entry's height, which is not the ground's where it stands
            self.offset_spot[rid] = bool((dx or dy) and not ground and not inside)
            if row_at is not None:
                del NEEDS[mark:]       # the row stands for it; posts.json's own spot is only compared (spot_faults)
            at = row_at or want
            if at is not None:
                r["at"] = at
            if inside:
                self.inside.add(rid)
        if base == CHEST:
            r["contents"] = []          # exactly what the station puts in it, nothing of the base's own
        r.update(extra)
        self.form["refs"].append(r)
        return rid

    def door(self, rid, key, inside, **extra):
        return self.existing(rid, "door", key, inside, **extra)

    def existing(self, rid, kind, key, inside, **extra):
        """A thing the place's draft stands there (its formids.json `key`), used by the station as it is: its spot
        and its lock are the place's own row's (place_ref), never a station's guess, so no station locks a door
        another station walks through."""
        r = {"id": rid, "kind": kind, "enabled": True, "placement": {"existing": _formid(key) or UNDRAFTED}, **extra}
        row = place_ref(key)
        at = _row_at(row) if row else None
        if at is not None:
            r["at"] = at
        if row and row.get("lock"):
            r["lock"] = row["lock"]
        if inside:
            self.inside.add(rid)
        self.form["refs"].append(r)
        return rid

    def keeper(self, inside=False, held=False):
        """The station's keeper, sandboxing at his post; held (standing on his spot) where a door is within his
        sandbox's reach, which a sandbox would take him through."""
        return self.ref(f"person.{self.sid}.keeper", "person", "template_person", PERSON, inside,
                        name=f"Keeper {self.st['post']}", **({"held": True} if held else {}))

    def stage(self, n, journal, results=(), ending="none", shown=True):
        self.form["stages"].append({"number": n, "shown": shown, "ending": ending, "results": list(results),
                                    "journal": journal if shown else None})

    def objective(self, n, text, shown, done, targets):
        self.form["objectives"].append({"number": n, "text": text, "shown_at": shown, "completed_at": done,
                                        "targets": targets})

    def line(self, lid, speaker, prompt, text, first, last, results=(), conditions=(), kind="topic", answers=(),
             core=False, passing=False):
        self.form["lines"].append({"id": lid, "speaker": speaker, "kind": kind, "prompt": prompt, "text": text,
                                   "written": True, "conditions": list(conditions), "results": list(results),
                                   "first_stage": first, "last_stage": last, "answers": list(answers)}
                                  | ({"core": True} if core else {}) | ({"passing": True} if passing else {}))

    def trigger(self, kind, ref, frm, to, **extra):  # ref None: a trigger on the player (fixed up by the station)
        self.form["triggers"].append({"id": f"{kind}.{ref}.{frm}-{to}", "kind": kind, "ref": ref,
                                      "prerequisite": frm, "sets": to, **extra})

    def begin(self, keeper, to=10, results=(), last=0):
        self.line(f"{self.sid}.begin", keeper, f"Begin station {self.st['post']}.",
                  f"Station {self.st['post']}: {self.st['title']}.", 0, last, list(results) + [{"do": "set_stage", "stage": to}])

    def step(self, does, when, expect):
        self.steps.append((does, when, expect))

    def a(self, ref):  # a ref as the recorder names it: its quest's alias
        return f"alias:{self.edid}:{ref}"

    def name_items(self) -> None:
        """The form's `names`: each item a stage or line gives, takes or asks for that the game names, and that is
        not one of the form's own refs (a thing's own name is the item's)."""
        # as the reader writes them: `names` holds the items a stage or line gives, takes, asks for or cooks with that
        # are not a ref's own item; a thing lying loose or carried by a person shows its item's name, a thing in a
        # container or a book with its own text none, unless a stage or line also gives, takes or asks for it (then the
        # reader names the item, and the thing in the container with it)
        used = set()
        for blk in [s["results"] for s in self.form["stages"]] + [ln["results"] + ln["conditions"]
                                                                   for ln in self.form["lines"]]:
            for x in blk:
                used |= {x["item"]} if "item" in x else set()
                used |= {n["item"] for n in x.get("needs") or []}
                used |= {x["if_held"]} if "if_held" in x else set()
        def item(r):
            b = r["placement"].get("base") or {}
            return b.get("id") if b.get("kind") == "item" else None
        boxed = {item(r) for r in self.form["refs"] if "container" in r["placement"]}
        booked = {item(r) for r in self.form["refs"] if "text" in r} | BOOKS  # a book is no row of the item table
        shown = {item(r) for r in self.form["refs"] if "container" not in r["placement"] and "text" not in r}
        self.form["names"].update({k: ITEM_NAMES[k] for k in sorted((used - booked) | (shown - boxed) - {None})
                                   if k in ITEM_NAMES})
        for r in self.form["refs"]:
            b = (r["placement"].get("base") or {})
            if b.get("kind") == "item" and b["id"] in self.form["names"] and "text" not in r:
                r["name"] = ITEM_NAMES[b["id"]]

    def expect_text(self) -> str:
        out = [f"station {self.sid} {self.edid} Station {self.st['post']}: {self.st['title']}"]
        for i, (does, when, expect) in enumerate(self.steps, 1):
            if not when:  # nothing for the recorder to wait on: the walker's eyes judge it, from his stills
                assert not expect, f"{self.sid} step {i}: an expect with no when the recorder could wait on"
                out.append(f"eye {i} {does}")
                continue
            # a step whose expect only restates what it waits on passes the moment it starts: it proves nothing
            assert set(expect) - set(when), f"{self.sid} step {i}: its expect only restates its when; make it by eye"
            out.append(f"step {i} {does}")
            out += [f"when {w}" for w in when] + [f"expect {e}" for e in expect]
        return "\n".join(out) + "\n"


def build(st: dict) -> list[Form]:
    forms = globals()["_" + st["id"]](st)
    for f in forms:
        f.name_items()
    return forms


def _held(item, to):  # a take whose thing may already be held when its stage begins moves on at once
    return {"do": "set_stage", "stage": to, "if_held": item}


def _pg01(st):
    f = Form(st); k = f.keeper(); m = f.ref(f"marker.{f.sid}.post", "marker", "existing_base", MARKER, dx=200)
    fac = f"faction.{f.sid}.hands"
    give = [{"do": "give_item", "item": ITEMS["token"], "count": 1}, {"do": "give_gold", "amount": 10},
            {"do": "set_number", "number": f"{f.sid}.count", "value": 1},
            {"do": "add_number", "number": f"{f.sid}.count", "value": 1},
            {"do": "join_faction", "faction": fac}, {"do": "set_rank", "faction": fac, "rank": 1},
            {"do": "raise_skill", "skill": "Speech", "by": 1}, {"do": "change_regard", "ref": k, "by": 1},
            {"do": "mark_on_map", "ref": m}, {"do": "make_enemy", "faction": ENEMY_FACTION},
            {"do": "set_bounty", "faction": BOUNTY_FACTION, "amount": 0},
            {"do": "show_message", "text": "Station 1: the keeper's line ran its results."}]
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 1 gave me a token and ten gold and took me into the hands. He wants to test what I hold.", give)
    f.stage(20, "Keeper 1 took the token and the gold back and let me go from the hands.",
            [{"do": "take_item", "item": ITEMS["token"], "count": 1}, {"do": "take_gold", "amount": 10},
             {"do": "leave_faction", "faction": fac}, {"do": "make_peace", "faction": ENEMY_FACTION}],
            ending="completed")
    f.objective(10, "Ask Keeper 1 to test what you hold.", [10], [20], [k])
    f.begin(k)
    f.line(f"{f.sid}.test", k, "Test what I hold. (Persuade) (10 gold)", "You hold it all. Station 1: every gate held.",
           10, 10, [{"do": "set_stage", "stage": 20}],
           [{"is": "number_compare", "number": f"{f.sid}.count", "op": ">=", "value": 3},
            {"is": "item_count_at_least", "item": ITEMS["token"], "count": 1}, {"is": "gold_at_least", "gold": 10},
            {"is": "skill_at_least", "skill": "Speech", "value": 1},
            {"is": "stage_at_least", "quest": f.qid, "stage": 10}, {"is": "alive", "ref": k}])
    # a line that moves no stage and runs its own rows: the count the test above is gated on reaches 3 only by it
    f.line(f"{f.sid}.count", k, "Count me in.", "Counted. Station 1: a line ran its own rows.", 10, 10,
           [{"do": "add_number", "number": f"{f.sid}.count", "value": 1},
            {"do": "set_number", "number": f"{f.sid}.counted", "value": 1}],
           [{"is": "number_compare", "number": f"{f.sid}.counted", "op": "=", "value": 0}])
    f.line(f"{f.sid}.test-no", k, "Test what I hold. (Persuade) (10 gold)", "You do not hold it all yet.", 10, 10)
    f.step("ask Keeper 1 to begin", [f"stage {f.edid} >= 10"],
           [f"stage {f.edid} = 10", f"objective {f.edid} 10 shown", f"alias {f.edid} {k} filled",
            f"items player {ITEMS['token']} >= 1", f"enabled {f.a(m)} yes"])
    f.step("ask Keeper 1 to count you in, then to test what you hold (the test is offered only once counted)",
           [f"stage {f.edid} >= 20"],
           [f"done {f.edid} 20", f"objective {f.edid} 10 completed", f"items player {ITEMS['token']} = 0",
            f"quest {f.edid} completed"])
    return [f]


def _pg02(st):
    f = Form(st); k = f.keeper()
    h = f.ref(f"person.{f.sid}.hall", "person", "template_person", PERSON, True, dx=-200, name="Hall Keeper 2")
    f.stage(0, "", shown=False)
    f.stage(5, "Hall Keeper 2 sent me out to Keeper 2, who will speak to me first.")
    f.stage(20, "I answered Keeper 2's question. He wants a last word.")
    f.stage(30, "Keeper 2 had his last word.", ending="completed")
    f.objective(5, "Go out to Keeper 2 and answer him.", [5], [20], [k])
    f.objective(20, "Have a last word with Keeper 2.", [20], [30], [k])
    f.line(f"{f.sid}.send", h, "Begin station 2.", "Go out to Keeper 2. Station 2: he will speak first.", 0, 0,
           [{"do": "set_stage", "stage": 5}])
    # he leads: his opening is the Blocking branch's start topic while his force-greet is current; it moves no stage,
    # its answers (top-level topics it links to) do, so walking away leaves it open and he opens with it again
    f.line(f"{f.sid}.first", k, None, "You. Station 2: I spoke first, and I lead. Yes or no?", 5, 5,
           kind="speaks_first", answers=[f"{f.sid}.yes", f"{f.sid}.no"], core=True)
    for a in ("yes", "no"):
        f.line(f"{f.sid}.{a}", k, a.capitalize() + ".", f"{a.capitalize()} it is. Station 2: an answer moved the stage.",
               5, 5, [{"do": "set_stage", "stage": 20}], kind="answer", core=True)
    # core exchange first: his general topic waits until the core exchange (stage 5) has closed
    f.line(f"{f.sid}.general", k, "Anything else?", "Station 2: my general talk opens only after my question.", 20, 20)
    f.line(f"{f.sid}.last", k, "A last word.", "That is all. Station 2 is done.", 20, 20, [{"do": "set_stage", "stage": 30}])
    f.step("ask Hall Keeper 2 in the hall to begin", [f"stage {f.edid} >= 5"], [f"objective {f.edid} 5 shown"])
    f.step("walk out to Keeper 2: he walks up and, with no greeting of his voice before it, says his opening in the "
           "dialogue menu; only Yes and No are offered, not Anything else; the stage stays 5", [f"stage {f.edid} >= 5"],
           [f"objective {f.edid} 5 shown"])
    f.step("leave the menu without answering and step away; he comes back (or press E on him) and opens with the same "
           "line, Yes and No offered again; the stage stays 5", [f"stage {f.edid} >= 5"], [f"objective {f.edid} 5 shown"])
    f.step("answer him yes or no; Anything else is offered now", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 5 completed"])
    f.step("have the last word", [f"stage {f.edid} >= 30"], [f"quest {f.edid} completed"])
    return [f]


def _pg03(st):
    f = Form(st); k = f.keeper()
    item, other = ITEMS["salt"], ITEMS["garlic"]
    t = f.ref(f"thing.{f.sid}.bowl", "thing", "item", item, dx=300)
    c = f.ref(f"thing.{f.sid}.chest", "thing", "existing_base", CHEST, dx=500)
    g = f.ref(f"thing.{f.sid}.garlic", "thing", "item", other, container=c)
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 3 wants the salt pile by his post.", [_held(item, 20)])
    f.stage(20, "I have the salt pile. There is garlic in the chest beyond it.", [_held(other, 30)])
    f.stage(30, "I have the salt pile and the garlic. Keeper 3 will want them.")
    f.stage(40, "I gave Keeper 3 the salt pile and the garlic.",
            [{"do": "take_item", "item": item, "count": 1}, {"do": "take_item", "item": other, "count": 1}],
            ending="completed")
    f.objective(10, "Take the salt pile by Keeper 3's post.", [10], [20], [t])
    f.objective(20, "Take the garlic from the chest beyond it.", [20], [30], [g])
    f.objective(30, "Give Keeper 3 the salt pile and the garlic.", [30], [40], [k])
    f.begin(k); f.trigger("take", t, 10, 20); f.trigger("take", g, 20, 30)
    f.line(f"{f.sid}.hand", k, "Here they are.", "Good. Station 3 is done.", 30, 30,
           [{"do": "set_stage", "stage": 40}], [{"is": "item_count_at_least", "item": item, "count": 1}])
    f.step("ask Keeper 3 to begin", [f"stage {f.edid} >= 10"], [f"alias {f.edid} {t} filled"])
    f.step("take the salt pile", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 10 completed", f"items player {item} >= 1"])
    f.step("take the garlic from the chest", [f"stage {f.edid} >= 30"], [f"items player {other} >= 1"])
    f.step("give Keeper 3 both", [f"stage {f.edid} >= 40"], [f"items player {item} = 0", f"quest {f.edid} completed"])
    return [f]


def _pg04(st):
    f = Form(st); k = f.keeper()
    h = f.ref(f"person.{f.sid}.hall", "person", "template_person", PERSON, True, name="Hall Keeper 4")
    c = f.ref(f"thing.{f.sid}.chest", "thing", "existing_base", CHEST, dx=300)
    item = ITEMS["note"]
    n = f.ref(f"thing.{f.sid}.letter", "thing", "item", item, container=c)
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 4 says a letter is in the chest by his post.")
    f.stage(20, "I opened the chest by Keeper 4's post.", [_held(item, 30)])
    f.stage(30, "I have the letter. The hall keeper should hear of it.")
    f.stage(40, "I told the hall keeper about the letter.", ending="completed")
    f.objective(10, "Open the chest by Keeper 4's post.", [10], [20], [c])
    f.objective(20, "Take the letter from the chest.", [20], [30], [n])
    f.objective(30, "Tell Hall Keeper 4 in the hall.", [30], [40], [h])
    f.begin(k); f.trigger("use", c, 10, 20); f.trigger("take", n, 20, 30)
    f.line(f"{f.sid}.tell", h, "I have the letter.", "So I see. Station 4 is done.", 30, 30, [{"do": "set_stage", "stage": 40}])
    f.step("ask Keeper 4 to begin", [f"stage {f.edid} >= 10"], [f"alias {f.edid} {c} filled"])
    f.step("open the chest", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("take the letter", [f"stage {f.edid} >= 30"], [f"items player {item} >= 1", f"objective {f.edid} 30 shown"])
    f.step("tell Hall Keeper 4 in the hall", [f"stage {f.edid} >= 40"], [f"quest {f.edid} completed"])
    return [f]


def _pg05(st):
    f = Form(st); k = f.keeper(inside=True)
    c = f.ref(f"thing.{f.sid}.chest", "thing", "existing_base", CHEST, True, dx=120, owner=k)
    item = ITEMS["garlic"]
    t = f.ref(f"thing.{f.sid}.garlic", "thing", "item", item, container=c)
    b = f.ref(f"thing.{f.sid}.book", "thing", "item", ITEMS["note"], True, dx=-120, owner=k,
              text="Station 5: you read the notes.")
    m = f.ref(f"thing.{f.sid}.mat", "thing", "existing_base", BEDROLL, True, dy=-150, owner=k)
    f.stage(0, "", shown=False)
    f.stage(10, "The keeper in the hall gave me her chest, her sleeping mat and her notes; the garlic in the chest is mine.",
            [{"do": "give_ownership", "ref": c}, {"do": "give_ownership", "ref": b}, {"do": "give_ownership", "ref": m}])
    f.stage(20, "I opened the hall keeper's chest.", [_held(item, 30)])
    f.stage(30, "I have the garlic. The keeper left notes on the table.")
    f.stage(40, "I read the notes. The hall is mine to sleep in, and I can cook proving stew.",
            [{"do": "own_room", "cell": _room_cell() or UNDRAFTED},
             {"do": "open_recipe", "item": ITEMS["stew"], "at": "cookpot",
              "needs": [{"item": item, "count": 1}, {"item": ITEMS["salt"], "count": 1}]}], ending="completed")
    f.objective(10, "Open the hall keeper's chest.", [10], [20], [c])
    f.objective(20, "Take the garlic.", [20], [30], [t])
    f.objective(30, "Read the notes on the table.", [30], [40], [b])
    f.begin(k); f.trigger("use", c, 10, 20); f.trigger("take", t, 20, 30); f.trigger("use", b, 30, 40)
    f.step("ask the hall keeper (post 11) to begin", [f"stage {f.edid} >= 10"], [f"alias {f.edid} {c} filled"])
    f.step("open her chest", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("take the garlic", [f"stage {f.edid} >= 30"], [f"items player {item} >= 1", f"objective {f.edid} 30 shown"])
    f.step("read the notes", [f"stage {f.edid} >= 40"], [f"quest {f.edid} completed"])
    f.step("lie down on her sleeping mat: the prompt says Sleep, not Steal, and it lets you rest", [], [])
    return [f]


def _pg06(st):
    f = Form(st); k = f.keeper()
    lv = f.ref(f"thing.{f.sid}.lever", "thing", "existing_base", LEVER, dx=-150)
    h = f.ref(f"door.{f.sid}.trapdoor", "door", "existing_base", TRAPDOOR, dx=150, lock={"level": "key"})
    d = f.door(f"door.{f.sid}.hall-door", "door:hall", False)
    d2 = f.door(f"door.{f.sid}.hall-door-in", "door:hall-in", True)
    item = ITEMS["salt"]
    t = f.ref(f"thing.{f.sid}.salt", "thing", "item", item, True, dx=60)
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 5 says the lever by his post unlocks the trapdoor beside it.")
    f.stage(20, "I pulled the lever, and the trapdoor is unlocked.", [{"do": "unlock_door", "ref": h}])
    f.stage(30, "I opened the trapdoor. Keeper 5 left a salt pile in the hall.")
    f.stage(40, "I went into the hall.", [_held(item, 50)])
    f.stage(50, "I took the salt pile in the hall. I should go back out.")
    f.stage(60, "I came back out of the hall.", ending="completed")
    f.objective(10, "Pull the lever by Keeper 5's post.", [10], [20], [lv])
    f.objective(20, "Open the trapdoor.", [20], [30], [h])
    f.objective(30, "Go into the hall.", [30], [40], [d])
    f.objective(40, "Take the salt pile by the door.", [40], [50], [t])
    f.objective(50, "Leave the hall by its door.", [50], [60], [d2])
    f.begin(k); f.trigger("use", lv, 10, 20); f.trigger("use", h, 20, 30); f.trigger("use", d, 30, 40)
    f.trigger("take", t, 40, 50); f.trigger("use", d2, 50, 60)
    f.step("ask Keeper 5 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("pull the lever", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("open the trapdoor", [f"stage {f.edid} >= 30"], [f"objective {f.edid} 30 shown"])
    f.step("go in by the hall door", [f"stage {f.edid} >= 40"], [f"objective {f.edid} 40 shown"])
    f.step("take the salt pile", [f"stage {f.edid} >= 50"], [f"items player {item} >= 1"])
    f.step("leave by the door", [f"stage {f.edid} >= 60"], [f"quest {f.edid} completed"])
    return [f]


def _pg07(st):
    f = Form(st); k = f.keeper()
    d = f.door(f"door.{f.sid}.hall-door", "door:hall", False)
    c = f.ref(f"person.{f.sid}.crab", "person", "template_person", CREATURE, True, dx=200, enabled=False, hostile=True)
    item = ITEMS["lockpick"]
    t = f.ref(f"thing.{f.sid}.pick", "thing", "item", item, carried_by=c)
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 12 let a mudcrab loose in the hall.", [{"do": "switch_on", "ref": c}])
    f.stage(20, "I went into the hall after the mudcrab.")
    f.stage(30, "I killed the mudcrab.", [_held(item, 40)])
    f.stage(40, "I took the lockpick the mudcrab had swallowed.", ending="completed")
    f.objective(10, "Go into the hall.", [10], [20], [d])
    f.objective(20, "Kill the mudcrab in the hall.", [20], [30], [c])
    f.objective(30, "Take the lockpick from its body.", [30], [40], [t])
    f.begin(k); f.trigger("use", d, 10, 20); f.trigger("death", c, 20, 30); f.trigger("take", t, 30, 40)
    f.step("ask Keeper 12 by the hall door to begin", [f"stage {f.edid} >= 10"],
           [f"enabled {f.a(c)} yes", f"objective {f.edid} 10 shown"])
    f.step("go in by the hall door", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("kill the mudcrab", [f"stage {f.edid} >= 30"], [f"objective {f.edid} 20 completed"])
    f.step("take the lockpick", [f"stage {f.edid} >= 40"], [f"items player {item} >= 1", f"quest {f.edid} completed"])
    return [f]


def _pg08(st):
    # switched on outside by a line inside the hall: across the line between inside and outside (the ceiling's away)
    f = Form(st); k = f.keeper(inside=True)
    b = f.ref(f"person.{f.sid}.bandit", "person", "template_person", PERSON, dy=1800, enabled=False, name="Proving Bandit")
    # the crab is switched on with the bandit, while the player is in the hall (away), and stands 5,000 units up the
    # path beyond him, out of a mudcrab's reach: at 2,000 it saw the bandit, came down the path and killed him before
    # the player arrived
    cr = f.ref(f"person.{f.sid}.crab", "person", "template_person", CREATURE, dy=8000, enabled=False, hostile=True)
    item = ITEMS["lockpick"]
    key = f.ref(f"thing.{f.sid}.pick", "thing", "item", item, carried_by=b)
    f.form["names"][SPELL] = SPELL_NAME
    pick = []
    for skill, spell, name in PICK:     # a trade's pick: each school's skill raised, then its first spell taught
        f.form["names"][spell] = name
        pick += [{"do": "raise_skill", "skill": skill, "by": 5}, {"do": "teach_spell", "spell": spell}]
    f.stage(0, "", shown=False)
    f.stage(10, "Hall Keeper 6 taught me a frost spell and a battlemage's three, and sent me to the bandit up the path outside.",
            [{"do": "teach_spell", "spell": SPELL}, *pick, {"do": "switch_on", "ref": b}, {"do": "switch_on", "ref": cr}])
    f.stage(20, "The bandit spoke to me first.")
    f.stage(30, "I killed the bandit.", [_held(item, 40)])
    f.stage(40, "I took the bandit's pick. A mudcrab waits further up the path.")
    f.stage(50, "I killed the mudcrab by the bandit's spot.", ending="completed")
    f.objective(10, "Meet the bandit up the path.", [10], [20], [b])
    f.objective(20, "Kill the bandit.", [20], [30], [b])
    f.objective(30, "Take the pick from the bandit's body.", [30], [40], [key])
    f.objective(40, "Kill the mudcrab.", [40], [50], [cr])
    f.begin(k)
    words = "Station 6: I spoke first. Your purse or your life?"
    f.line(f"{f.sid}.first", b, None, words, 10, 10, kind="speaks_first", answers=[f"{f.sid}.never"])
    f.line(f"{f.sid}.never", b, "Never.", "Then die. Station 6: the speaker turned hostile.", 10, 10,
           [{"do": "set_stage", "stage": 20}, {"do": "speaker_hostile"}], kind="answer")
    f.trigger("death", b, 20, 30, choice=True); f.trigger("take", key, 30, 40); f.trigger("death", cr, 40, 50)
    f.step("ask Hall Keeper 6 in the hall to begin", [f"stage {f.edid} >= 10"],
           [f"spell {taught(SPELL)} known", *(f"spell {taught(sp)} known" for _, sp, _ in PICK),
            f"enabled {f.a(b)} yes", f"objective {f.edid} 10 shown"])
    f.step("walk out and up the path to the bandit: he speaks first, in the dialogue menu, and Never is offered; "
           "answer Never", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("kill him", [f"stage {f.edid} >= 30"], [f"objective {f.edid} 20 completed"])
    f.step("take his pick", [f"stage {f.edid} >= 40"], [f"items player {item} >= 1"])
    f.step("kill the mudcrab", [f"stage {f.edid} >= 50"], [f"quest {f.edid} completed"])
    return [f]


def _pg09(st):
    f = Form(st); k = f.keeper(held=True)
    lv = f.ref(f"thing.{f.sid}.lever", "thing", "existing_base", LEVER, True, dx=-150)
    # the thief turns on the player by his own words once the lever is pulled: a person made hostile by his base fights
    # everyone in the hall, and the hall's keepers kill him before the player's step
    p = f.ref(f"person.{f.sid}.thief", "person", "template_person", PERSON, True, dx=-50, enabled=False,
              name="Proving Thief")
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 13 let a thief into the hall and wants the lever in there pulled.", [{"do": "switch_on", "ref": p}])
    f.stage(20, "I pulled the lever. The thief came for me.")
    f.stage(30, "I killed the thief in the hall. Keeper 13 wants to hear it.")
    f.stage(40, "I told Keeper 13. He took the lever away.", [{"do": "switch_off", "ref": lv}], ending="completed")
    f.objective(10, "Pull the lever in the hall.", [10], [20], [lv])
    f.objective(20, "Kill the thief.", [20], [30], [p])
    f.objective(30, "Tell Keeper 13 outside.", [30], [40], [k])
    f.begin(k); f.trigger("use", lv, 10, 20); f.trigger("death", p, 20, 30, choice=True)
    f.line(f"{f.sid}.tell", k, "The thief is dead.", "Then the lever goes. Station 13 is done.", 30, 30,
           [{"do": "set_stage", "stage": 40}])
    words = "That lever was mine to pull. Station 13: I come for you."
    f.line(f"{f.sid}.out", p, None, words, 20, 20, [{"do": "speaker_hostile"}], kind="speaks_first", passing=True)
    f.step("ask Keeper 13 by the hall door to begin, then go in", [f"stage {f.edid} >= 10"], [f"enabled {f.a(p)} yes"])
    f.step("pull the lever: the thief speaks first and attacks", [f"stage {f.edid} >= 20"],
           [f"objective {f.edid} 20 shown"])
    f.step("kill the thief", [f"stage {f.edid} >= 30"], [f"objective {f.edid} 20 completed"])
    f.step("tell Keeper 13 outside", [f"stage {f.edid} >= 40"], [f"enabled {f.a(lv)} no", f"quest {f.edid} completed"])
    return [f]


def _pg10(st):
    f = Form(st); k = f.keeper(inside=True)
    look = f.ref(f"person.{f.sid}.lookout", "person", "template_person", PERSON, dx=-200, name="Proving Lookout")
    n = f.ref(f"thing.{f.sid}.note", "thing", "item", ITEMS["note"], dx=250, enabled=False,
              text="Station 7: the note you were sent out to read.")
    c = f.ref(f"thing.{f.sid}.box", "thing", "existing_base", CHEST, dx=400, enabled=False)
    item = ITEMS["garlic"]
    t = f.ref(f"thing.{f.sid}.garlic", "thing", "item", item, container=c)
    sh = f.ref(f"thing.{f.sid}.shrine", "thing", "existing_base", LEVER, dx=550)
    f.stage(0, "", shown=False)
    f.stage(10, "Hall Keeper 7 had a note laid out by post 7.", [{"do": "switch_on", "ref": n}, {"do": "switch_on", "ref": c}])
    f.stage(20, "I read the note. Garlic is in the box beside it.", [_held(item, 30)])
    f.stage(30, "I took the garlic. It goes on the shrine.")
    f.stage(40, "I laid the garlic on the shrine. Hall Keeper 7 will want to know.")
    f.stage(50, "I told Hall Keeper 7. Her lookout outside has gone home.", [{"do": "switch_off", "ref": look}],
            ending="completed")
    f.objective(10, "Read the note by post 7.", [10], [20], [n])
    f.objective(20, "Take the garlic from the box.", [20], [30], [t])
    f.objective(30, "Use the shrine.", [30], [40], [sh])
    f.objective(40, "Tell Hall Keeper 7 in the hall.", [40], [50], [k])
    f.begin(k); f.trigger("use", n, 10, 20); f.trigger("take", t, 20, 30); f.trigger("use", sh, 30, 40)
    f.line(f"{f.sid}.tell", k, "The garlic is on the shrine.", "Then my lookout can go home. Station 7 is done.", 40, 40,
           [{"do": "set_stage", "stage": 50}])
    f.step("ask Hall Keeper 7 in the hall to begin", [f"stage {f.edid} >= 10"], [f"enabled {f.a(n)} yes", f"enabled {f.a(c)} yes"])
    f.step("go out and read the note by post 7", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("take the garlic from the box", [f"stage {f.edid} >= 30"], [f"items player {item} >= 1"])
    f.step("use the shrine", [f"stage {f.edid} >= 40"], [f"objective {f.edid} 30 completed"])
    f.step("tell Hall Keeper 7", [f"stage {f.edid} >= 50"], [f"enabled {f.a(look)} no", f"quest {f.edid} completed"])
    return [f]


def _pg11(st):
    a, b, c = Form(st, "a"), Form(st, "b"), Form(st, "c")
    k = a.keeper()
    b.form["quest"]["start"] = {"by": "start_quest", "stage": 10}
    c.form["quest"]["start"] = {"by": "quest_stage", "quest": a.qid, "quest_stage": 30, "stage": 10}
    a.stage(0, "", shown=False)
    a.stage(10, "Keeper 8 started a second quest for me.", [{"do": "start_quest", "quest": b.qid, "stage": 10}])
    a.stage(20, "", [{"do": "set_stage", "stage": 30}], shown=False)
    a.stage(30, "The first quest is finished; a third began from it.", ending="completed")
    a.objective(10, "Ask Keeper 8 to move the second quest on.", [10], [20, 30], [k])
    a.begin(k)
    a.line(f"{a.sid}.on", k, "Move the second quest on.", "Done. Station 8: one quest moved another.", 10, 10,
           [{"do": "set_stage", "stage": 20}])
    bk = b.ref(f"person.{b.sid}.keeper", "person", "template_person", PERSON, dx=200, name="Keeper 8B")
    b.stage(10, "A second quest began from Keeper 8's first.")
    b.stage(20, "The first quest's stage moved the second.")
    b.stage(30, "The first quest's end moved the second again. Keeper 8B will close it.")
    b.stage(40, "Keeper 8B closed the second quest.", ending="completed")
    b.objective(10, "Ask Keeper 8 to move this quest on.", [10, 20], [30], [bk])
    b.objective(30, "Ask Keeper 8B to close this quest.", [30], [40], [bk])
    b.form["triggers"].append({"id": "quest_stage.pg11a.20", "kind": "quest_stage", "quest": a.qid, "quest_stage": 20,
                               "prerequisite": 10, "sets": 20})
    b.form["triggers"].append({"id": "quest_stage.pg11a.30", "kind": "quest_stage", "quest": a.qid, "quest_stage": 30,
                               "prerequisite": 20, "sets": 30})
    b.line(f"{b.sid}.close", bk, "Close the second quest.", "Closed. Station 8 is done.", 30, 30,
           [{"do": "set_stage", "stage": 40}])
    c.stage(10, "A third quest began when the first ended.", ending="completed")
    a.step("ask Keeper 8 to begin", [f"stage {a.edid} >= 10"], [f"quest {b.edid} running", f"stage {b.edid} = 10"])
    a.step("ask him to move the second quest on", [f"stage {a.edid} >= 30"],
           [f"quest {a.edid} completed", f"stage {b.edid} = 30", f"done {c.edid} 10"])
    a.step("ask Keeper 8B to close the second quest", [f"stage {b.edid} >= 40"], [f"quest {b.edid} completed"])
    return [a, b, c]


def _pg14(st):
    f = Form(st); k = f.keeper(inside=True)
    c = f.ref(f"thing.{f.sid}.chest", "thing", "existing_base", CHEST, True, dx=-80)
    d2 = f.door(f"door.{f.sid}.hall-door-in", "door:hall-in", True)
    f.stage(0, "", shown=False)
    f.stage(10, "The keeper at post 14 wants her chest by the door opened.")
    f.stage(20, "I opened the chest. Now out by the door.")
    f.stage(30, "I left the hall by its door.", ending="completed")
    f.objective(10, "Open the chest by the hall door.", [10], [20], [c])
    f.objective(20, "Leave the hall by its door.", [20], [30], [d2])
    f.begin(k); f.trigger("use", c, 10, 20); f.trigger("use", d2, 20, 30)
    f.step("ask the keeper at post 14 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("open the chest by the door", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("leave by the door", [f"stage {f.edid} >= 30"], [f"quest {f.edid} completed"])
    return [f]


def _pg12(st):
    f = Form(st); k = f.keeper(inside=True)
    parent = f.existing(f"marker.{f.sid}.hist-parent", "marker", "ref:hist-parent", False)
    f.stage(0, "", shown=False)
    f.stage(10, "Hall Keeper 9 says the young tree by post 9 dies when she gives the word.")
    f.stage(20, "The young tree by post 9 is dead.", [{"do": "switch_off", "ref": parent}], ending="completed")
    f.objective(10, "Ask Hall Keeper 9 to give the word.", [10], [20], [k])
    f.begin(k)
    f.line(f"{f.sid}.word", k, "Give the word.", "So be it. Station 9: go out and look at the tree.", 10, 10,
           [{"do": "set_stage", "stage": 20}])
    f.step("ask Hall Keeper 9 to begin", [f"stage {f.edid} >= 10"], [f"enabled {f.a(parent)} yes"])
    f.step("ask her to give the word, then go out to post 9", [f"stage {f.edid} >= 20"], [f"enabled {f.a(parent)} no"])
    return [f]


def _pg13(st):
    f = Form(st); k = f.keeper()
    f.form["quest"]["kind"] = "faction"     # a faction or main quest's must-live person shows the message once
    w = f.ref(f"person.{f.sid}.witness", "person", "template_person", PERSON, dx=200, name="Proving Witness")
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 10 needs his witness until I have spoken with her.")
    f.stage(20, "I spoke with the witness. Keeper 10 is the one the station cannot do without.")
    f.stage(30, "Keeper 10 let me go.", ending="completed")
    f.stage(90, "Keeper 10 is dead. Nobody else can finish station 10.", ending="failed")
    f.stage(91, "The witness is dead before I spoke with her. Nobody else can vouch.", ending="failed")
    f.objective(10, "Speak with the witness.", [10], [20], [w])
    f.objective(20, "Kill Keeper 10 (the station fails, as it should), or ask him to let you go.", [20], [30, 90], [k])
    f.begin(k)
    f.line(f"{f.sid}.vouch", w, "Vouch for me.", "I vouch. Station 10: from now on I may die.", 10, 10,
           [{"do": "set_stage", "stage": 20}], [{"is": "alive", "ref": k}])
    f.line(f"{f.sid}.go", k, "Let me go.", "Go, then.", 20, 20, [{"do": "set_stage", "stage": 30}])
    # the line a death opens is asked of the one who lives: the witness may die once she has vouched, and the keeper,
    # whose death ends the quest, says so
    f.line(f"{f.sid}.dead", k, "Is the witness dead?", "She is. Station 10: dead holds.", 20, 20,
           conditions=[{"is": "dead", "ref": w}])
    f.form["must_live"] = [{"ref": k, "fail_stage": 90, "main_message": True, "from": 10},
                           {"ref": w, "fail_stage": 91, "main_message": False, "from": 10, "to": 10}]
    f.step("ask Keeper 10 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("speak with the witness", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("kill the witness, who has vouched: the quest goes on; ask Keeper 10 whether she is dead", [], [])
    f.step("kill Keeper 10", [f"stage {f.edid} >= 90"], [f"quest {f.edid} failed", f"done {f.edid} 90"])
    return [f]


ZONE_BASE = "033F50:Skyrim.esm"                # defaultSetStageTRIG: an arrival's trigger box


def _pg15(st):
    f = Form(st); k = f.keeper(inside=True)
    t = f.ref(f"thing.{f.sid}.salt", "thing", "item", ITEMS["salt"], True, dx=160)
    n = f"{f.sid}.heard"
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 15 says the salt by her decides my case.", [_held(ITEMS["salt"], 20)])
    f.stage(20, "", [
        {"do": "choice", "text": "Station 15: how do you plead?", "buttons": [
            {"label": "Ask for a hearing", "stage": 30, "conditions": []},
            {"label": "Never shown", "stage": 31, "conditions": [{"is": "number_compare", "number": n, "op": "=", "value": 5}]},
            {"label": "Walk away", "stage": 31, "conditions": []}]}], shown=False)
    f.stage(30, "I asked for a hearing and was heard.", [
        {"do": "fade", "to": "black"}, {"do": "set_number", "number": n, "value": 1},
        {"do": "show_message", "text": "Station 15: the hearing, behind the black."}, {"do": "fade", "to": "clear"}],
        ending="completed")
    f.stage(31, "I walked away.", ending="completed")
    f.objective(10, "Take the salt by Keeper 15.", [10], [20], [t])
    f.begin(k); f.trigger("take", t, 10, 20)
    f.step("ask Keeper 15 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("take the salt: a box with two buttons opens (Ask for a hearing, Walk away)", [f"stage {f.edid} >= 20"],
           [f"done {f.edid} 20"])
    f.step("press Ask for a hearing: the screen goes black, the hearing's message shows, the screen comes back",
           [f"stage {f.edid} >= 30"], [f"done {f.edid} 30", f"quest {f.edid} completed"])
    return [f]


def _pg16(st):
    f = Form(st); k = f.keeper(inside=True)
    w = f.ref(f"person.{f.sid}.guest", "person", "template_person", PERSON, True, dx=-160, name="Hall Guest 16")
    d = f.door(f"door.{f.sid}.hall-in", "door:hall-in", True)
    f.stage(0, "", shown=False)
    f.stage(10, "Hall Keeper 16 says her guest will be gone once I leave the hall.")
    f.stage(20, "I left the hall. When the dark lifted, the guest was gone.", [
        {"do": "fade", "to": "black"}, {"do": "switch_off", "ref": w}, {"do": "fade", "to": "clear"}], ending="completed")
    f.objective(10, "Leave the hall by its door.", [10], [20], [d])
    f.begin(k); f.trigger("use", d, 10, 20)
    f.step("ask Hall Keeper 16 to begin", [f"stage {f.edid} >= 10"], [f"enabled {f.a(w)} yes"])
    f.step("leave the hall by its door: the screen goes black and comes back", [f"stage {f.edid} >= 20"],
           [f"enabled {f.a(w)} no", f"quest {f.edid} completed"])
    return [f]


def _pg17(st):
    f = Form(st); k = f.keeper(inside=True)
    v = f.ref(f"person.{f.sid}.doomed", "person", "template_person", PERSON, True, dx=160, name="Hall Doomed 17")
    f.stage(0, "", shown=False)
    f.stage(10, "Hall Keeper 17 says one word from her ends the man beside her.")
    f.stage(20, "", [{"do": "kill", "ref": v}], shown=False)
    f.stage(30, "The man beside her is dead.", ending="completed")
    f.objective(10, "Ask Hall Keeper 17 for the word.", [10], [20], [k])
    f.begin(k)
    f.line(f"{f.sid}.word", k, "Say the word.", "So be it. Station 17.", 10, 10, [{"do": "set_stage", "stage": 20}])
    f.trigger("death", v, 20, 30)
    f.step("ask Hall Keeper 17 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("ask her to say the word: the man beside her falls dead", [f"stage {f.edid} >= 30"],
           [f"done {f.edid} 20", f"done {f.edid} 30", f"quest {f.edid} completed"])
    return [f]


def _pg18(st):
    f = Form(st); k = f.keeper()
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 21 wants my name for his roll.")
    f.stage(20, "I gave Keeper 21 my name.", [{"do": "character_menu"}], ending="completed")
    f.objective(10, "Give Keeper 21 your name.", [10], [20], [k])
    f.begin(k)
    f.line(f"{f.sid}.name", k, "I will give my name.", "Say it, then. Station 21.", 10, 10,
           [{"do": "set_stage", "stage": 20}])
    f.step("ask Keeper 21 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("say you will give your name: the character menu opens; change the name and close it",
           [f"stage {f.edid} >= 20"], [f"quest {f.edid} completed"])
    return [f]


def _pg19(st):
    f = Form(st); k = f.keeper()
    m = f.ref(f"marker.{f.sid}.stone", "thing", "item", ITEMS["salt"], dx=160)
    g = f.ref(f"person.{f.sid}.risen", "person", "template_person", PERSON, dx=-160, name="Risen 22", enabled=False)
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 22 will show me how the story ends.")
    f.stage(20, "I saw the ending vision.", [
        {"do": "fade", "to": "black"}, {"do": "switch_off", "ref": m}, {"do": "switch_on", "ref": g},
        {"do": "show_message", "text": "Station 22: the roots warm under your hand."},
        {"do": "show_message", "text": "Station 22: far off, the dreamers stir."},
        {"do": "fade", "to": "clear"}], ending="completed")
    f.objective(10, "Ask Keeper 22 for the vision.", [10], [20], [k])
    f.begin(k)
    f.line(f"{f.sid}.vision", k, "Show me the ending.", "Look, then. Station 22.", 10, 10,
           [{"do": "set_stage", "stage": 20}])
    f.step("ask Keeper 22 to begin", [f"stage {f.edid} >= 10"], [f"enabled {f.a(m)} yes", f"enabled {f.a(g)} no"])
    f.step("ask him for the ending: black, two messages in turn, then the screen comes back", [f"stage {f.edid} >= 20"],
           [f"enabled {f.a(m)} no", f"enabled {f.a(g)} yes", f"quest {f.edid} completed"])
    return [f]


def _pg20(st):
    f = Form(st); k = f.keeper()
    z = f.ref(f"zone.{f.sid}.post24", "marker", "existing_base", ZONE_BASE, ground="trigger_ground")
    h = f.ref(f"person.{f.sid}.hall", "person", "template_person", PERSON, True, name="Hall Keeper 23", post=18)
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 23 sent me east along the second row of posts.")
    f.stage(20, "I reached the post east of Keeper 23. Now the hall.")
    f.stage(30, "I told Hall Keeper 23 I had been out east.", ending="completed")
    f.objective(10, "Walk east to the next post.", [10], [20], [k])
    f.objective(20, "Tell Hall Keeper 23 you went.", [20], [30], [h])
    f.begin(k); f.trigger("arrive", z, 10, 20)
    f.line(f"{f.sid}.went", h, "I went east.", "Good. Station 23.", 20, 20, [{"do": "set_stage", "stage": 30}])
    f.step("ask Keeper 23 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("walk east to the next post", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("tell Hall Keeper 23", [f"stage {f.edid} >= 30"], [f"quest {f.edid} completed"])
    return [f]



def _pg21(st):
    f = Form(st); k = f.keeper()
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 24 will fight me until one of us yields.")
    f.stage(20, "Keeper 24 is fighting me.", [{"do": "fight_to_yield", "ref": k}])
    f.stage(30, "Keeper 24 yielded. He wants a word.")
    f.stage(40, "Keeper 24 owned that I beat him.", ending="completed")
    f.objective(10, "Challenge Keeper 24.", [10], [20], [k])
    f.objective(20, "Beat Keeper 24 until he yields.", [20], [30], [k])
    f.objective(30, "Speak with Keeper 24.", [30], [40], [k])
    f.begin(k)
    f.line(f"{f.sid}.fight", k, "Fight me, then.", "To a yield. Station 24.", 10, 10, [{"do": "set_stage", "stage": 20}])
    f.line(f"{f.sid}.again", k, "Again.", "Again, then. Station 24.", 20, 20, [{"do": "fight_to_yield", "ref": k}])
    f.trigger("yield", k, 20, 30)
    f.line(f"{f.sid}.beaten", k, "You yielded.", "I did. Station 24: the yield held.", 30, 30,
           [{"do": "set_stage", "stage": 40}])
    f.step("ask Keeper 24 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("say Fight me, then: he fights you", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown",
           f"quest {f.edid}_Fight_person_pg21_keeper running"])
    f.step("walk well away until he stops fighting: the fight is off and he is mortal again",
           [f"quest {f.edid}_Fight_person_pg21_keeper stopped"], [f"alias {f.edid}_Fight_person_pg21_keeper opponent empty", f"stage {f.edid} = 20"])
    f.step("come back and say Again.: he fights you once more", [f"quest {f.edid}_Fight_person_pg21_keeper running"],
           [f"alias {f.edid}_Fight_person_pg21_keeper opponent filled"])
    f.step("beat him: he drops to a knee and yields, alive, and stops fighting", [f"stage {f.edid} >= 30"],
           [f"objective {f.edid} 30 shown", f"quest {f.edid}_Fight_person_pg21_keeper stopped", f"alias {f.edid}_Fight_person_pg21_keeper opponent empty"])
    f.step("speak with him", [f"stage {f.edid} >= 40"], [f"quest {f.edid} completed"])
    return [f]


FROSTBITE_EFFECT = "02B96C:Skyrim.esm"          # Frostbite's effect: the one spell the second test asks for


def _pg22(st):
    f = Form(st); k = f.keeper()
    o = f.ref(f"person.{f.sid}.target", "person", "template_person", PERSON, dx=200, name="Target 25")
    t = f.ref(f"thing.{f.sid}.salt", "thing", "item", ITEMS["salt"], dx=-200)
    n = f"{f.sid}.calmed"
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 25 wants to see an Illusion spell cast at him.")
    f.stage(20, "Keeper 25 saw my Illusion. Now he wants Frostbite cast at his target.")
    f.stage(30, "I cast Frostbite at the target. The salt by Keeper 25 is mine to take.")
    f.stage(40, "I took the salt.", ending="completed")
    f.objective(10, "Cast an Illusion spell at Keeper 25, then speak with him.", [10], [20], [k])
    f.objective(20, "Cast Frostbite at the target beside Keeper 25.", [20], [30], [o])
    f.objective(30, "Take the salt.", [30], [40], [t])
    f.begin(k)
    f.form["triggers"].append({"id": f"cast.{k}.illusion", "kind": "cast", "ref": k, "school": "Illusion", "number": n})
    f.form["triggers"].append({"id": f"cast.{o}.20-30", "kind": "cast", "ref": o, "school": "Destruction",
                               "effect": FROSTBITE_EFFECT, "prerequisite": 20, "sets": 30})
    f.line(f"{f.sid}.seen", k, "Did you see it?", "I saw. Station 25: the cast was seen.", 10, 10,
           [{"do": "set_stage", "stage": 20}], [{"is": "number_compare", "number": n, "op": "=", "value": 1}])
    f.line(f"{f.sid}.seen-no", k, "Did you see it?", "I saw nothing yet.", 10, 10)
    f.trigger("take", t, 30, 40)
    f.form["stages"][3]["results"].append(_held(ITEMS["salt"], 40))
    f.step("ask Keeper 25 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("cast an Illusion spell at him (Calm, Fear or Courage), then ask Did you see it?", [f"stage {f.edid} >= 20"],
           [f"objective {f.edid} 20 shown"])
    f.step("cast Frostbite at the target", [f"stage {f.edid} >= 30"], [f"objective {f.edid} 30 shown"])
    f.step("take the salt", [f"stage {f.edid} >= 40"], [f"quest {f.edid} completed"])
    return [f]


def _pg23(st):
    f = Form(st); k = f.keeper()
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 26 will give me a power at the scar of the tree beside him.")
    f.stage(20, "Keeper 26 gave me a power.", [{"do": "learn_power", "spell": SPELL}], ending="completed")
    f.objective(10, "Ask Keeper 26 for the power.", [10], [20], [k])
    f.begin(k)
    f.line(f"{f.sid}.give", k, "Give me the power.", "Take it. Station 26.", 10, 10, [{"do": "set_stage", "stage": 20}])
    f.form["names"][SPELL] = SPELL_NAME
    f.step("ask Keeper 26 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("ask him for the power: the word wall's light and sound, then the power is yours", [f"stage {f.edid} >= 20"],
           [f"spell {taught(SPELL)} known", f"quest {f.edid} completed"])
    return [f]


def _pg24(st):
    a, b = Form(st, "a"), Form(st, "b")
    k = a.keeper()
    kb = b.ref(f"person.{b.sid}.keeper", "person", "template_person", PERSON, name="Keeper 27", side="beside")
    t = a.ref(f"thing.{a.sid}.note", "thing", "item", ITEMS["note"], dx=200,
              text="Station 27: whoever finds this, tell the keeper by the post.")
    # the quest is found by the death of a creature: a deer, which flees and which no keeper fights, switched on when
    # the player reaches the post, as Bethesda enables an ambush at its stage (on from the new game on, it ran from the
    # ground's fights and was thousands of units off by the time anyone came)
    deer = b.ref(f"creature.{b.sid}.deer", "person", "template_person", DEER, dy=900, enabled=False)
    z = b.ref(f"zone.{b.sid}.post", "marker", "existing_base", ZONE_BASE, side="things")
    for f, how, who in ((a, "took the book by post 27", k), (b, "killed the deer north of post 27", kb)):
        f.stage(0, "", shown=False)
        if f is b:
            f.stage(5, "", [{"do": "switch_on", "ref": deer}], shown=False)
        f.stage(10, f"I {how}. Keeper 27 should hear of it.")
        f.stage(20, "Keeper 27 heard of it.", ending="completed")
        f.objective(10, "Tell Keeper 27.", [10], [20], [who])
        f.line(f"{f.sid}.tell", who, "About what I found.", "So you found it. Station 27.", 10, 10,
               [{"do": "set_stage", "stage": 20}])
    a.trigger("take", t, 0, 10)
    b.trigger("arrive", z, 0, 5); b.trigger("death", deer, 5, 10, choice=True)  # the player chooses to hunt it
    a.form["stages"][0]["results"].append(_held(ITEMS["note"], 10))
    a.step("take the book by post 27: a quest starts with no giver", [f"stage {a.edid} >= 10"],
           [f"objective {a.edid} 10 shown"])
    a.step("tell Keeper 27", [f"stage {a.edid} >= 20"], [f"quest {a.edid} completed"])
    b.step("kill the deer in the reeds north of post 27: a second quest starts", [f"stage {b.edid} >= 10"],
           [f"objective {b.edid} 10 shown"])
    b.step("tell Keeper 27 (the second one, just east)", [f"stage {b.edid} >= 20"], [f"quest {b.edid} completed"])
    return [a, b]


def _pg25(st):
    f = Form(st); k = f.keeper()
    # each step is made behind a fade to black (time passing at the post), so no thing appears in the player's sight
    m1 = f.ref(f"marker.{f.sid}.step1", "marker", "existing_base", MARKER, dx=-150, enabled=False)
    m2 = f.ref(f"marker.{f.sid}.step2", "marker", "existing_base", MARKER, dx=-250, enabled=False)
    old = f.ref(f"thing.{f.sid}.old-crate", "thing", "existing_base", CHEST, parent=m1, parent_opposite=True)
    a = f.ref(f"thing.{f.sid}.crate-a", "thing", "existing_base", CHEST, dx=-150, parent=m1)
    b = f.ref(f"thing.{f.sid}.crate-b", "thing", "existing_base", CHEST, dx=150, parent=m1)
    t = f.ref(f"person.{f.sid}.trader", "person", "template_person", PERSON, side="beside", name="Trader 28", parent=m2)
    c = f.ref(f"thing.{f.sid}.crate-c", "thing", "existing_base", CHEST, dx=300, parent=m2)
    days = lambda m, text: [{"do": "fade", "to": "black"}, {"do": "switch_on", "ref": m},
                            {"do": "show_message", "text": text}, {"do": "fade", "to": "clear"}]
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 28 says the post by him grows when he gives the word.")
    f.stage(20, "Days passed at Keeper 28's post: the old crate is gone and two new ones stand there.",
            days(m1, "Station 28: days pass at the post."))
    f.stage(30, "More days passed: a trader has set up at Keeper 28's post.",
            days(m2, "Station 28: more days pass at the post."), ending="completed")
    f.objective(10, "Ask Keeper 28 to grow the post.", [10], [20], [k])
    f.objective(20, "Ask Keeper 28 to grow it again.", [20], [30], [k])
    f.begin(k)
    f.line(f"{f.sid}.grow", k, "Grow the post.", "Then wait and see. Station 28: the first step.", 10, 10,
           [{"do": "set_stage", "stage": 20}])
    f.line(f"{f.sid}.again", k, "Grow it again.", "Wait again. Station 28: the second step.", 20, 20,
           [{"do": "set_stage", "stage": 30}])
    f.step("ask Keeper 28 to begin: one old crate stands by his post", [f"stage {f.edid} >= 10"],
           [f"enabled {f.a(old)} yes", f"enabled {f.a(a)} no", f"enabled {f.a(t)} no"])
    f.step("say Grow the post.: black, days pass; the old crate is gone, two new crates stand there", [f"stage {f.edid} >= 20"],
           [f"enabled {f.a(old)} no", f"enabled {f.a(a)} yes", f"enabled {f.a(b)} yes", f"enabled {f.a(t)} no"])
    f.step("say Grow it again.: black again; a trader and her crate stand there", [f"stage {f.edid} >= 30"],
           [f"enabled {f.a(t)} yes", f"enabled {f.a(c)} yes", f"quest {f.edid} completed"])
    return [f]


def _pg26(st):
    f = Form(st); k = f.keeper()
    o = f.ref(f"person.{f.sid}.elder", "person", "template_person", PERSON, side="beside", name="Elder 29")
    sc = f"{f.sid}.ending"
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 29 and the elder beside him will play out an ending.")
    f.stage(20, "", [{"do": "play_scene", "scene": sc}], shown=False)
    f.stage(30, "Keeper 29 and the elder spoke the ending.", ending="completed")
    f.objective(10, "Ask Keeper 29 for the ending.", [10], [20, 30], [k])
    f.begin(k)
    f.line(f"{f.sid}.ask", k, "Show me the ending.", "Listen, then. Station 29.", 10, 10, [{"do": "set_stage", "stage": 20}])
    for i, (who, text) in enumerate([(o, "The roots are warm again. Station 29: the elder speaks first."),
                                     (k, "Then the marsh will remember us. The keeper answers."),
                                     (o, "It will. Station 29: the last line ends the scene.")]):
        f.line(f"{f.sid}.scene{i + 1}", who, None, text, 20, 20,
               [{"do": "set_stage", "stage": 30}] if i == 2 else [], kind="scene")
        f.form["lines"][-1]["scene"] = sc
    f.step("ask Keeper 29 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("say Show me the ending.: the elder, then the keeper, then the elder speak in turn", [f"stage {f.edid} >= 20"],
           [f"done {f.edid} 20"])
    f.step("the last line ends the quest", [f"stage {f.edid} >= 30"], [f"quest {f.edid} completed"])
    return [f]


def _pg27(st):
    f = Form(st); k = f.keeper()
    al = f.ref(f"person.{f.sid}.ally", "person", "template_person", PERSON, side="beside", name="Ally 30")
    call, home = "Call Ally 30", "Send Ally 30 Home"
    aq = f"{f.edid}_Ally_{al.replace('.', '_')}"
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 30 offers me his friend as an ally.")
    f.stage(20, "Keeper 30 gave me two powers: one calls his friend to my side, one sends him home.",
            [{"do": "give_ally", "ref": al, "call": call, "dismiss": home}], ending="completed")
    f.objective(10, "Ask Keeper 30 for an ally.", [10], [20], [k])
    f.begin(k)
    f.line(f"{f.sid}.ask", k, "Give me an ally.", "He is yours to call. Station 30.", 10, 10, [{"do": "set_stage", "stage": 20}])
    f.step("ask Keeper 30 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("say Give me an ally.: two powers are yours", [f"stage {f.edid} >= 20"], [f"quest {f.edid} completed",
           f"quest {aq} stopped"])
    f.step(f"walk off, then cast {call}: the ally is beside you and follows you", [f"quest {aq} running"],
           [f"alias {aq} ally filled"])
    f.step(f"cast {home}: the ally stops following and is back by Keeper 30", [f"quest {aq} stopped"],
           [f"alias {aq} ally empty"])
    return [f]


def _pg28(st):
    f = Form(st); k = f.keeper()
    f.ref(f"thing.{f.sid}.salt", "thing", "item", ITEMS["salt"], owner=k)
    # the player's own bed, as Bethesda marks one (PlayerFaction owns it): the keeper's sandbox never sleeps in it
    bed = f.ref(f"thing.{f.sid}.bedroll", "thing", "existing_base", BEDROLL, dx=-300, owner="000DB1:Skyrim.esm")
    v = f.ref(f"person.{f.sid}.visitor", "person", "template_person", PERSON, side="beside", name="Visitor 31",
              enabled=False)
    f.stage(0, "", shown=False)
    f.stage(10, "I stole for the first time. Someone will come to me when I sleep.")
    f.stage(20, "", [{"do": "bring_to_player", "ref": v}], shown=False)
    f.stage(40, "A visitor woke me, and I answered him.", ending="completed")
    f.objective(10, "Sleep in the bed roll by post 31.", [10], [20], [bed])
    f.objective(20, "Answer the visitor.", [20], [40], [v])
    f.trigger("theft", None, 0, 10)
    f.trigger("wake", None, 10, 20)
    for tr in f.form["triggers"]:
        tr["id"] = f"{tr['kind']}.{f.sid}.{tr['prerequisite']}-{tr['sets']}"
        tr.pop("ref")
    # the opening moves no stage and links to what follows: the menu stays open on it, and the answer moves the stage
    words = "You took what was not yours. Station 31: I came as you woke."
    f.line(f"{f.sid}.first", v, None, words, 20, 20, kind="speaks_first", answers=[f"{f.sid}.who"])
    f.line(f"{f.sid}.who", v, "Who sent you?", "Nobody you know. Station 31: the menu stayed open on my line.", 20, 20,
           [{"do": "set_stage", "stage": 40}], kind="answer")
    f.step("take the salt pile by Keeper 31 (it is his: a theft): a quest starts with no giver", [f"stage {f.edid} >= 10"],
           [f"objective {f.edid} 10 shown", f"enabled {f.a(v)} no"])
    f.step("sleep an hour in the bed roll by post 31: as you wake the visitor is beside you", [f"stage {f.edid} >= 20"],
           [f"enabled {f.a(v)} yes"])
    f.step("the visitor speaks first, in the dialogue menu, which stays open with Who sent you? offered; the stage "
           "stays 20", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("ask Who sent you?", [f"stage {f.edid} >= 40"], [f"quest {f.edid} completed"])
    return [f]


def _pg29(st):
    f = Form(st); k = f.keeper()
    lead = f.ref(f"person.{f.sid}.raider", "person", "template_person", PERSON, ground="defence_ground", enabled=False,
                 hostile=True, name="Raider 32", level=6)
    two = f.ref(f"person.{f.sid}.raider2", "person", "template_person", PERSON, ground="defence_ground", enabled=False,
                hostile=True, name="Raider 32B", level=4)
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 32 says raiders are coming.")
    f.stage(20, "Keeper 32 says the raiders come in an hour. I have that long to make ready.",
            [{"do": "show_message", "text": "Station 32: the raiders come in an hour. Make ready."}])
    f.stage(30, "The raiders are coming from the north.", [{"do": "switch_on", "ref": lead}, {"do": "switch_on", "ref": two}])
    f.stage(40, "I killed the raiders' leader.", ending="completed")
    f.objective(10, "Ask Keeper 32 about the raiders.", [10], [20], [k])
    f.objective(20, "Make ready: the raiders come in an hour (wait or sleep an hour).", [20], [30], [k])
    f.objective(30, "Kill the raiders' leader.", [30], [40], [lead])
    f.begin(k)
    f.line(f"{f.sid}.ready", k, "Ready the defence.", "Then make ready. Station 32: an hour.", 10, 10,
           [{"do": "set_stage", "stage": 20}])
    f.form["triggers"].append({"id": f"timer.{f.sid}.20-30", "kind": "timer", "hours": 1, "prerequisite": 20, "sets": 30})
    f.trigger("death", lead, 30, 40)
    f.step("ask Keeper 32 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("say Ready the defence.: a message says they come in an hour", [f"stage {f.edid} >= 20"],
           [f"objective {f.edid} 20 shown", f"enabled {f.a(lead)} no"])
    f.step("wait an hour (the wait menu): the raiders come from the north", [f"stage {f.edid} >= 30"],
           [f"enabled {f.a(lead)} yes", f"enabled {f.a(two)} yes"])
    f.step("kill the leader", [f"stage {f.edid} >= 40"], [f"quest {f.edid} completed"])
    return [f]


def _pg30(st):
    f = Form(st); k = f.keeper()
    lab = f.ref(f"thing.{f.sid}.lab", "thing", "existing_base", ALCHEMY)
    # the makings and a bought potion of the same effect, in a chest by the lab (the keeper's gift)
    box = f.ref(f"thing.{f.sid}.chest", "thing", "existing_base", CHEST, dx=-200)
    next(r for r in f.form["refs"] if r["id"] == box)["contents"] = [
        {"item": ITEMS["flower"], "count": 1}, {"item": ITEMS["wheat"], "count": 1}, {"item": ITEMS["healing"], "count": 1}]
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 33 left a flower, wheat and a bought healing potion in the chest by the lab. He wants a healing "
                "potion I make myself, not the bought one.")
    f.stage(20, "I gave Keeper 33 a healing potion I made.", ending="completed")
    f.objective(10, "Make a healing potion at the alchemy lab and give it to Keeper 33.", [10], [20], [lab, k])
    f.begin(k)
    f.line(f"{f.sid}.give", k, "Here is a potion I made.", "Let me see. Station 33.", 10, 10,
           [{"do": "take_made_potion", "effect": RESTORE_HEALTH, "stage": 20}])
    f.step("ask Keeper 33 to begin, then take everything from the chest by the lab", [f"stage {f.edid} >= 10"],
           [f"objective {f.edid} 10 shown"])
    f.step("first say Here is a potion I made. holding only the bought potion: nothing is taken; then make a potion "
           "of Restore Health at the lab and say it again", [f"stage {f.edid} >= 20"],
           [f"items player {ITEMS['healing']} >= 1", f"quest {f.edid} completed"])
    return [f]


def _pg31(st):
    f = Form(st)
    camp = f"{f.sid}.camp"
    f.form["quest"]["start"] = {"by": "game", "stage": 0}
    k = f.ref(f"person.{f.sid}.keeper", "person", "template_person", PERSON, name="Keeper 34", allies=[camp])
    # the raider comes in when the player arrives, as Bethesda enables an ambush at its stage: alive from the new game,
    # the other posts' keepers fought him before anyone came
    rd = f.ref(f"person.{f.sid}.raider", "person", "template_person", PERSON, side="beside", hostile=True,
               name="Raider 34", level=4, allies=[camp], enabled=False)
    z = f.ref(f"zone.{f.sid}.post", "marker", "existing_base", ZONE_BASE, side="things")
    f.stage(0, "", shown=False)
    f.stage(10, "At post 34 a raider stands with a camp's keeper. He will fight me, never the keeper.",
            [{"do": "switch_on", "ref": rd}])
    f.trigger("arrive", z, 0, 10)
    f.stage(20, "I killed the raider; the keeper stood unharmed.", ending="completed")
    f.stage(90, "The raider killed the keeper of his own camp.", ending="failed")
    f.objective(10, "Kill Raider 34 by post 34.", [10], [20], [rd])
    f.trigger("death", rd, 10, 20)
    f.form["must_live"] = [{"ref": k, "fail_stage": 90, "main_message": False, "from": 10}]
    f.step("walk up to post 34: the raider attacks you and never the keeper beside him", [f"stage {f.edid} >= 10"],
           [f"objective {f.edid} 10 shown"])
    f.step("kill the raider: the keeper is still standing", [f"stage {f.edid} >= 20"], [f"quest {f.edid} completed"])
    return [f]


# --- the stations as the place tools see a quest's placements -----------------------------------------------------
def _pg32(st):
    f = Form(st); k = f.keeper()
    c = f.ref(f"thing.{f.sid}.chest", "thing", "existing_base", CHEST)
    m = f.ref(f"thing.{f.sid}.mark", "thing", "item", TOME_MARK, container=c)
    r = f.ref(f"thing.{f.sid}.recall", "thing", "item", TOME_RECALL, container=c)
    u = f.ref(f"thing.{f.sid}.summon", "thing", "item", TOME_SUMMON, container=c)
    # three Potions of Extra Magicka beside the tomes: the summon costs more than a new character's 100 magicka, and
    # one drunk first lifts it over (the player takes them as he likes; no step waits on them)
    next(x for x in f.form["refs"] if x["id"] == c)["contents"] = [{"item": POTION_MAGICKA, "count": 3}]
    # tomes are named as the game names them, in the chest as well (as the read-back holds them)
    f.form["names"].update({t: ITEM_NAMES[t] for t in (TOME_MARK, TOME_RECALL, TOME_SUMMON)})
    for rid, key in ((m, TOME_MARK), (r, TOME_RECALL), (u, TOME_SUMMON)):
        next(x for x in f.form["refs"] if x["id"] == rid)["name"] = ITEM_NAMES[key]
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 35 says three spell tomes are in the chest by his post: Mark, Recall and Conjure Mudcrab.",
            [_held(TOME_MARK, 20)])
    f.stage(20, "I have the tome of Mark. The tomes of Recall and Conjure Mudcrab are in the same chest.",
            [_held(TOME_RECALL, 30)])
    f.stage(30, "I have the tomes of Mark and Recall. The tome of Conjure Mudcrab is still in the chest.",
            [_held(TOME_SUMMON, 40)])
    f.stage(40, "I have all three tomes. Reading them teaches me the spells; Keeper 35 will want to hear I have them.")
    f.stage(50, "I told Keeper 35 I have the three tomes.", ending="completed")
    f.objective(10, "Take the tome of Mark from the chest by Keeper 35's post.", [10], [20], [m])
    f.objective(20, "Take the tome of Recall from the same chest.", [20], [30], [r])
    f.objective(30, "Take the tome of Conjure Mudcrab from the same chest.", [30], [40], [u])
    f.objective(40, "Tell Keeper 35 you have all three.", [40], [50], [k])
    f.begin(k); f.trigger("take", m, 10, 20); f.trigger("take", r, 20, 30); f.trigger("take", u, 30, 40)
    f.line(f"{f.sid}.tell", k, "I have all three tomes.", "Then read them. Station 35 is done.", 40, 40,
           [{"do": "set_stage", "stage": 50}])
    f.step("ask Keeper 35 to begin", [f"stage {f.edid} >= 10"], [f"alias {f.edid} {c} filled"])
    f.step("take the tome of Mark from the chest", [f"stage {f.edid} >= 20"], [f"items player {TOME_MARK} >= 1"])
    f.step("take the tome of Recall", [f"stage {f.edid} >= 30"], [f"items player {TOME_RECALL} >= 1"])
    f.step("take the tome of Conjure Mudcrab", [f"stage {f.edid} >= 40"], [f"items player {TOME_SUMMON} >= 1"])
    f.step("read all three tomes (Magic menu), then tell Keeper 35", [f"stage {f.edid} >= 50"],
           [f"spell {SPELL_MARK} known", f"spell {SPELL_RECALL} known", f"spell {SPELL_SUMMON} known",
            f"quest {f.edid} completed"])
    return [f]


def _pg33(st):
    f = Form(st); k = f.keeper()
    o = f.ref(f"person.{f.sid}.fisher", "person", "template_person", PERSON, side="beside", name="Fisher 36")
    spot = f.ref(f"marker.{f.sid}.spot", "marker", "existing_base", MARKER)
    sc = f"{f.sid}.talk"
    f.form["quest"]["start"] = {"by": "actor_dialogue", "stage": 0, "speakers": [k, o], "spot": spot, "reach": 1024,
                                "hours": [0, 24], "reset_hours": 24}
    f.stage(0, "", [{"do": "play_scene", "scene": sc}], shown=False)
    f.stage(20, "", shown=False)
    for i, (who, text) in enumerate([(o, "The eels ran thick at dawn. Station 36: the fisher speaks first."),
                                     (k, "Then the market will be loud by noon. The keeper answers."),
                                     (o, "Loud and wet. Station 36: they talked of their own accord."),
                                     (k, "As townsfolk do. Station 36: the last line ends the scene.")]):
        f.line(f"{f.sid}.talk{i + 1}", who, None, text, 0, 0, [{"do": "set_stage", "stage": 20}] if i == 3 else [],
               kind="scene")
        f.form["lines"][-1]["scene"] = sc
    f.step("stand by Keeper 36 and Fisher 36 and wait: they talk of their own accord, in turn", [f"stage {f.edid} >= 20"],
           [f"done {f.edid} 20"])
    f.step("walk well away while they talk: the scene ends and nobody stands frozen", [], [])
    return [f]


def _pg34(st):
    f = Form(st); k = f.keeper(inside=True)
    o = f.ref(f"person.{f.sid}.elder", "person", "template_person", PERSON, True, side="beside", name="Elder 37")
    z = f.ref(f"zone.{f.sid}.door", "marker", "existing_base", ZONE_BASE, True, side="things")
    sc = f"{f.sid}.hearing"
    f.stage(0, "", shown=False)
    f.stage(10, "", [{"do": "play_scene", "scene": sc}], shown=False)
    f.stage(20, "", shown=False)
    f.trigger("arrive", z, 0, 10)
    for i, (who, text) in enumerate([(k, "Elder, a matter for you. Station 37: the keeper speaks first."),
                                     (o, "Say it, then. The elder answers."),
                                     (k, "It was heard as you came in. Station 37: the hearing plays once."),
                                     (o, "Then it is settled. Station 37: the last line ends the scene.")]):
        f.line(f"{f.sid}.hearing{i + 1}", who, None, text, 10, 10, [{"do": "set_stage", "stage": 20}] if i == 3 else [],
               kind="scene")
        f.form["lines"][-1]["scene"] = sc
    f.step("walk into the hall at post 37: Keeper 37 and Elder 37 speak in turn where they stand", [f"stage {f.edid} >= 20"],
           [f"done {f.edid} 20"])
    f.step("walk out and in again: nothing plays a second time", [], [])
    return [f]


def _pg35(st):
    f = Form(st); k = f.keeper()
    c = f.ref(f"thing.{f.sid}.chest", "thing", "existing_base", CHEST, dx=200, owner=k)
    m = f.existing(f"thing.{f.sid}.mat", "thing", "ref:mat-38", False, owner=k, name="Bed Roll")   # its base's name
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 38 has a chest and a sleeping mat to give me.")
    f.stage(20, "Keeper 38 gave me his chest and the sleeping mat by post 38.",
            [{"do": "give_ownership", "ref": c}, {"do": "give_ownership", "ref": m}], ending="completed")
    f.objective(10, "Ask Keeper 38 for the chest and the mat.", [10], [20], [k])
    f.begin(k)
    f.line(f"{f.sid}.give", k, "Give me the chest and the mat.", "They are yours. Station 38.", 10, 10,
           [{"do": "set_stage", "stage": 20}])
    f.step("ask Keeper 38 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("ask for the chest and the mat", [f"stage {f.edid} >= 20"], [f"quest {f.edid} completed"])
    f.step("open the chest: the prompt says Open, not Steal; lie down on the mat: it lets you rest", [], [])
    return [f]


def _pg36(st):
    f = Form(st); k = f.keeper(held=True)
    h = f.ref(f"door.{f.sid}.trapdoor", "door", "existing_base", TRAPDOOR, dx=150, lock={"level": "novice"})
    z = f.ref(f"zone.{f.sid}.post", "marker", "existing_base", ZONE_BASE, side="things")
    item = ITEMS["lockpick"]
    f.stage(0, "", shown=False)
    f.stage(10, "At post 39 a trapdoor is locked. Keeper 39 has lockpicks for it.")
    f.stage(15, "Keeper 39 gave me lockpicks for the trapdoor.", [{"do": "give_item", "item": item, "count": 3}])
    f.stage(20, "I opened the trapdoor. Keeper 39 should hear of it.")
    f.stage(30, "Keeper 39 heard that the trapdoor is open.", ending="completed")
    f.objective(10, "Open the trapdoor by Keeper 39's post.", [10, 15], [20], [h, k])
    f.objective(20, "Tell Keeper 39 the trapdoor is open.", [20], [30], [k])
    f.begin(k)
    f.trigger("arrive", z, 0, 10)
    f.line(f"{f.sid}.picks", k, "Give me lockpicks for the trapdoor.", "Here. Station 39.", 10, 10,
           [{"do": "set_stage", "stage": 15}])
    f.trigger("open", h, 10, 20)
    f.line(f"{f.sid}.told", k, "The trapdoor is open.", "So it is. Station 39.", 20, 20, [{"do": "set_stage", "stage": 30}])
    f.step("walk up to post 39", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("ask Keeper 39 for lockpicks", [f"stage {f.edid} >= 15"], [f"items player {item} >= 3"])
    f.step("try the trapdoor and back out of the lock without picking it: nothing moves", [], [])  # by eye: no stage moves
    f.step("pick the lock, then open the trapdoor", [f"stage {f.edid} >= 20"], [f"objective {f.edid} 20 shown"])
    f.step("tell Keeper 39", [f"stage {f.edid} >= 30"], [f"quest {f.edid} completed"])
    return [f]

CAGE = "0AA041:Skyrim.esm"                     # MetalCage01: Skyrim's long metal cage (bars), as Karsh-Naal Camp's
CAGE_DOOR = "0AA043:Skyrim.esm"                # MetalCageDoor01 (named, so it shows "Open"; 10AA96 is the unnamed ruin prop MetalCageDoor01NoName), hung at the cage's own origin and turn as Bethesda pairs them
CAGE_KEY = "044E78:Skyrim.esm"                 # the key of Fellglow's caged prisoner's door (044E69), which no one in Black Marsh holds


def _pg37(st):
    f = Form(st); k = f.keeper(inside=True)   # in the hall: the crab is switched on and the captive off away from the player
    f.ref(f"thing.{f.sid}.cage", "thing", "existing_base", CAGE, side="things")
    # its lock has a key nobody holds, as Bethesda's keyed cage doors do (Fellglow's 044E69): an actor may unlock a
    # door with no key and no owner, and a captive whom a fight reaches opens her own cage; the player still picks it
    d = f.ref(f"door.{f.sid}.cage", "door", "existing_base", CAGE_DOOR, side="things",
              lock={"level": "novice", "key": CAGE_KEY})
    # freed: once the cage is open she walks out of its door and away to a marker, as Bethesda's freed captives do
    away = f.ref(f"marker.{f.sid}.away", "marker", "existing_base", MARKER, dx=600)
    c = f.ref(f"person.{f.sid}.captive", "person", "template_person", PERSON, side="beside", held=True,
              freed={"stage": 40, "to": away}, name="Proving Captive")
    cr = f.ref(f"person.{f.sid}.crab", "person", "template_person", CREATURE, side="loose", enabled=False, hostile=True)
    for r in f.form["refs"]:      # the cage, its door and the captive keep the post's turn: the door in its doorway
        if r["id"] not in (k, cr, away) and "at" in r:
            r["at"]["rz"] = _posts()["40"]["things"]["rz"]
    item = ITEMS["lockpick"]
    f.stage(0, "", shown=False)
    # the crab comes in when the player reaches the cage, as Bethesda enables an ambush at its stage: loosed while the
    # player was still in the hall, the keepers outside killed it before he came out
    z = f.ref(f"zone.{f.sid}.cage", "marker", "existing_base", ZONE_BASE, side="things")
    f.stage(10, "Keeper 40 in the hall says a mudcrab is loose by the cage at post 40 outside. The captive in the cage must stay inside.")
    f.stage(15, "", [{"do": "switch_on", "ref": cr}], shown=False)
    f.trigger("arrive", z, 10, 15)
    f.stage(20, "I killed the mudcrab. The captive is still in her cage.")
    f.stage(30, "The captive spoke to me through the bars. Keeper 40 gave me lockpicks for the cage.",
            [{"do": "give_item", "item": item, "count": 3}])
    f.stage(40, "I opened the cage and the captive walked out. Keeper 40 should hear of it.")
    f.stage(50, "Keeper 40 heard that the cage is open. The captive is gone.", [{"do": "switch_off", "ref": c}],
            ending="completed")
    f.objective(10, "Go out to the cage at post 40.", [10], [15], [d])
    f.objective(15, "Kill the mudcrab by the cage.", [15], [20], [cr])
    f.objective(20, "Speak to the captive through the bars.", [20], [30], [c])
    f.objective(30, "Open the cage.", [30], [40], [d])
    f.objective(40, "Tell Keeper 40 in the hall the cage is open.", [40], [50], [k])
    f.begin(k)
    f.trigger("death", cr, 15, 20)
    # a held person who leads opens the talk herself where she stands once she has seen the player come up to the cage (a
    # speaks-first line, no walking), so the player never aims at her through the cage's collision
    f.line(f"{f.sid}.first", c, None, "Quietly. I am still here. Station 40: the captive speaks first.", 20, 20,
           kind="speaks_first", answers=[f"{f.sid}.bars"], core=True)
    f.line(f"{f.sid}.bars", c, "Are you hurt?", "No. I stayed where I stood. Station 40: the captive held her spot.",
           20, 20, [{"do": "set_stage", "stage": 30}], kind="answer")
    f.trigger("open", d, 30, 40)
    f.line(f"{f.sid}.told", k, "The cage is open.", "Then she goes. Station 40.", 40, 40, [{"do": "set_stage", "stage": 50}])
    f.step("ask Keeper 40 in the hall to begin, then go out to the cage at post 40: a mudcrab comes; watch the captive through the fight", [f"stage {f.edid} >= 15"],
           [f"enabled {f.a(cr)} yes"])
    f.step("kill the mudcrab; the captive is still inside the cage", [f"stage {f.edid} >= 20"],
           [f"objective {f.edid} 20 shown"])
    f.step("wait three hours by the cage: she is still on her spot", [], [])     # by eye: her spot after the wait
    f.step("walk up to the bars: once she sees you her talk opens by itself, unasked", [], [])   # by eye
    f.step("walk up to the bars and press E on her: her talk opens; ask her", [f"stage {f.edid} >= 30"],
           [f"items player {item} >= 3"])
    f.step("pick the cage's lock and open it", [f"stage {f.edid} >= 40"], [f"objective {f.edid} 40 shown"])
    f.step("watch her: she walks out of the cage by its door and on to the marker 600 units away, and stands there", [], [])   # by eye
    f.step("tell Keeper 40 in the hall", [f"stage {f.edid} >= 50"], [f"enabled {f.a(c)} no", f"quest {f.edid} completed"])
    return [f]


def _pg38(st):
    f = Form(st); k = f.keeper(inside=True)
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 41 in the hall does not know me yet.")
    f.stage(20, "Keeper 41 counts me a friend now.", [{"do": "change_regard", "ref": k, "by": 1}], ending="completed")
    f.objective(10, "Ask Keeper 41 in the hall to count you a friend.", [10], [20], [k])
    f.begin(k)
    f.line(f"{f.sid}.friend", k, "Count me a friend.", "I do. Station 41: my regard of you is raised.", 10, 10,
           [{"do": "set_stage", "stage": 20}])
    f.step("walk up to Keeper 41 in the hall and press E: she greets you as a stranger; ask her to begin",
           [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("ask her to count you a friend", [f"stage {f.edid} >= 20"], [f"quest {f.edid} completed"])
    f.step("step away and come back: she greets you as a friend; getrelationshiprank player on her reads 1", [], [])
    return [f]



def _pg39(st):
    f = Form(st); k = f.keeper()
    a = f.ref(f"person.{f.sid}.teller-a", "person", "template_person", PERSON, side="teller", name="Teller 42")
    b = f.ref(f"person.{f.sid}.teller-b", "person", "template_person", PERSON, side="teller2", name="Watcher 42")
    z = f.ref(f"zone.{f.sid}.pool", "marker", "existing_base", ZONE_BASE, ground="post:42.goal")
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 42 sent me to the reed pool. The people by his post would know the way.")
    f.stage(12, "Watcher 42 had his word with me first. Now he would tell me the way to the reed pool too.")
    f.stage(20, "I found the reed pool.", ending="completed")
    f.objective(10, "Go to the reed pool. The people by post 42 know the way.", [10], [12, 20], [z, a, b])
    f.objective(12, "Go to the reed pool.", [12], [20], [z])
    f.begin(k)
    ask, way = "What do you know of the reed pool?", "South-east of here, a fair walk through the reeds. Station 42: the way, told at once."
    f.line(f"{f.sid}.ask-a", a, ask, way, 10, 12)
    # core exchange first: his own word is all he offers while it is open; the way comes once it is said
    f.line(f"{f.sid}.word", b, "Who are you?", "One who watches the posts. Station 42: my word comes first.", 10, 10,
           [{"do": "set_stage", "stage": 12}], core=True)
    f.line(f"{f.sid}.ask-b", b, ask, way, 12, 12)
    # one box a trigger: the stage the telling or the word moved to arrives by a second box on the same ground
    z2 = f.ref(f"zone.{f.sid}.pool-12", "marker", "existing_base", ZONE_BASE, ground="post:42.goal")
    f.trigger("arrive", z, 10, 20); f.trigger("arrive", z2, 12, 20)
    f.step("ask Keeper 42 to begin", [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("walk up to Teller 42 and press E: What do you know of the reed pool? is offered; ask it: the way south-east",
           [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("walk up to Watcher 42 and press E: only Who are you? is offered, not the reed pool; ask it; then the reed "
           "pool is offered", [f"stage {f.edid} >= 12"], [f"objective {f.edid} 12 shown"])
    f.step("walk south-east to the reed pool; then talk to Teller 42 again: the reed pool is no longer offered",
           [f"stage {f.edid} >= 20"], [f"quest {f.edid} completed"])
    return [f]


def _pg40(st):
    f = Form(st); k = f.keeper()
    a = f.ref(f"person.{f.sid}.hinter-a", "person", "template_person", PERSON, side="teller", name="Hinter 43")
    b = f.ref(f"person.{f.sid}.hinter-b", "person", "template_person", PERSON, side="teller2", name="Second Hinter 43")
    z = f.ref(f"zone.{f.sid}.pool", "marker", "existing_base", ZONE_BASE, ground="post:43.goal")
    way = "South-east of the posts, a fair walk, the still pool past the reeds."
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 43 wants me at the still pool but would not say where it is. Ask around by his post, he said; "
                "I may need to grease a palm.")
    f.stage(15, "Someone by post 43 told me the way to the still pool: south-east of the posts, a fair walk, past the "
                "reeds.")
    f.stage(20, "I found the still pool.", ending="completed")
    f.objective(10, "Ask around by post 43 for the way to the still pool.", [10], [15, 20], [z, a, b])
    f.objective(15, "Go to the still pool.", [15], [20], [z])
    f.begin(k)
    ask = "What do you know of the still pool?"
    # the two hinters share each answer's topic (one prompt, an info for each speaker), so each hint links to them all
    links = [f"{f.sid}.{w}-{n}{no}" for w in ("persuade", "bribe") for n in ("a", "b") for no in ("", "-no")]
    links = sorted(links, key=lambda x: (x.split(".")[1].split("-")[0] != "persuade", x)) + [f"{f.sid}.leave-a", f"{f.sid}.leave-b"]
    for h in (a, b):
        n = h.rsplit("-", 1)[-1]
        f.line(f"{f.sid}.ask-{n}", h, ask, "I might know. Station 43: what is it worth to you?", 10, 10, answers=links)
        f.line(f"{f.sid}.persuade-{n}", h, "Tell me, as a friend would. (Persuade)", f"As a friend, then. {way}", 10, 10,
               [{"do": "set_stage", "stage": 15}], [{"is": "skill_at_least", "skill": "Speech", "value": 50}],
               kind="answer")
        f.line(f"{f.sid}.persuade-{n}-no", h, "Tell me, as a friend would. (Persuade)",
               "Friends? We have only just met. Station 43: the persuasion failed.", 10, 10, kind="answer")
        f.line(f"{f.sid}.bribe-{n}", h, "Here is something for your trouble. (25 gold)", f"That will do. {way}", 10, 10,
               [{"do": "take_gold", "amount": 25}, {"do": "set_stage", "stage": 15}],
               [{"is": "gold_at_least", "gold": 25}], kind="answer")
        f.line(f"{f.sid}.bribe-{n}-no", h, "Here is something for your trouble. (25 gold)",
               "That is not twenty-five. Station 43: the bribe fell short.", 10, 10, kind="answer")
        f.line(f"{f.sid}.leave-{n}", h, "Never mind.", "Suit yourself.", 10, 10, kind="answer")
    # one box a trigger: the stage the telling or the word moved to arrives by a second box on the same ground
    z2 = f.ref(f"zone.{f.sid}.pool-15", "marker", "existing_base", ZONE_BASE, ground="post:43.goal")
    f.trigger("arrive", z, 10, 20); f.trigger("arrive", z2, 15, 20)
    f.step("ask Keeper 43 to begin: the journal says only to ask around by his post", [f"stage {f.edid} >= 10"],
           [f"objective {f.edid} 10 shown"])
    f.step("ask Hinter 43 about the still pool: a hint, and (Persuade), (25 gold) and Never mind offered; leave",
           [f"stage {f.edid} >= 10"], [f"stage {f.edid} = 10"])
    f.step("with Speech under 50, persuade Hinter 43: the fallback; with under 25 gold, bribe him: the fallback",
           [f"stage {f.edid} >= 10"], [f"stage {f.edid} = 10"])
    f.step("with 25 gold, bribe Second Hinter 43: the gold is taken, the way is told and the journal writes it down",
           [f"stage {f.edid} >= 15"], [f"objective {f.edid} 15 shown"])
    f.step("walk south-east to the still pool", [f"stage {f.edid} >= 20"], [f"quest {f.edid} completed"])
    return [f]


NAA_WULM = "018174:ArgoniaNWPlaces.esp"   # Ashgate's cutter (newworld/places/outpost-m13-m65/formids.json actor row)


def _pg41(st):
    f = Form(st)
    # a stone no other station places, so holding one from another walk never starts this quest
    t = f.ref(f"thing.{f.sid}.stone", "thing", "item", ITEMS["amethyst"])
    # a person the places plugin stands where his day puts him: his spot, routine and place talk are his own
    n = f"person.{f.sid}.cutter"
    f.form["refs"].append({"id": n, "kind": "person", "enabled": True, "placement": {"existing": NAA_WULM}})
    f.stage(0, "", shown=False)
    f.stage(10, "I picked up an amethyst at Ashgate's way in. A cutter came over to me about it.")
    f.stage(20, "I answered the cutter at Ashgate.", ending="completed")
    f.objective(10, "Answer the cutter.", [10], [20], [n])
    f.trigger("take", t, 0, 10)
    f.form["stages"][0]["results"].append(_held(ITEMS["amethyst"], 10))
    a1, a2 = f"{f.sid}.mine", f"{f.sid}.yours"
    f.line(f"{f.sid}.first", n, None, "That stone was the gang-master's. Station 44: I left my post to say so.", 10, 10,
           kind="speaks_first", answers=[a1, a2], core=True)
    f.line(a1, n, "I found it. It is mine now.", "Then keep it. Station 44: the first answer.", 10, 10,
           [{"do": "set_stage", "stage": 20}], kind="answer", core=True)
    f.line(a2, n, "I will give it back.", "Leave it on his step. Station 44: the second answer.", 10, 10,
           [{"do": "set_stage", "stage": 20}], kind="answer", core=True)
    f.step("coc to Ashgate's way in by day (10:00, outside the 17-19 scene); take the amethyst there: stage 10",
           [f"stage {f.edid} >= 10"], [f"objective {f.edid} 10 shown"])
    f.step("Naa-wulm walks from his post and speaks first: both answers offered, none of his place talk; stage still 10",
           [], [])
    f.step("walk away mid-menu: he follows and greets again", [], [])
    f.step("pick an answer: stage 20; he walks back to his post; E on him: his place talk again",
           [f"stage {f.edid} >= 20"], [f"quest {f.edid} completed"])
    return [f]


def _pg43(st):
    a, b = Form(st, "a"), Form(st, "b")
    k = a.keeper()
    b.form["quest"]["start"] = {"by": "quest_stage", "quest": a.qid, "quest_stage": 10, "stage": 10}
    a.stage(0, "", shown=False)
    a.stage(10, "Keeper 46 started a second quest, whose jar is in a pack.", ending="completed")
    a.begin(k)
    # copied from MN05: the jar (a template item) created in the pack, listed before the pack; the pack a placed
    # backpack of Skyrim's (existing base 0B7879), owned by a person of the same quest
    o = f"person.{b.sid}.owner"
    jar = b.ref(f"thing.{b.sid}.jar", "thing", "template_item", "08632A:Skyrim.esm", container=f"thing.{b.sid}.pack",
                name="Keeper 46B's Jar of Sap")
    pk = b.ref(f"thing.{b.sid}.pack", "thing", "existing_base", "0B7879:Skyrim.esm", owner=o, name="Keeper 46B's Pack")
    b.ref(o, "person", "template_person", PERSON, dx=200, name="Keeper 46B")
    b.stage(10, "Keeper 46B's jar of sap is in his pack by post 46.", [_held(jar, 20)])
    b.stage(20, "I took the jar of sap from Keeper 46B's pack.", ending="completed")
    b.objective(10, "Take the jar of sap from the pack by post 46.", [10], [20], [jar])
    b.trigger("take", jar, 10, 20)
    a.step("ask Keeper 46 to begin: the second quest starts", [f"stage {a.edid} >= 10"],
           [f"quest {b.edid} running", f"alias {b.edid} {jar} filled", f"alias {b.edid} {pk} filled"])
    b.step("take the jar from the pack", [f"stage {b.edid} >= 20"], [f"quest {b.edid} completed"])
    return [a, b]


def _pg42(st):
    f = Form(st); k = f.keeper()
    jar = ITEMS["jar"]
    f.ref(f"thing.{f.sid}.jar", "thing", "item", jar)
    f.stage(0, "", shown=False)
    f.stage(10, "Keeper 45 wants my report. There is a torchbug in a jar by his post.")
    f.stage(20, "I made my report to Keeper 45 and chose.", ending="completed")
    f.objective(10, "Report to Keeper 45.", [10], [20], [k])
    f.begin(k)
    rep, hand, c1, c2 = (f"{f.sid}.{w}" for w in ("report", "jar", "keep", "free"))
    # as the compiler builds an optional step (quest-form.md, an exchange in order): the jar line alone follows the
    # report when the jar is carried; each choice is said two ways, once the jar line is said (its step number, set as it
    # begins, reset by the report) and when no jar is carried
    flag = f"chain.{f.sid}-jar"
    has = {"is": "item_count_at_least", "item": jar, "count": 1}
    pairs = [(c, w) for c in (c1, c2) for w in ("said", "none")]
    ids = [f"{c}.{w}" for c, w in pairs]
    f.line(rep, k, "I have come to report.", "Then report. Station 45: the report.", 10, 10,
           [{"do": "set_number", "number": flag, "value": 0}], answers=[hand, *ids])
    f.line(hand, k, "Here is the jar.", "A torchbug, still lit. Station 45: the hand-in.", 10, 10,
           [{"do": "set_number", "number": flag, "value": 1}], conditions=[has], kind="answer", answers=ids)
    for (c, w), i in zip(pairs, ids):
        prompt, words = ("Keep it lit.", "So it stays. Station 45: the first choice.") if c == c1 else \
            ("Let it go.", "So it goes. Station 45: the second choice.")
        cond = {"is": "number_compare", "number": flag, "op": "=", "value": 1} if w == "said" else {**has, "not": True}
        f.line(i, k, prompt, words, 10, 10, [{"do": "set_stage", "stage": 20}], conditions=[cond], kind="answer")
    f.step("ask Keeper 45 to begin; take the torchbug in a jar by his post", [f"stage {f.edid} >= 10"],
           [f"objective {f.edid} 10 shown"])
    f.step("with the jar, talk to him: only the report is offered (no jar line, no choice at the top)",
           [], [])
    f.step("say the report: the jar line follows it; say that: the two choices; the stage stays 10 until a choice",
           [], [])
    f.step("walk away mid-chain and come back: only the report is offered again", [], [])
    f.step("without the jar (drop it), the report goes straight to the two choices; pick one: stage 20",
           [f"stage {f.edid} >= 20"], [f"quest {f.edid} completed"])
    return [f]


def records() -> list[dict]:
    """Each station's placements in a quest record's shape (`placements` anchored at the proving ground, its
    switches as `enableRef`/`disableRef`), so the place studio's Quests layer shows and moves its spots like any
    quest's and `quest_spots` keeps their rows."""
    out = []
    for st in STATIONS:
        for f in build(st):
            out.append({
                "id": f.qid, "code": f.sid.upper(), "title": f.form["quest"]["name"], "start": 0,
                "stages": [{"id": s["number"], "journalText": s["journal"],
                            "onEnter": [{("enableRef" if x["do"] == "switch_on" else "disableRef"): x["ref"]}
                                        for x in s["results"] if x["do"] in ("switch_on", "switch_off")]}
                           for s in f.form["stages"]],
                "placements": [{"ref": r["id"], "kind": r["kind"], "name": r.get("name"),
                                "enabled": r.get("enabled", True),
                                "anchor": {"place": PLACE, "rule": "surface", "need": f"station {st['post']}: {st['title']}"}
                                | ({"room": "Hall"} if (r.get("at") or {}).get("interior") or r["id"] in f.inside else {})}
                               for r in f.form["refs"] if "container" not in r["placement"] and "carried_by" not in r["placement"]],
            })
    return out


# --- the table against the tally ---------------------------------------------------------------------------------
def coverage() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for st in STATIONS:
        for s in st["covers"]:
            out.setdefault(s, []).append(st["id"])
    return out


SITE_CLEAR_UNITS = 21000.0   # 300 m (70 units a metre): the ground keeps clear of every other place by this


def site_faults(db: Path = tl.REPO / "newworld/story/data/db") -> list[str]:
    """The ground's site, in game units: its centre is where its place record says, in a map cell outside the
    province's margin band (where the world builds no navmesh), and SITE_CLEAR_UNITS from every other place."""
    import math
    rows = [json.loads(ln) for ln in (db / "place.jsonl").read_text().splitlines() if ln.strip()]
    me = next((r for r in rows if r["id"] == PLACE), None)
    if me is None:
        return [f"no place record {PLACE}"]
    out = []
    CX, CY = centre()
    if (me["world_x"], me["world_y"]) != (CX, CY):
        out.append(f"the ground's centre {CX:.0f},{CY:.0f} is not its place record's "
                   f"{me['world_x']:.0f},{me['world_y']:.0f}")
    key = f'"x":{me["cell_x"]},"y":{me["cell_y"]},'
    cell = next((json.loads(ln) for ln in (db / "cell.jsonl").read_text().splitlines() if key in ln), None)
    if cell is None or cell.get("margin"):
        out.append(f"the ground's map cell {me['cell_x']},{me['cell_y']} is in the margin band or off the map: "
                   "the world builds no navmesh there")
    for r in rows:
        d = math.hypot(r["world_x"] - CX, r["world_y"] - CY)
        if r["id"] != PLACE and d < SITE_CLEAR_UNITS:
            out.append(f"the ground is {d:.0f} units from {r['id']} (keep {SITE_CLEAR_UNITS:.0f} clear)")
    return out


def _index() -> dict | None:
    """The load order's bases (tools/questform/baseindex.py), or None on a machine without the game's plugins."""
    from tools.questform import baseindex
    try:
        return baseindex.new_world()
    except (OSError, SystemExit, ImportError):
        return None


def base_faults() -> list[str]:
    """Every station form's load-order keys and item names against the load order itself: a key in no plugin or of
    the wrong kind, or a name the game does not show, found in seconds instead of by the seed."""
    from tools.questform import baseindex
    idx = _index()
    if idx is None:
        return []
    return [f"{f.name}: {e}" for f in sorted(FORMS.glob("*.json"))
            for e in baseindex.form_faults(json.loads(f.read_text()), idx)]


def id_faults() -> list[str]:
    """The proving ground's form ids (formids.json, written by the seed): no two keys share an id, and every station
    form has its quest's id (a seed of every station assigns the missing ones and keeps every id already there)."""
    try:
        ids = json.loads((HERE / "formids.json").read_text())["ids"]["questform"]
    except (OSError, ValueError, KeyError):
        return ["formids.json is missing or unreadable"]
    seen: dict[str, str] = {}
    out = []
    for k, v in ids.items():
        if v in seen:
            out.append(f"formids.json: {k} and {seen[v]} share the id {v}")
        seen.setdefault(v, k)
    for f in sorted(FORMS.glob("*.json")):
        qid = json.loads(f.read_text())["quest"]["id"]
        if f"quest:{qid}" not in ids:
            out.append(f"formids.json: {f.stem} has no ids yet (run plugin.sh pg-test over every station)")
    return out


def spot_faults() -> list[str]:
    """The place's quests.jsonl against posts.json as it now stands: no two rows with one id; every hall spot is
    posts.json's (a hall thing takes it each time); every drafted outside row, whose position came from posts.json,
    still equals it (x, y, z within 2 units). A row is hand-owned once written and the tool never rewrites it, so a
    stale one is the place agent's to re-seat."""
    import math
    from tools.places import quest_spots
    rows = quest_spots.read(tl.REPO / "newworld/places" / PLACE)
    out, by = [], {}
    for r in rows:
        if r["id"] in by:
            out.append(f"quests.jsonl: two rows have the id {r['id']}")
        by.setdefault(r["id"], r)
    for st in STATIONS:
        for f in build(st):
            for rid, want in f.posts_spot.items():
                if want is None:
                    continue
                sid = quest_spots.spot_id(f.qid, rid)
                if rid in f.inside:
                    at = next(r["at"] for r in f.form["refs"] if r["id"] == rid)
                    if at != want:
                        out.append(f"{f.sid}: hall spot {rid} is not posts.json's (hall spots come from posts.json every time)")
                    continue
                row = by.get(sid)
                # a drafted row whose x, y are the post's was seated by the tool from posts.json; one moved by hand
                # in x, y is the place agent's own and is left alone
                if (row and row.get("drafted") and math.dist(row["pos"][:2], (want["x"], want["y"])) <= 2
                        and not f.offset_spot.get(rid) and abs(row["pos"][2] - want["z"]) > 2):
                    out.append(f"quests.jsonl: row {sid} stands at height {row['pos'][2]}, posts.json now holds "
                               f"{want['z']}; the row is hand-owned once written (the tool never rewrites it): the "
                               f"place agent re-seats it")
    return out




def arrival_faults(forms=None) -> list[str]:
    """An arrival the player must walk into after a line: the box (the builder's, 1,200 units square) must not hold the
    speaker of the line that opens it, or the player talking there is already inside when it opens and never enters."""
    from tools.questform.rules import arrival_inside
    return [f"{f.sid}: {m}" for f in (forms if forms is not None else [f for st in STATIONS for f in build(st)])
            for m in arrival_inside(f.form)]


def faults() -> list[str]:
    t = tl.tally()
    have = set(t["shapes"]) | set(t["adjacencies"])
    cov = coverage()
    out = [f"no station covers {s}" for s in sorted(have) if s not in cov and s not in REFUSED]
    out += [f"{', '.join(cov[s])} covers {s}, which no quest uses or plans" for s in sorted(cov) if s not in have]
    NEEDS.clear()
    for st in STATIONS:
        build(st)
    seeding = bool(os.environ.get("PG_SEEDING"))     # pg-test, which assigns the missing ids
    needs = [f"stations: {n} (the place agent seats it by hand)" for n in sorted(set(NEEDS))]
    if seeding:    # pg-test builds every placed station; one still waiting for its spots is left out, never blocks,
        # and a station that covers a shape no record uses any more still builds (the gate's check names it)
        for n in needs + [o for o in out if "which no quest uses" in o]:
            print(n.replace("stations: ", "stations: waits: ", 1), file=sys.stderr)
        needs, out = [], [o for o in out if "which no quest uses" not in o]
        if os.environ.get("PG_PARTIAL"):   # pg-test of named stations: coverage is the whole run's question, named only
            for o in [o for o in out if o.startswith("no station covers")]:
                print(f"stations: not judged on a partial run: {o}", file=sys.stderr)
            out = [o for o in out if not o.startswith("no station covers")]
    return out + needs + site_faults() + base_faults() + ([] if seeding else id_faults()) + existing_faults() + spot_faults() + arrival_faults()


def _draft_spots() -> None:
    """A first spot outside for every station thing with no row in the place's quests.jsonl, from its post in
    posts.json (marked drafted, with its why); rows already there, the owner's, the drafter's or the place agent's, are
    never changed. Things in the hall take their post's spot each time from posts.json."""
    from tools.places import quest_spots
    d = tl.REPO / "newworld/places" / PLACE
    d.mkdir(parents=True, exist_ok=True)
    rows = quest_spots.read(d)
    have = {r["id"] for r in rows}
    people = [r["pos"] for r in rows if str(r.get("ref", "")).startswith(("npc.", "person.")) and r.get("pos")
              and (r.get("space") or "exterior") == "exterior"]
    new = []
    for st in STATIONS:
        for f in build(st):
            for r in f.form["refs"]:
                sid = quest_spots.spot_id(f.qid, r["id"])
                at = r.get("at")
                if sid in have or not at or at.get("interior") or r["id"] in f.inside:
                    continue
                have.add(sid)
                pos = [round(at["x"], 1), round(at["y"], 1), round(at["z"], 1)]
                if r["id"].startswith("person."):
                    # two people never share a post's point: each stands a body's width and a step from the others
                    while any(((pos[0] - q[0]) ** 2 + (pos[1] - q[1]) ** 2) ** 0.5 < 80 for q in people):
                        pos[0] += 80
                    people.append(pos)
                new.append({"id": sid, "quest": f.qid, "ref": r["id"], "space": "exterior",
                            "pos": pos, "rot": [0, 0, 0],
                            "drafted": True, "why": f"station {st['post']} ({st['title']}): its post's spot in posts.json"})
    if new:
        with (d / quest_spots.FILE).open("a", encoding="utf-8") as fh:
            for row in new:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")


GREEN = tl.REPO / "out" / "pg-test-green.json"   # each form's hash at its last green pg-test (this machine only)
# every green stations plugin, kept outside any worktree (a landing removes the worktree and its out/), keyed by its
# inputs; latest.json names the last one and the stations it holds (infra/gpu-box/proof_plugin.sh lays it)
KEPT = Path(__import__("os").environ.get("ARGONIA_PROOF_KEPT", Path.home() / ".argonia/state/proof"))


def keep(esp: Path, forms: Path) -> Path:
    """A green stations plugin copied to KEPT as <key>.esp, the key the hash of the plugin and the forms it was
    built from, and named in latest.json with those forms' stations."""
    import hashlib
    import shutil
    h = hashlib.sha256(esp.read_bytes())
    built = sorted(forms.glob("*.json"))
    for f in built:
        h.update(f.name.encode() + f.read_bytes())
    KEPT.mkdir(parents=True, exist_ok=True)
    to = KEPT / f"ArgoniaProvingGround-{h.hexdigest()[:12]}.esp"
    shutil.copyfile(esp, to)
    (KEPT / "latest.json").write_text(json.dumps({"esp": str(to), "forms": [f.stem for f in built],
                                                  "tree": str(tl.REPO)}, indent=1) + "\n")
    # the proof ledger: each kept plugin's sha256 and the commit its tree stood at, so a still stamped with it proves
    # which cures it holds (tools/ingame/faults.py proof_of)
    import datetime
    import subprocess
    commit = subprocess.run(["git", "-C", str(tl.REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    with (KEPT / "kept.jsonl").open("a") as f:
        f.write(json.dumps({"esp": to.name, "sha256": hashlib.sha256(to.read_bytes()).hexdigest(), "commit": commit,
                            "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}) + "\n")
    return to


def _hash(f: Path) -> str:
    import hashlib
    return hashlib.sha256(f.read_bytes()).hexdigest()[:16]


def placed(form: dict) -> bool:
    """Every ref of the form has its spot (or lies in a container or on a person, or is a reference another plugin
    stands where its own day puts it), and no form id waits on the place's draft."""
    return UNDRAFTED not in json.dumps(form) and all(
        "at" in r or "container" in r["placement"] or "carried_by" in r["placement"] or "existing" in r["placement"]
        for r in form["refs"])


HALL_WHY = ("the station stands it at its hall post's `at` or `beside` in posts.json, on the ground floor's walking mesh, "
            "looked at from the hall's door; the stations keep no quests row for a thing in the hall")


def _promise_rows(forms: list) -> int:
    """A promise row for each station placement no row says yet, keyed by its reference (`PGnn placement <ref>`):
    shown by its spot in the place's quests.jsonl (built), or, for a thing in the hall, by its post (accepted)."""
    from tools.places import promises, quest_spots
    d = tl.REPO / "newworld/places" / PLACE
    rows = promises.load(d)
    said = {s.get("key") for r in rows for s in r.get("said") or []}
    spots = {r["id"] for r in quest_spots.read(d)}
    gathered = {c["key"]: c for c in promises.gather(PLACE)}
    n = max((int(r["id"][1:]) for r in rows if str(r.get("id", "")).startswith("p") and r["id"][1:].isdigit()), default=0)
    new = []
    for st, f in forms:
        for r in f.form["refs"]:
            if "at" not in r and "existing" not in r["placement"]:
                continue
            where = f"{f.sid.upper()} placement {r['id']}"
            k = promises.key(where, "")
            words = gathered.get(k, {}).get("words")
            if k in said:
                continue
            said.add(k)
            n += 1
            sid = quest_spots.spot_id(f.qid, r["id"])
            name = r.get("name") or r["id"]
            # the sentence the row says, as every place's rows carry it (said_faults prints it when it goes)
            row = {"id": f"p{n:02d}", "said": [{"key": k, "where": where} | ({"words": words} if words else {})],
                   "show": "quest"}
            if "existing" in r["placement"]:
                row = {"id": row["id"], "what": f"{name} ({r['id']}): station {st['post']} ({st['title']}) uses the "
                       f"place's own piece", **{k2: v for k2, v in row.items() if k2 != "id"}, "verdict": "accepted",
                       "why": "the station names a piece the place's draft lays (its formids ref), used as it stands"}
            elif sid in spots:
                row = {"id": row["id"], "what": f"{name} ({r['id']}): station {st['post']} ({st['title']}), its spot in "
                       f"quests.jsonl", **{k2: v for k2, v in row.items() if k2 != "id"}, "quest": [sid],
                       "verdict": "built", "why": "a spot of the place's quests stage, from its post in posts.json"}
            else:
                row = {"id": row["id"], "what": f"{name} ({r['id']}) in the hall, at its post's spot in posts.json",
                       **{k2: v for k2, v in row.items() if k2 != "id"}, "verdict": "accepted", "why": HALL_WHY}
            new.append(row)
    if new:
        with (d / "promises.jsonl").open("a", encoding="utf-8") as fh:
            for row in new:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return len(new)


def write() -> int:
    for d in (FORMS, EXPECT):
        d.mkdir(exist_ok=True)
        for f in d.iterdir():
            f.unlink()
    _draft_spots()
    n, forms = 0, []
    for st in STATIONS:
        for f in build(st):
            (FORMS / f"{f.sid}.json").write_text(json.dumps(f.form, indent=1, ensure_ascii=False) + "\n")
            if f.steps:
                (EXPECT / f"{f.sid}.txt").write_text(f.expect_text())
            forms.append((st, f))
            n += 1
    _promise_rows(forms)
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["write", "check", "ready", "green"])
    ap.add_argument("out", nargs="?")
    ap.add_argument("only", nargs="*", help="ready: only these stations (pg05; pg11 takes its three forms), or "
                                            "'changed': those whose form changed since the last green pg-test")
    a = ap.parse_args(argv)
    if a.cmd == "green":     # pg-test passed over these forms: remember each one's hash
        GREEN.parent.mkdir(parents=True, exist_ok=True)
        done = json.loads(GREEN.read_text()) if GREEN.exists() else {}
        done.update({f.name: _hash(f) for f in sorted(Path(a.out).glob("*.json"))})
        GREEN.write_text(json.dumps(done, indent=1, sort_keys=True) + "\n")
        esp = tl.REPO / "out" / "ArgoniaProvingGround.esp"
        if esp.exists():
            print(f"stations: the green plugin kept as {keep(esp, Path(a.out))}")
        return 0
    if a.cmd == "ready":     # the forms whose every thing has its spot (the hall's wait on the place's draft)
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        ready = [f for f in sorted(FORMS.glob("*.json")) if placed(json.loads(f.read_text()))]
        if a.only == ["changed"]:
            done = json.loads(GREEN.read_text()) if GREEN.exists() else {}
            changed = {f.stem.rstrip("abc") for f in ready if done.get(f.name) != _hash(f)}
            ready = [f for f in ready if f.stem.rstrip("abc") in changed]
        elif a.only:
            ready = [f for f in ready if f.stem.rstrip("abc") in a.only or f.stem in a.only]
        for f in ready:
            (out / f.name).write_text(f.read_text())
        print(f"stations: {len(ready)} of {len(list(FORMS.glob('*.json')))} forms placed: {', '.join(f.stem for f in ready)}")
        return 0
    bad = faults()
    for b in bad:
        print(b, file=sys.stderr)
    if a.cmd == "write":
        print(f"stations: {write()} forms from {len(STATIONS)} stations")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
