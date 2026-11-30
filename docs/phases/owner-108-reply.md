# Owner issue #108: the reply for the lead to post on the issue

The lead posts the first part (the section-by-section reply) and the second part (the answer about the modding skills)
as comments on [#108](https://github.com/jtattersall09403/skyrim-argonia/issues/108), not on a new issue. Every fact
below was taken from the rows of [owner-108](owner-108.md) and checked against the files named; the files are in the
repository on the main branch.

## Part 1: the reply, section by section of your original request

You asked for one answer for each section of your original request, and you were right that this belongs on this issue
and not on #115. Here they are, in your order and under your headings. Every row you listed is delivered and on the
main branch. Nothing is in the game yet, because the one world rebuild and the one deploy that you asked for come at the
end. The rebuild is now running, as the last part of this reply explains.

**Sort/finalise the "still owed" things on the plans update**

- The talk-write skill now serves the new world. A drafted place's talkers and their speaker briefs are made by
  `tools/argonia_world/talk_place.py` (tested on Teel-Fen Weir), and the skill is routed from place-system and
  quest-system. No skill was removed.
- The block test is rebuilt as a proving ground in the new world, with a station for each building block our quests
  need and the Argonia travel shout to reach it: 14 stations, over every shape the quests use, and a recorder so that a block you have proven stays proven. Later we built the blocks the main quest and the
  communion deeds needed (11 more stations). Correction: "15 more blocks owed" was the count before those were built;
  seven then remained, and on 2026-11-30 they were built too (6 more stations, posts 28 to 33), so none is owed. Read how it works in `docs/design/block-test.md`. **Owed by you:** the
  in-game walk of the stations, listed in `docs/phases/owner-108-block-test-walk.md`, once the game is deployed.
- Black Marsh & Valenwood's Sunshine card and its world records are out of the build, and a new game starts in the
  new world. The deploy applies the Sunshine change.
- The comments in code and build inputs that named moved files are corrected without making any built place stale.
  The gate now fails on any dead path (`tooling/dead_paths.py`, 0 found). Eight files whose comments are part of a
  build key keep their old comment until the rebuild; that is one commit just before the rebuild.
- The 56 broken links in the story folder (62 when counted again) are fixed, and the story explorer is republished at
  the same address.
- The killable-people wording is settled: our places' people are made killable whatever mod they came from, in the
  code and in the quest documents.

**Magic proposal feedback**

- One proposal, from broad research of the Nexus, replaces the options: `docs/research/magic/PROPOSAL.md`, with its
  tables as data in `newworld/sources/magic/magic.json`. It covers the alchemy mod, the spellmaking mod, the nature
  arts mod, Magic Expanded, Mark and Recall at Morrowind's level, Argonian destruction and conjuration, communion
  worked out for each tree and tree minder, the Argonian magic faction, whether the ecology really gives disease and
  poison, and Call the Wind taken out.
- Since issue #115 was written, you accepted it on #105, with all four calls in section 16. It is now a phase of its
  own, `docs/phases/nw-magic.md`, with each action, when it happens and its status. The first lane's work is done,
  the stack series follows the world's origin move, and the magic patch plugin follows that.
- **Owed by you:** nothing now; your read of the communion deeds comes with the walk of the places.

**Place drafting feedback**

- Routines and door locking were checked against Skyrim (`docs/research/skyrim/routines-and-locks.md`): rooms are
  owned, private and locked by wealth, with keys, and evenings are spent at the inn.
- The plan for people's appearances is `docs/design/appearances.md`: parameters by tribe and region, heads that match
  bodies. The profiles and resolver are built and tested on the six places. The faces themselves are made when the
  appearance bake is run.
- Place maps are in the studio, with a minimap in the editor (`tools/places/placemap.py`, the Map sheet), and from a
  drafted place's panel on the Atlas. Maps are made again automatically when a place's draft changes.
- Varied interiors: place-rooms and place-dressing now require each household its own room and furnishing by hand,
  and an `interiors check` fails near copies.
- Helstrom's unit selection is fixed (944 pieces down to 60). The sick Hist's look is new art made from its own
  textures, with sick, healed and dead states at Jal-Veesa and one outpost. The studio has notes and skill lessons as
  you go, dark mode by default, a hide-plants toggle, a Ways in list, a Services tab and opaque doors. Teel-Fen
  Weir's gear is reconciled. The clothing picker keeps each people's dress to its own, with a test over every place.
  Like-for-like swaps by hand come first in place-adapt, from the piece index with looking.
- Helstrom's streets, squares and five designed ways in are in `newworld/places/helstrom/streets.md`.
- **Owed by you:** your review and Save and finalise of each drafted place, and your walk of Helstrom's streets.
  Your notes from this morning (the boat, the hide, services indoors and outdoors, the marker names, Jal-Veesa's
  shrines) are being answered separately; they wait for the origin move, which renumbers every place's files.

**General development requests**

- Disk: 27 GB free with 18 lanes working (it was 6.7 GB), the mod packs cut to what records use, and automatic tidy
  rules with a test. The disk was not grown.
- The modding skills were studied twice; Part 2 below gives the answer you asked for.
- Every dependency's AI clause was read from its live page (2026-11-29). One pack, Phitt's Velothi, was refused and
  removed, and no place used it. A test guards it (`tooling/tests/test_ai_clause.py`).
- Project Tamriel's interior guide was gone through item by item (313 items, with a verdict each, in
  `docs/research/pt-interiors/ITEMS.md`) and folded into the place skills and checks. The pages the wiki refused are
  listed for you.
- Beds without fur: 22 beds on six frames, in the studio's catalogue.
- The plugin tools now read only what they need of the world, so quest and place builds are no longer killed for
  memory (a place check from 9.6 GB to 1.6 GB).
- You allowed a script compile check, and it is built and working on the build machine. It compiles all 12 of our scripts in
  `papyrus/` in under a second and, on a copy with a misspelt function, fails with the file and line ("ARG_LineEffects.psc
  (17, 14:18): Unresolved function name 'Runn'"). It uses the open-source Caprica compiler, made to build on Linux with a
  small patch of ours (`tooling/caprica-linux.patch`), and the game's own script sources, which were copied once from
  the play machine and are never committed. The gate runs it whenever a script changes. For the three scripts I
  compared, its compiled output has the same instructions as the Creation Kit's. The Creation Kit's compiler still
  makes the scripts that ship. The recipe is in `papyrus/README.md` and the quest-build skill.

**New art proposal feedback**

- The proposal was rewritten whole: need against cost over all 258 places, the look that avoids the "AI" feel, the
  upscale trial, a gentler hut, a whole glaive in the explorer, and cheap grunt-work agents (`trawl`, `tally`). See
  `docs/research/new-art/PROPOSAL.md`.
- Since issue #115 was written, you approved it on #94 with changes: faction emblems, shop signs, the Eye of Argonia,
  the tribes' signature weapons and the Argonian room kit. Bells are not made, and the Root-Folk houses are rewritten
  to what we have. It is to be delivered through the world build as a phase of its own, with pointers in the other
  phases, as magic is. Its phase file is written (`docs/phases/nw-art.md`), and the asset explorer is republished with
  the pinch zoom mended, the Root house drawn properly and the straightened glaive.
- **Owed by you:** your judgement of the whole glaive in the explorer, and later of the root-overgrown Xanmeer pieces,
  asked when the first place that needs them is drafted.

**Game world/gameplay requests**

- Soundscape: 24 regions layered over six periods of the day from the local ecology, 12 new sounds made with Fal,
  alarm calls before danger, and a loading screen fact. Then it was researched again against the best sound mods and
  real wetlands (48 findings, 9 changes and 7 additions). Read `docs/design/soundscape.md`.
- Black Marsh & Valenwood's worldspace is out of the game, and a new game starts in the new world.
- City music: 11 pieces, two takes each. Town music: 7 pieces, one for each region with towns. They are in the
  music explorer, which you approved this morning, and are wired in.
- FreeClimb is set to W and Left Shift. The underwater combat mod (Nexus 137744) is added to the stack.
- **Owed by you:** hearing all of it in game after the deploy. The crocodile and kagouti bellows you found silent are
  being measured and mended.

**Story/quests feedback**

- The opening teaches one novice spell for each school you chose with the profession, from one table. The vanilla
  Flames and Healing spells are taken off the player.
- Two further rows you set in session are done: the main-quest records that asked for more than the quest form allows
  are put right, with journal entries that name the thing, the place and the obstacle; and the Illusion test of the
  twelfth main quest can be passed by a character who followed the story.
- **Owed by you:** your walk of the opening after the deploy.

**What has changed since issue #115 was written**

- You chose the world's origin on the Atlas (issue #111), and the move is owed after the rebuild. The rebuild is
  running now, together with the work on the two island worldspaces. The order after it is: the move, the navmesh and
  world file, the isles, the places rebuilt, the quests seeded, the Atlas and explorer, the distant view, the deploy,
  and a new game. After the origin move, the work on your place notes from this morning resumes.
- The magic proposal is accepted (#105) and the new-art proposal approved (#94); each is a phase of its own.

## Part 2: what we adopted from the modding skills after reconsidering

You asked what we now take from the modding skills. The first study (README, 2026-11-29) judged each toolkit as a
whole. You asked for more than that, so a second study went item by item: 2,035 items from 19 sources, each judged
against our quest builder, our scripts, our tools and our recipes, with every claim that disagreed with our code
measured in Skyrim's own files first. The whole account is in `docs/research/modding-skills/AUDIT.md`. In short, we
adopted three tools and a dozen pieces of knowledge, which the table lists. We already had most of what the toolkits know about quests. We
rejected the toolkits' own Windows programs, because ours run on Linux and are proven in game.

| Item | Verdict | Where it now lives |
|---|---|---|
| Crash-log reader (about 115 diagnosis rules) | adopted | `tools/crashlog/`, run as `python3 -m tools.crashlog <log>` |
| Sound file reading, checking and making (WAV, XWM, FUZ) | adopted | `tools/audio.py`, with tests |
| Measuring a kit's pieces, to build rooms and dungeons from a kit | adopted | `tools/places/kit/` and the skill `place-kit-rooms` |
| Every load door names its patch of walking mesh | adopted | the place build writes it, and the place check fails a door without it |
| Every room belongs to a location | adopted | carried rooms take the location of the ground they open onto, and the check fails a room without one |
| A quest person who is already dead must not stall the quest | adopted | the quest builder lets that person's slot take a dead person |
| A thing the quest takes back is a quest object | adopted | the quest builder, for each thing a quest takes back |
| Greetings picked at random | adopted | the dialogue builder, except a first-meeting greeting |
| Compile must produce a compiled file for every script | adopted | the compile step fails if any script has none |
| No curly quotes, long dashes or single-character ellipsis | adopted | a rule on every quest text and a dialogue ban |
| A taught vanilla spell must not carry conditions tied to its quest | adopted | the quest check refuses it |
| Walking-mesh rules (one piece per mesh, joined edges, floors not stacked) | adopted | checked on every place build |
| Recipes for the owed quest blocks, from how Skyrim builds them | adopted | `docs/design/blocks.md`, "How each approved block is built" |
| The 64-cell limit on how far from the origin a world may be played | adopted as a finding | `docs/research/modding-skills/WORLD-ORIGIN.md`, which led to your origin call on #111 |
| Spriggit round trip, the engine's reload rules, missing textures, start-up lists, dialogue tied to speakers, conditions on the player, copying a room from a source cell, interior walking mesh from collision | already had | the quest builder's read-back, the blocks document, `tools/newworld/assets_audit.py`, `place-rooms` and `tools/navmesh` |
| Claims that our measuring showed wrong (a 1,296-triangle limit, edges meeting within 16 units, a stopped quest reading stage 0) | rejected | measured in Skyrim.esm; the 1,296-triangle and 16-unit rules are withdrawn |
| SpookyPirate's AutoMod wrappers (the audio, mesh, MCM and Papyrus skills you named), MCM menus, VR, save editing | rejected | they are thin wrappers over a Windows program, and we ship no menu |
| Blender cell round trip, MO2 and LOOT tooling | rejected | our studio is the 3D bench, and we use no mod manager |
| DevBench (the in-game test bridge) | shape only, not installed | no in-game work was done in that lane; our own bridge is proven in game |
| 14manj01's worldspace generator | rejected as a tool, kept as knowledge | its measured notes gave the 64-cell limit and the walking-mesh rules above |

The changes cannot all be seen until the build. The doors, rooms, dead people, quest objects and greetings
reach the game at the one rebuild and deploy, and the block test's walk lists what to look for at each station.
