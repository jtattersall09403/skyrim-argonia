# Owner rulings that still bind

These are the owner's rulings that bind, in his own terms. A new ruling is added the day it is made, with the
date and the issue. The project is the new world, our own worldspace of the whole of Black Marsh
([0042](decisions/0042-the-new-world-is-the-project.md)); earlier rulings that were only about the retired Black
Marsh & Valenwood (BM&V) version of the project are in git history and no longer bind.

## The goal

- Our own world of Black Marsh as a new worldspace, with our places carried from source places and adapted by
  hand, the soulslike collection xyf1u3 for combat out of the box, FreeClimb and Skyrim's five schools of magic,
  and our storyline, quests and factions made for that world. This is the project the owner ruled on 2026-11-26
  (the last entry of this file; [PLAN](PLAN.md) section 1).
- A new game takes the player straight into our own authored opening, nothing via Helgen and no alternate-start
  menu, as Enderal does it (2026-11-05).
- Agents verify by reading the files the game will consume (the ESP, the scripts, the DLLs, the profile) and loop
  until that read meets the bar; what only the game shows is checked by an agent's hand-driven walk in the loop's
  session, and only feel, sound balance or taste goes to the owner (2026-11-05, widened 2026-12-03: "Plan to use it
  to do as many of my walk checks as possible as well please").
- Write and review the first act before building any block, so the blocks are the ones the story needs; aim for
  a small set of blocks that combine into many quest dynamics, so proving each once (and their connectors once)
  proves every quest built from them, like a proof by induction; if a block is too hard, re-author the quests
  around the blocks that work (2026-11-05).
- Decided by the agents under the owner's hand-over (2026-11-05, "gate nothing on me; full permission"): the four
  free Creation Club files' self-starting quests are stopped like vanilla's; our plugin ships `Argonia.ini` to set
  the race-menu pose to the plain standing state in place of the bound-hands one (a blank, as Live Another Life ships,
  left the preview turned on its side: #128); the Creation Kit EULA was accepted with the owner's OK.
- The play machine signs the Administrator in automatically at boot (Sysinternals Autologon, the password stored
  encrypted), so Sunshine's cards can start after any reboot (owner, 2026-11-06).
- An agent may launch the game to warm Community Shaders' shader cache before the owner plays (owner, 2026-11-06);
  it tests nothing that way.
- The quest review loop (owner, 2026-11-06): the planner judges which findings matter and when the loop ends, not
  a reviewer finding nothing; one shared bar for "blocking" (an unfinishable path, a contradiction with the record,
  the world or the lore, a 0006 or 0035 breach); settled findings stay settled; fixes subtract before they add;
  a branching budget keeps quests simple (some branching for interest); agents write only what the lore and data
  give, so no unsourced claims are made in the first place; quests lean on action, danger and discovery, not on
  law and custom; no long hand-overs (small fixer agents, the loop's state in a file). Blocking also covers a quest
  that does not use the player's in-game skills (not fun) and one harder to script than an average Skyrim quest.
  Within a questline, earlier choices and endings do not change later quests' stages (no multiplying branches);
  only planned finale choices carry forward. The whole main quest is reviewed against these rules: keep the
  treasure hunt, the spies and its spirit, make it more Black Marsh, more exciting, less bureaucratic.
- Process as light as possible. Each kind of change is proven once as a building block, by the quest walk that
  uses it (2026-12-07), and everything is built from the blocks.
- Delete as much as possible; this was a throwaway repo.

## Machines and money

- AWS, London. $150 a month is a target, not a stop (owner, chat, 2026-12-07: "AWS budget - 150 was just a target -
  keep going until this work is completed. After it is, I will consider what we can do to work more cheaply going
  forward."): work on #118 and #119 carries on past it until complete; machines are stopped when idle and the
  month-to-date is reported at each check-in; cheaper ways of working are the owner's to consider afterwards.
- The build VM is on demand (the owner's change, 2026-11-05) and runs only about 8 to 10 hours a day; the play
  machine is the g4dn on demand (decision 0039). Every job resumes from where it got to after an interruption (decision 0037).
- Agents may always start and stop the game machines; a stop is never a reason to wait (2026-10-30).
- The game machine runs Windows (the licence cost is approved); the build VM stays Linux.
- 2026-11-29, decided by the lead, for the owner to confirm (#108): beds without fur are our own copies of the held
  beds with the fur covers repainted in cloth we already hold. Rich homes get the Xanmeer stone bed under a burgundy,
  green or blue blanket. Ordinary homes get King of the Murkmire's log or plank beds under a plain blanket (the
  Ashlander mat's cloth, or natural, green, burgundy or blue burlap). The poorest get the bare frame with its straw
  mattress and pillow, or the Ashlander cloth sleeping mat. Dunmer households get Solstheim's Dunmer beds. The
  Dunmer bedding and Skyrim's rugs were tried as covers and refused: the first looks plainly Dunmer, and the rugs look
  like hides.
- 2026-11-29, decided by the lead, for the owner to confirm (#108): the quest blocks are built as Skyrim's own
  quests build them; a block is proven by the quest walk that uses it, and a proving-ground station is made only to
  narrow down a fault a quest walk could not explain (2026-12-07). Some points are for you to confirm. The main
  quest's ending is a fade to black, the switches behind it, the vision's messages and the fade back, and is not a
  scene with speakers, because nobody speaks in it. MN14's duel is a real fight that ends when the gate-captain yields,
  not a tavern brawl with fists. The player's name is entered in the character menu opened at that stage, as
  Skyrim's opening does. The last seven blocks (the first theft, a visitor who wakes you, a called ally, a defence with an
  hour to prepare, a place that changes, a potion the player made and the ending scene with speakers) were built on
  2026-11-30 at the owner's word (#108, "Leave nothing owed. Deliver."). A
  made potion needs no plugin of ours: measured on SKSE's own Papyrus, a potion the player brews is a created form
  (form id FF......) whose effects SKSE's Potion functions read, so the generic script finds and takes it.
- Tidy up: delete temporary files, captures and anything we will never need, on the VM and in the bucket; never
  archive rubbish "to be safe" (2026-11-02). Claude usage is reported as a percentage of the weekly allowance
  (about 1% per $19), never in dollars.
- Stale machine images are deleted (2026-11-02, "explicit permission").
- Changes to the owner's live services (the play-switch Worker, the play page, the stream config) get an owner
  call first (2026-10-30).

## Playing

- **The game starts in third person** (owner, chat, 2026-12-07): "we want the game to start in third person and mostly be played in third person, so you need to have picked your race immediately." A new game opens the race, face and body screen at once and leaves it in third person (ANW_TravelGive).
- Controls: keyboard and mouse on the Mac; on the phone the GameSir X2s or on-screen touch; the whole game must
  be playable by touch (2026-10-28). Moonlight's Android app is an option.
- Latency and stream health are logged automatically; the owner never records anything by hand (2026-10-28).
- Cheats and shortcuts (god mode, item grants, teleports, setstage) are allowed whenever they make something
  easier to test (2026-10-28).

## Working with the owner

- One GitHub issue per owner check or owner call (`tooling/owner_inbox.py`), assigned to the owner, closed when
  answered; an owner comment wakes the build VM (wake.yml). Only the owner's own GitHub text counts; the repo
  is public (2026-10-31).
- Owner check-ins are plain English: one check per bullet, places named, how to reply, costs.
- Hand over nothing partially finished; "known issues" only for what truly cannot be fixed, each with why
  (2026-10-30, 2026-11-03, 2026-11-04).
- Work is finished when what was asked is done. An agent's return that lists things falling short of the ask is
  not finished and is not reported as finished: every brief sets the bar and the order to iterate until it is met, and a
  return short of it goes on, the agent while warm, its successor once cold (2026-11-24, #96; 2026-12-11; 2026-12-25).
- When the owner reopens the studio after agents have answered his notes, he sees his last autosave, where he had
  got to, with the new actions on top (2026-11-24, #96). Studio asks of the same day: every thing that acts as a
  light source carries its light, not only torches; two fingers drag the scene, pinch moves towards what is looked
  at, a swipe orbits the selected thing into the centre; a Deselect button; a faint edge outline; trees can be
  selected, noted and moved, and tree notes feed that tree type's generation rule; a drawn route is walked.
- The studio always shows the latest version of each place, with the corrections and edits the owner asked for or made
  himself, ready for him to start or keep working on; a guard or a tool that stands in the way of that is ours to
  sort out, not his to be asked about (2026-11-25, #100).
- Method changes are applied and recorded without asking; a goal change is an owner call (2026-10-28).
- Agents stop only when the work is complete, a blocker needs the owner, or at a handover the owner asked for.
- A tool gap met in the work is closed by us: make whatever tool change is needed, then finish the work with
  it; never hand the owner an item that "needs a tool change" (2026-11-22, #88, on a place's own ground paint).
- A place's review issue carries only what needs the owner's eye. Working adaptations (houses from a second
  source beside the main one, posts footed on added rocks where the ground cannot be raised) are always fine and
  are not flagged (2026-11-22, #88). Decided by the lead, for the owner to confirm: a quest thing is reported
  only when the player has no marker, journal line or spoken pointer to it; the sight test's bare result is not
  an owner item. Everything a place's record promises (the eggs in Jal-Veesa's and Teel-Fen Weir's sap pools)
  is audited against the built place before it lands (2026-11-22, #88).
- Items and gear are tailored to Black Marsh, with their data in the database: every tier of Skyrim's gear
  progression has our own equivalent, some Skyrim materials shared where the feel stays Black Marsh; Imperial
  gear is rare and situational (2026-11-22). Decided by the lead (#89) and confirmed by the owner (2026-12-09): the ladder and
  bands of docs/design/items.md; bog iron uncommon; chitin traded, bonemold only in Dunmer places; smithing
  perks kept through a power class per material; two mods added (New Armory Argonian Weapons, Beyond Skyrim
  Bonemold Weapon Pack).
- All weapons and armour have smithing recipes (2026-11-22).
- MN01: no starter kit in the barge. Dralin says the player will need to look after themselves on the road, has not
  much to spare, and offers a pick of one through the trade topic only; the quest data sets the picks, and a spell
  pick is the school's native Novice spell (2026-11-22).
- Item types and frequency vary by region and locality as part of each region's identity, and make sense at
  every level from one fisherman's hut up through locality and region to the province (2026-11-22).
- A place's ground is changed as little as possible: much went into generating the world, and editing the place
  is the expensive end of the ladder. Ground is repainted or reshaped only where a check, a walk fault or a plain
  visible fault needs it; where the words are only cosmetic, the record, quest or story prose is changed to fit
  what is there (2026-11-22).
- The province's ground and plants are good and stay as built; a change of ground made by place building is the place's own patch
  (2026-11-22).
- A place is built starting from what its record, people and quests promise, not audited for promises only at the
  end; what a quest needs of a place (a sick Hist, a dead-Hist ending) is built with the place, with a way for the
  owner to check it (2026-11-22).
- No owner capture sets for places: the owner looks in the studio. Reports do not repeat that nothing has been seen
  in game or that feel is untested (2026-11-22).
- Gear and item rules are authored for our place (its region, culture, kind, tier, wealth, its holders' trades),
  never from what the source place's mods happened to supply; most sources will have no Argonian gear of their own
  (2026-11-22; Jal-Veesa's stock stays as it is).
- A piece is never hidden by pointing it at a missing texture: the game draws that as a lilac block. Hide it with a
  fully transparent texture or another proper way (2026-11-22, on the dead Hists' leaves).
- A wider gear ladder (more packs, relabelled where they fit the feel) is for places from here on: the six Act I
  places are not restocked for it (2026-11-22).
- The gear ladder's priorities are breadth and fit to the feel and lore, across all our factions and cultures;
  a piece need not be exact, only fit when relabelled. Crossbows (Dawnguard) are in; a glass-recolour obsidian
  is fine unless a better one exists (2026-11-22).
- The repository is the clean current truth: no history is kept for its own sake. Files that only record
  retired names, dead quests or superseded plans are deleted; records we need are brought current (2026-11-22).
- Walks through a place (roads, streets, walkways, gangplanks) are kept clear of tents, fires, cooking gear,
  rigging, plants and clutter unless a walk is deliberately blocked for a written reason (2026-11-22, Ashgate
  Landing). The owner deleting one barge's rigging because it blocked its gangplank is his call for that barge,
  never a rule that ships lose their rigging: a lesson drawn from an owner edit is the fault's shape, not the fix.
- The studio: the camera turns about what is selected; a thing made of several pieces (a house with its porch and
  door, a ship with masts and rigging, a tent with its bedrolls) is selected and moved as one; people can be
  selected and moved; moving in the wanted plane must be easy on a tablet (2026-11-22).

- 2026-11-23: notes sent with the studio's "submit for agent" button are actioned at once, on top of the owner's open autosaved session, which stays his and unfinalised; agents never wait for a Save and never finalise for him. Save and finalise is his alone and means the place is finished (Ashgate Landing was held seven hours waiting on a Save, then nearly finalised for him: both wrong).

- 2026-11-23 (#91): Marque Landing is kept. The Twin Lamps stay: the Chainbreakers are their more militant, interventionist successor and sister organisation. Names in general: keep what is lore and canon, drop what we invented that the owner has asked to be dropped; this is not put to him as a question again. Lead's decisions under it: the Hollow Tide crew is kept as one crew of Bramman's Brethren; the forms-of-address line keeps its canon groups only.

- 2026-11-29, decided by the lead, for the owner to confirm (#108): the gaoler's Illusion test in the main quest's twelfth quest (at Fort Chalkmoth) takes a spell cast on him, such as Courage or Calm, and the opening's Illusion spell, whatever the opening-school-spells table gives, is cast on yourself, so it does not pass. The priestess of the Temple of Dibella in Gideon, who already sells Restoration and Illusion spell tomes, now sells Courage and Calm among them: Gideon is where the sixth and ninth quests take the player, and in Skyrim the person who teaches a school sells its spells. The gaoler himself tells the player that words do not move him, and that his order tests its own by a calming or heartening spell laid on them, so the player learns the way from him. No new person was added.
- 2026-11-29, decided by the lead, for the owner to confirm (#108): the studio opens in dark mode; the Dark
  button on the view bar switches to the light look and the choice is kept in that browser. Hide plants (on the
  same bar) hides the trees, plants, ground cover and grass of the world and the place and makes them untappable;
  it is kept for that browser tab's session, so a fresh tab shows the plants again. Tapping a building selects the
  structure the source place built it as (its body, deck, posts, doors, steps and what hangs on it), worked out from
  how the source's pieces touch and stand on one another; a run of fence posts is one structure. Every batch of
  notes he sends also teaches the place skills from his edits so far, and the Notes panel has "Send lessons from my
  edits now"; each edit is taught once, so a later finalise teaches only what is new.
- 2026-11-29, decided by the lead, for the owner to confirm (#108): the soundscape follows the research of row F7
  (docs/research/soundscape/FINDINGS.md). Birds sing hardest at dawn, thin through the morning, go quieter in the
  heat of midday and give a shorter chorus at dusk; birds and the daytime cicadas stop in rain and the frogs start
  calling by day when it rains. A predator flying overhead (the hackwing) is answered by a thin, high warning whistle
  rather than the scolding that greets one on the ground, and any alarm makes the frogs and insects nearby fall quiet
  for about 45 seconds, fading out and back in. Making them fall quiet needs one small general script (it holds a
  setting up for as long as an effect lasts); everything else is records.
- 2026-11-29 (#108), decided by the lead, confirmed by the owner 2026-12-09: the studio and the stock check allow a guard's worn issue up to the guard's issue tier (Sound) above a poor place's ceiling, as Skyrim's hold guards wear the hold's armour in the poorest village; a person's own fine cloth above a poor place's ceiling is still not allowed.
- **Naga gear** (owner, chat, 2026-12-09): "'Naga gear is sold only at Naga camps' are there any non-hostile Naga camps for them to be sold at? If yes, fine, if not, this needs to be changed." Naga make is the Naga's own to make and wear. No Naga place trades (all six Naga-held places are hostile), so a player reaches it by fixed, unlevelled ways: taken from Naga bands and from each Naga camp's fixed chests up to that camp's reward band; or a few pieces sold second-hand by a general trader or fence of a place whose record says Naga visit it or are fought from it (Helstrom, and the towns and posts whose notes record Naga raiders and hunters; item_material.json naga `secondhand`), priced as carried-in goods; never new from a smith, never from an invented Naga seller. Decided by the lead on the owner's order of 2026-12-09, his to overturn.
- 2026-11-29 (#108), decided by the lead, for the owner to confirm: a room made entirely new from a building kit (a ruin, a cave run or a chamber no mod's own cell holds) is now built the same way as a carried room. It takes the lighting, sound and flags of one cell of the same mod (for King of the Murkmire's Ayleid ruins, Loreisian) and none of that cell's contents; the way in is a door of ours set inside it, its shell is laid from the kit's pieces, and its furnishing is authored and placed by code (2026-12-23). Its stairs are walked as ramps, as Bethesda lays its walking mesh over steep stairs; that applies only to rooms made new, because measured on Helstrom's rooms it would have changed the jail's walking mesh.
- 2026-11-29, place maps in the studio (#108), decided by the lead, for the owner to confirm (#108): the map is a
  Map button on the studio's left-hand rail that opens the drawn map over the 3D views, with tabs beside it for what
  you tapped, Services, Ways in and Layers; a second rail button, Services, lists the services in the side panel.
  A tap on the map shows what a thing is; a double tap, or the Go button on any row, moves the 3D camera there and
  closes the map. The minimap sits at the lower right of Our place, can be switched off under the map's Layers tab,
  and a tap on it moves the camera. A road's way in counts as designed when one of the place's own streets or walks
  ends within about ten metres of where the road arrives; otherwise the Ways in list says plainly that no street
  meets the road there. On the Atlas, a drafted place's panel has an Open the place map button showing the same map,
  drawn by the same code from the same map files, copied in each time the Atlas is rebuilt (the published page cannot
  reach the studio's signed-in server). The panel says when that copy was drawn, and every row there opens the studio
  at that spot.

## The game

- Decided by the lead, for the owner to confirm (2026-11-29, #108): climbing on the keyboard starts with W and Left
  Shift (our jump key) at a wall, as the owner asked. Pushing off the wall is Left Shift as well, and running along a
  wall while climbing is held with Option (Alt), our walk key, instead of Shift: FreeClimb refuses a Shift run key
  beside a Left Shift push-off and would then fall back to its own hard chord. The pad is unchanged (Y to climb and
  push off, B to let go, LB to run along a wall).
- Decided by the lead, for the owner to confirm (2026-11-29, #108): Underwater Combat (Nexus 137744) goes in as its
  MCO file with English text; we do not run MCO, so in water the player keeps our own attack moves while its swimming
  attack, spell and creature clips are used. It brings Sink Or Swim, which also slows you in deep water and lets you
  walk the bottom in a full set of heavy armour; its 1.7.104 rebuild (Nexus 192032) supplies the game-version file.
- Set in Argonia (Black Marsh), 4E 201 (2026-10-31, #22); what is Nordic and what is not is the Nordic rule below.
- Dialogue is unvoiced text, Morrowind-like in structure and style, adapted to Black Marsh; the writing rules live in
  the `dialogue-write` skill and `story/design/text/` (2026-10-27, 0024).
- Nothing is ever levelled against the player: creatures, enemies, loot, chests; danger bands are fixed and the
  player grows into them (2026-11-01, 0035).
- Quests have "action" (the player's skills used, varied), no talk-to-X-then-Y quests; the factions and their spirit
  are kept but the story is rewritten to grow from the new world, with creative licence to rewrite (2026-10-28,
  2026-11-12); the old Black Marsh & Valenwood quests are not built (2026-11-26).
- A detectives' faction, rival to the assassins and thieves (0025).
- Magic is curated from mods rather than authored: Skyrim's five schools, with native Argonian spells where the plan authors them (2026-11-29).
- A reward is an ordinary item unless the story needs a named one: the Ashgate strongbox's ring is a plain
  enchanted ring of about the strength and use of Fargoth's ring in Morrowind (Skyrim's Ring of Minor Health), not
  a ring of our own (2026-11-19).
- A place is drafted to its record (the place card the Atlas shows: summary, look, promises, the `source` note's
  replacements and additions); where the owner allows it a source place (2026-12-23), that is carried whole and
  adapted by hand (2026-11-20), and any source structure the record does not support is dropped (the Karsh-Naal mine; Jal-Veesa's stone terrace). Jal-Veesa's
  terrace goes and its houses stay (2026-11-19, #80).
- The record's "built from" note is a first idea the drafter rethinks (2026-11-19, #80): places are built custom from
  kits, and a source place is used only where the owner allows it (2026-12-23, #131).
- A Hist pool is always a pool of Hist sap (the sap stage's pool), never plain water (2026-11-19, #80).
- No place is moved: where a record clashes with the ground, the record changes (Jal-Veesa). Fixes are made at
  the root cause, as one decision that keeps the Atlas, the records, the sources, the story and the quests
  consistent, never symptom by symptom (2026-11-19, #80).
- The main quest is delivered as the owner authored it (main-plot.md and the MN records, Act I above all); places,
  records and sources are fitted to it, with only minor tweaks to the story where a place or the lore cannot carry
  it (2026-11-19, #80). At Teel-Fen Weir and Reed-Sill Weir the lead may make moderate changes to the story and quest
  bits affecting them (2026-12-24, below).
- A source place may serve several places, each adapted differently so no two feel alike, judged case by case: two
  stilt villages on one stilt-village source can be fine, many places on one source is not, and two mines on one
  source is not when another good mine source fits with light re-authoring; nothing may add a rule or tie-break
  against sharing a source (2026-11-19, 2026-11-21, #80). Except that no two major cities take the same source as their base; donors from another city's source are allowed (2026-12-14, #125).
- A draft never holds an obviously wrong thing: a piece floating in mid-air, a bridge without two supports, a
  stand-in box where a building's model did not resolve (Helstrom's Xanmeer pyramid); the drafting tools detect
  and refuse them (2026-11-19, #80).
- A quest's people and things at a place get first positions in every place draft without being asked, drafted
  as their real records and models, shown in the studio's Quests layer for the owner to move and note
  (2026-11-19, #80).
- A place the owner allows a source place (2026-12-23, #131) is drafted by starting from it as a connected whole and then reshaping, pruning and
  adding: the modder's arrangement, the connections between structures, patrols, daily routines, ownership and the
  rest of the wiring are carried over where the source has them; structures move as whole chunks and are put where
  our ground matches theirs (2026-11-20, #80). Where the skill place-source shows that most of any source would be
  thrown away, the place is instead built custom from kits, or designed and placed by hand from components (owner, chat, 2026-12-14: "When I
  say build from scratch, I mean the agent would use components from mods & vanilla - including lifting whole
  buildings with their door pairs, furnished interiors, etc. It would be placing things, treating them in the way
  their authors treated them, not literally creating new buildings"); never loose source pieces scattered.
- A piece is seated by sinking it into the ground; nothing is "extended" to reach it (2026-11-20, #80).
- Place-drafting agents get eyes and hands in the studio's own 3D scene, to look, probe, act step by step, judge
  and experiment as a human designer does, for a place's layout and the adapting of a carried place; steps proven
  there become automatic, their output still checked; furnishing and dressing are placed by code (2026-12-23). The
  owner will enable an MCP server or pay for a tool or a GPU machine where a measured case shows a big difference;
  no machine is changed before he says so (2026-11-20, #80).
- The place skills become a map and specialised sub-skills, with the map saying when to use which, as the quest
  skills are (2026-11-20, #80).
- **Nordic: one rule** (owner, 2026-10-27, 2026-10-30, 2026-10-31, 2026-11-06, 2026-11-10, 2026-11-20 #80,
  2026-12-08). His deciding words: "It will be very immersion breaking for there to be Nordic design elements
  sneaking into our Black Marsh game" (2026-10-27); "I want the full mod stack from that collection in, even if there
  are some nordic themed elements" (2026-11-06); "don't worry so much about the nordic elements, e.g. the sconces. as
  long as our source places are the mods + tropical skyrim we should be OK" (2026-11-10); "Nordic pieces are fine to
  keep in general" (2026-11-20); and on doors, 2026-12-08: "use the doors that ship with the building (or that the
  building is designed for), in the place where its maker put it! The 'no Nordic rule' I ALREADY relaxed ages ago to
  allow for things like this." The rule:
  1. A carried building, room or source place keeps the pieces its maker gave it, in the place its maker put them,
     Nordic or not; nothing of it is removed, refused or swapped for being Nordic. Its doors follow "Doors as their
     buildings were designed" (Working with the owner, below). A borrowed interior may look Nordic; Skyrim's Nordic
     towns may serve as layout sources.
  2. Doors and hatches are never chosen or swapped for their culture (owner, 2026-12-08: "doors and hatches I am
     always fine with being Nordic if it's easiest, or when it's what the building was designed to go with"; the doors
     rule, below). Everything else we ourselves add or author carries nothing Nordic: no Nord names, places, gods, idioms or music in our
     records, lines, journal entries or items; no Nordic piece, model or kit chosen from elsewhere for a place, a room
     or a quest. Skyrim's own story signs (a Doomstone, a word wall, a shrine of Talos) never stand.
  3. A loose Nordic piece in a carried place (a fur bed, a lamp, a banner) has no blanket ban: keep what is nearly fine,
     use the Tropical Skyrim version where there is one, take an easy swap where one suits the household, and never
     replace anything laboriously.
  4. The soulslike collection xyf1u3 and every source mod come in whole, Nordic-themed parts included. Skyrim's own
     voiced barks stay, filtered of lines naming Skyrim places, people or events (2026-10-31, #22).
  5. Agents point out a Nordic tell; the owner judges look and feel (2026-10-30, #43).
- Not everyone needs a bed and a routine, by type of person and place; a place's people count comes from the measured
  counts of Skyrim's places of that kind, and its demographics from regions.json, not from the source's homes or beds
  (2026-12-04).
- A rootworm does not come up through a Hist's sap pool. Canon (The Argonian Account, book 3) has the traveller leave
  the worm where bubbles rise through mud from an underground stream, red clay marking Gideon's stop. If a stop needs
  a hole in the ground it is made as a local patch of the place, never by regenerating terrain (2026-11-20, #80).
- Killing a person the main quest cannot go on without shows our version of Morrowind's "thread of prophecy is
  severed" message; the journal never tells the player where to go instead. Heem-Jasa in quest 3 is such a person
  until the player holds the note; after that her death is harmless and the quest goes on by the note, which needs a
  new quest block (a person must live until a stage), proven by the quest walk (2026-11-20, #80).
- Helstrom has a Xanmeer at its heart with a hall: the pyramid its source's builders left switched off was not meant
  to be absent. The hall is King of the Murkmire's throne room (the throne wing of Teeth of Sithis Halls), stripped,
  lit and lived-in; it is the city's seat, with people, hours and services, and no hostile hall story is told until
  the owner authors one (2026-12-05). Helstrom's record changes from "no stone" to "no new stone" (2026-11-20, #80).
- A loading-screen fact is changed to match our world where the two disagree (Blackrose Prison lies a short walk
  east of the city, not a day's march south) (2026-11-20, #80).
- Drafters take many more captures from many more angles during the work, and of every capture ask whether it
  shows what it was meant to or is a capture fault (the subject out of frame, the camera inside a crown or a
  solid); a place is never judged from one or two views, and an apparent absence is checked before it is reported
  (2026-11-20, #80).
- Lighting is not judged or changed from the studio viewer: the game's lighting is different. A place is not
  called too dark or too bright, and lights are not added or removed, on what the viewer shows; what looks wrong
  in light goes to the owner's in-game check (2026-11-20, #80).
- The studio and its stills draw grass and ground cover as the game does; bare ground in a still is a fault to check
  (2026-12-03).
- Drafters and the lead also judge a place as the player meets it: walks along set routes at head height, a set
  of looks every few steps (ahead, a little down, a little up, left, right, back, diagonals), up the stairs and
  over the bridges, stitched into strips and read; the same inside every room; with capture failures and route
  planning watched for and mended as the work goes (2026-11-20, #80).
- A place may carry its source's local ground shape with it: the ground inside the place's own footprint may be
  reshaped to what the source stood on (Jal-Veesa: the mound under its Hist), as a local land patch blended into our
  ground at the footprint's edge. Nothing outside the footprint changes, no water line moves, and the world's terrain
  is not regenerated (2026-11-21, #80).
- A cliff or steep bank inside a place, for instance down to one of our channels, is not in itself a fault: it is
  allowed where it is made to look good, faced with cliff and rock pieces (Tropical Skyrim's among them); it is a
  fault only where it looks obviously broken, such as a bare wall of stretched ground (2026-11-21, #80).
- A sap pool must read as a pool of liquid, never a flat coloured plane: it is real water (a water surface in a
  hollow with a sap-coloured water type), and if the mod's own sap water looks poor in the game we make our own
  water type from a good vanilla one, recoloured (2026-11-21, #80).
- We build with real shaped meshes, not boxes: every tool that measures, checks, places, seats or avoids a piece
  reasons about its mesh in its real pose (its feet, its surfaces, its eaves, a tree's root collar, a span's end
  lines); a box is only ever a first reject (2026-11-21, #80).
- The measuring and capture tools are audited against known answers and against each other, and made reliable,
  not fixed one accident at a time (2026-11-21, #80).
- One agent at a time owns a place and works through it iteratively (do, look, do more); a place is never split
  between agents working at once, and a brief never offers running short of room as a reason to stop (2026-11-21,
  #80). The agent is a role succeeded when its stored context goes cold (owner, chat, 2026-12-11: "do you have a way
  to tell if an agent has been idle long enough for its cache to have expired? if you can, then in a situation like
  that, you should kill that agent session and start a new one for new work. ... we absolutely cannot have huge
  amounts of context being re-read as raw input tokens by expensive models"; "at the next clean point shut down the
  current agents and start new ones to resume their work? all work should always be easily resumable anyway"): an
  agent with work in hand is continued while its stored context is warm; one idle past the hour the store lasts is
  never woken for new work: the lead lets it end and starts a new agent of the same type for that set of tasks,
  briefed from the ledgers, the handover file and `tooling/agent_idle.py handover <id>` (a Haiku `find` agent may
  pull more from the old transcript); every agent type compacts by itself at 400k and stays the same agent (2026-12-16, below); every agent writes its state into ledgers and files as it
  goes, so a successor loses nothing.
- The owner can see both drafts of a place in the studio, edit either and choose either: a place may hold named
  variant drafts. He can also see the walking mesh in the studio and change it himself (2026-11-21, #80).
- Where two places share a source, part of each one's hand adaptation is making it its own: different parts of
  the source, a different layout or centre, different added buildings, dressing and people's spots, so that no
  two places feel like clones; the drafter looks at the two side by side before handing over (owner, 2026-11-21,
  #80).
- Complete consistency is the standing goal and every agent works by it from the start, never finding out at the
  end: place records (every table), lore (canon and extrapolated; a slight deviation where forced), quests, story,
  people and drafted places all agree. What gives way when two disagree, from kept to changed: the main quest's
  sequence, plot and key events and the lore they rest on (main quest above factions); then what can be delivered
  well with the source place and easy, reliable hand work; then cosmetic detail, which is re-authored to fit what
  is built (a record's "light hide tents" over dark source tents becomes "dark hide tents"). Place-record prose is
  the cheapest to change. The rule is docs/design/consistency.md, named in CLAUDE.md (owner, 2026-11-21, #80).
- A place is not done until it has been walked: a full walk-through with every issue recorded; the issues fixed; only
  the views that showed them recaptured, and again, until none is left; then, only when a fix since the last full walk
  could reach beyond its own views (a structure or ground moved, walks re-routed, walk zones changed), one more full
  walk to see that no fix broke something else, and so on until a full walk is clean, or until an issue has stopped
  moving after several rounds, when it goes to the owner; otherwise each fix's recaptured views, the mesh probe and
  the checks close the loop. Read lean: faults, strips and map first; full size only where doubtful and at doors,
  stairs, bridge ends and quest spots (owner, 2026-11-21, #80).
- Every fact has one home and everything else refers to it or is derived from it: where the checker compares two
  copies of a fact, the better fix is to stop storing one (owner, 2026-11-21).
- A fault passed to the owner is explained in plain English (what is wrong, as a player would see it, and what
  was tried) and says precisely where to look: the place, the thing by its name, where it stands (which house or
  landmark it is beside and on which side), and the capture that shows it, so he can go straight to it in the
  studio (owner, 2026-11-21, #80).
- Files the tools leave uncommitted are the lead's to handle, never the owner's (2026-11-21, #80).
- Before a place is built from its source, the drafter looks at the source as a place and judges it against the
  record: what of it is useful; how much of its ground to bring over, if any (the whole relief, only a
  structure's own platform, or none); and, where too little of it is useful, takes a better source. These are the
  drafter's judgement calls (2026-11-21, #80).
- A source place is adapted to our place's kind: what does not make sense for ours (mines, docks, landings and the
  like, by the place record) is taken out, relabelled to a use that fits, or moved to where it does make sense; adapt,
  relabel, prune, add (2026-11-21, #80; restating 2026-11-20).
- Decided by the lead, for the owner to confirm (2026-11-21, #80): on carried ground a source piece is dropped for
  water only if it would stand in our water with no ground of ours for it; a piece whose own carried ground lies under
  it is kept (the old rule had dropped 22 landing pieces at Jal-Veesa, the Smithy's porch posts among them). The
  hatchery gland at Jal-Veesa gets no sap pool: the hatchery's steam pool is at its foot and there is no open level
  ground.
- Decided by the lead while the owner was away, for him to confirm (2026-11-21, #80): we do not bring a source's pond
  with its ground (a dock that leads somewhere is seated on our ground; what only made sense in water is dropped or
  moved to our real water); a unit's flag that faithfully copies the source's own arrangement is accepted with its
  reason where it reads as built; Jal-Veesa's Hist stands on a rocky rise where no spot at the trunk is open and
  level, so its sap pool is placed by hand at the foot of the rise where the town looks onto it, the tree's lowest
  roots reaching down to it, and does not surround the trunk.
- The lead reflects periodically on the approach to place drafting, whether it is making progress and whether
  another approach would do better, and may change method on his own judgement (2026-11-20, #80).
- A place's layout is planned properly: every structure is seated and sunk by the amount it needs for the place to
  work and look as we want, decided for the layout as a whole; there is no blanket rule of sinking houses until
  their decks are low, nor of keeping the source's heights (2026-11-20, #80).
- Whenever a fault in a draft is fixed, the tools and skills are changed so that kind of fault cannot be handed
  over again (2026-11-20, #80).
- Climb anything big enough, Breath of the Wild style, through FreeClimb (2026-11-01).
- Parry, riposte and backstab are what the owner called souls-like (2026-10-29); the collection is the base, and the
  owner's later changes to it (Rim Parry And Execution, Elden Parry, Precision, the attack queue, the backstep, the
  backstab) stand.
- 2026-11-24 (#94): the rule for references is "no moving parts": nothing the player would expect to move on its own
  (a dangling rope or string, a tassel); a coiled or taut rope is fine. King of the Murkmire is used as planned, no
  message to its author; reconfirm only if we ever publish. Swapping one plant for another across the province is
  allowed and is not a terrain rebuild; the terrain is never redone; be cautious, keep the regions' distinctive ground
  cover, no big overhauls. Obsidian: the Xanmeer weapons for everything they cover, the glass recolours only for gaps.
  The studio's agent actions (grid snap, piece palette, stairs, placing by relation) are for the owner to use in the
  studio as well. Blender work is batched: an agent keeps one session open and works many things in it.
- 2026-11-29 (#108, decided by the lead, for the owner to confirm): a mod whose author forbids its use in mods made
  with AI is never used, since this project is written by AI agents and ships AI-made music. Phitt's Morrowind
  Resources Remapped (the Velothi Resources file, Nexus 107571, by pancake) says at the top of its page "NOT TO BE
  USED IN MODS WHICH MAKE USE OF AI IN ANY CAPACITY.", so it was removed: its dependency row, its 17 Velothi statics
  (towers, walls, a bridge, houses, doors) and its unpacked files. No place used them. Velothi and Dunmer building comes
  instead from Dragonborn's Raven Rock and Tel Mithryn kits (Bethesda's own), Morrowind Hlaalu Architecture, and the
  older Phitt Sheogorad pieces that Black Marsh & Valenwood and Journey to Baan Malur already carry (their pages set
  no such term). Every dependency's page was read for an AI term the same day (tooling/ai_clause.py) and the gate
  now fails on a row without that dated reading. King of the Murkmire asks that addons made from it use no AI; it
  stays in use on the owner's ruling of 2026-11-24 (#94) to use it as planned in the private build and to reconfirm
  with its author only before publishing (no permission from its author is recorded; corrected 2026-11-29, #108).
- 2026-11-29 (#108, city and town music and the soundscape; decided by the lead, for the owner to confirm (#108)):
  there is a town piece only for the 7 regions that have towns, not all 24, because a piece no town plays would never
  be heard. A seat of rule plays hall music and a lodge or inn tavern music, none with the high floaty reed flute
  (2026-12-07). A city or town's music plays in every cell its footprint circle touches, so it can begin up to one
  cell (about 58 metres) before the edge of the town. The soundscape uses the sound records of Skyrim and the mods we
  already load wherever they fit, and new sounds made with Fal only for what they lack: far creature calls and the
  alarm calls. Alarm calls are built from records alone. The animals' call plays from the predator's side, and each
  predator gives it at most once every 40 seconds. If the owner hears no alarm call in game, one setting
  (ANW_AlarmCallScript to 1) switches to a small script that plays the same calls, with no rebuild. Regions whose
  animals include no birds (Aunike Ridge, for example) have no bird layer.

- **2026-11-29, Helstrom as a city (decided by the lead, for the owner to confirm, #108).** The world's road through
  the west districts is Helstrom's main street, as in Skyrim's towns, and it goes on as the Hist Road to the Hist
  Square. The old walks' trunk is the narrower Market Street. The East Causeway brings the three roads that meet
  north-east of the city in over a rope bridge. Each way in is marked by carved totems, Xanmeer banners and a lamp
  post. The main streets and the lanes are painted, because a city whose streets cannot be seen is a plain visible
  fault under the "least ground repainting" ruling. Six houses that stood on the world road's painted bed were moved
  off it to front the road, and eight cave rocks lying on it were taken away. Fourteen houses that shared one copied
  room each now have a home of their own from King of the Murkmire, chosen for who lives there. Nesh-Deeka's house
  keeps the source's room because its quest spots stand in it.

## Writing

- 2026-11-29, decided by the lead, for the owner to confirm (#108): the skill talk-write now writes the general
  dialogue of everyone in a drafted place of the new world, and the place skills send a place to it after its people
  and stock. Each person's brief is made from the place's own records (its people, the place record, its region and
  culture, the quests there), and each fact of the place is given to one person to tell, spread across the people,
  with the others pointing to them.
- No personification (an inanimate thing doing a person's act: "the roll adds months", "the hold heard you"), no
  verbless fragments, no dangling modifiers, nothing opaque to the player; British punctuation; held-back information
  says so; banned constructions live in `dialogue-write/bans.yaml`.
- Speakers and players may be any of the ten races; address and manner vary by player race, faction and rank.
- Quests, places, dialogue, characters and facts are consistent first time, by how they are written.
- Every world, people and quest call cites the lore dossiers (`story/lore/`) or the extrapolation (0032).
- 2026-11-06: reviewers return every finding they need, no cap in any round; the 3NF story database is the single
  source of truth.
- 2026-11-06: owner-facing writing assumes no context: every name explained, full sentences, no shorthand.
- 2026-11-06 (#51): Add Rim Parry And Execution and Elden Parry. GameSir layout like Dark Souls: B dodge and sprint,
  LB block, RB light attack, RT heavy or power attack, LB+RB parry then RB riposte (Rim Parry And Execution), LT
  shouts, the Tween menu on d-pad left or right; RB pressed during a dodge queues the attack for straight after it.
- 2026-11-06 (#51): Precision (Nexus 72347) goes into the stack. On the attack queued after a dodge the owner wrote
  "*make* the dodge mod support it" and "Writing our own skse code absolutely should not be ruled out by our build
  rules, I want to rule that in, make that change now". Our own SKSE plugin is allowed where no mod, record or
  script does the job (CLAUDE.md and PLAN §6 changed the same day).
- 2026-11-06 (#50): every quest uses named Skyrim skills (One-Handed, Two-Handed, Archery, Block, Destruction,
  Alteration, Illusion, Conjuration, Restoration, Alchemy, Sneak, Lockpicking, Pickpocket, Speech), and names which.
  Any build can finish every main quest: a puzzle is essential by default, and a second way on a different skill is
  needed only at a step that itself needs a skill (as he restated it on 2026-12-29). Faction quests are tied to the faction's own skills ("for consistency and immersion").
- 2026-11-06 (#53): Explicit permission to override the safety check to install the attack-queue plugin. Swimming and
  climbing are not skills: they do not count as skills in quest writing.
- 2026-11-07 (walk feedback): never disable, rewrite or toggle the build VM's CloudWatch idle-stop alarm (the owner's
  `idle-stop-build-machine`: CPU at or under 3% for 6 periods of 5 minutes); the machine stays awake only while it is
  genuinely busy (a real job or lane working) or while the owner has a studio tab open (the studio's own heartbeat),
  and no timer job is run just to hold it awake (2026-11-21). The g4dn on-demand machine is the play machine from now
  on; retire the g6 spot and every snapshot, image and volume no longer needed. Every person of our places must be
  talkable, except people the records make always hostile, who get no lines (2026-12-07): a light backstory grounded
  in their place, profession and spot, their own set of topics (some shared) that are all true in the world (places
  and how to get there, nearby danger, rumours that lead to quests, loot spots, local ingredients, and more), written
  with the dialogue writer. Enemies and the player must stagger when hit: use the stack's poise mod if it has one,
  else add Nexus SSE mods 74032 and 72653 with all their requirements. Standing still, a dodge tap is a backstep (hop
  back), not a backward roll. An attack pressed during a roll fires when the roll ends.
- 2026-11-07: the g4dn's $0.80 an hour is fine: play is about 20 hours a month at most, not 50; the play machine
  must stop itself when the owner is not playing (its 15-minute idle stop stays on).
- 2026-11-08 (walk-2 feedback, tmp/walk-2-feedback.md): TrueHUD's new-game defaults are the mod's own except display
  criteria "dynamic" for all three player bars, hide vanilla bars on, bar width 150 (minimum 50, maximum 500), scale
  bars on, player widget anchor X 0.045 and Y 0.105. The player's health does not regenerate; magicka and stamina do.
  The compass bar starts off, with Simple Compass Hud Widget's dial and an MCM switch (2026-12-06). A weapon drawn
  runs at the normal run speed, not a fast walk. Elden Parry's window is widened again (hard, not impossible, over the
  stream). Magistrate's Levitate (Nexus SSE 24695) goes into the stack and its Levitate spell into the starting Magic
  menu. Talk: each person needs their own personality and their own knowledge, written into the speaker brief so the
  dialogue writer flavours their lines.
- 2026-11-08 (after walk-2 fixes): Backstab must actually work, not be explained. A lore fact said by two or three
  people is fine. The "New Order" soldiers' lines must be consistent with our lore, as everything must.

- 2026-11-08 (walk-3 feedback, tmp/walk-3-feedback.md; ticks in docs/owner-walk-checks.md, e570c531): passed: no
  health regen, drawn-weapon run, Levitate, the parry window, block checks A to D. TrueHUD: start from the Player
  Widget's "Combined" preset, then apply the owner's tweaks (Dynamic for the three bars, hide vanilla bars, width 150,
  min 50, max 500, scale bars, anchor X 0.045, Y 0.105). "Block Test, the end" shows "completed" but is missing from
  the journal's completed list (Block Test is there; Stats count 2). Directions are Morrowind's: a route by real
  landmarks taken from the world (follow the shore, swim to the island, take the path north, on your left a ...),
  varied by person and context; no paces anywhere, and a compass point only as a broad brushstroke, alone only for
  something close (2026-12-06). Address words are said only in greetings (2026-12-11, below). The backstab is Dark Souls': stand behind someone, locked on or not,
  and a normal attack does Rim Parry's backstab and execution. Our own music plays, and the main menu plays the Black
  Marsh Overture (2026-12-02). Walk checks: ticked checks stay where they are as the record; add the fewest checks
  that prove the change; the owner reports problems in the session.
- 2026-11-08 (new worldspace, nw-01, in session): Project Tamriel's Black Marsh map, its regions map and the
  Hammerfell/High Rock key are public domain and are kept in the repo (newworld/sources/maps/), since they are the
  base the world is built from.
- 2026-11-08 (walk-4 feedback, tmp/walk-4-feedback.md, in session): The standing backstep becomes Skyrim's own vanilla
  backstep, not the truncated Dynamic Dodge clip. TrueHUD's Combined preset did not reach the game: apply it. The
  backstab gave the stagger but not the execution or its damage: make the execution play.
- 2026-11-08 (nw-02, in session): the old pipeline never fully fixed hard texture edges (it did fix the bare pebble
  swathes), so the new world's texturing proves edges gone by measurement and by looking at close crops. Water
  classification faults: closed little bodies classed as stream must be swamp, marsh or pond; a closed larger body is
  one congruent marsh, not part marsh and part stream; river stretches are never blackwater swamp. Fixed at the
  method's root and checked by a visual loop over the map in chunks until it reads sensibly.
- 2026-11-08 (nw-02, in session): King of the Murkmire, Tropical Skyrim, Depths of Skyrim and the other world-asset
  mods are asset dependencies of the new world's plugin, not active plugins: their meshes and textures are laid,
  their plugins stay off, and ArgoniaNewWorld.esm carries its own copies of the base records it uses (never mastering
  them).
- 2026-11-09 (new-world feedback, tmp/new-world-feedback-2026-11-09.md, in session): every place promises only what
  Skyrim's own systems can deliver (a "strong current" is not something the game does), and every place gets a field
  for what it gives the player: hard gameplay, not local colour, drawn from the full range Skyrim's places give (fast
  travel, traders and specialist traders, smithing, crafting, cooking, enchanting, alchemy, spells, trainers, combat
  always paired with a reward in proportion to its difficulty, shrine blessings, rare ingredients and materials,
  treasure and so on; quests and factions left out for now). A place can give several kinds, and several of each. No
  purely invented place: every AGENT_INVENTED place is re-derived from the lore by logical extrapolation (neighbouring
  provinces may be drawn on, e.g. wrecks from Morrowind, Cyrodiil, Elsweyr or Valenwood, with a reason), and all
  extrapolation is one consistent story and timeline. Ledgers, rolls, tallies and the like are cut to a few, in
  vocabulary Black Marsh's own lore uses; all place data is reviewed and edited. Water: flow follows each channel's
  curved course downstream toward the sea (even where it ends in a still body); a channel with no continuous water
  surface to the sea cannot be a stream or river and is a still kind. The terrain honours each place's terrain needs
  (islets for places in lakes). Six mods are asset and source-place dependencies only (never active plugins), for
  Dunmer, shanty and Ashlander places in the new world: Dunmer Settlements of Solstheim (Nexus 33751), Dawn of Grey
  Quarter expansion overhaul (71162), Project AHO (15996), Nexus 180133 (a Dunmer village), Ashlander camp New Zainab
  (14229), and Journey to Baan Mular and Morrowind (114518). Updating skills from feedback gets one consistent system,
  written into CLAUDE.md. On the desktop keyboard, dodge and sprint move from Alt to Space, and jump moves to Shift.
- 2026-11-09 (in session): the atlas's water layer may look blobby, but in the game all water is one continuous
  connected surface at one level, and the seams between water areas, kinds and colours are smooth and gradual, never
  hard edges or gaps (a cell's water type changes only through a blend of neighbouring types, measured off game).
- 2026-11-09 (in session): on ledgers, tallies and the like it is the theme as well as the word: Black Marsh is not
  a bureaucratic place, and the player's play should not revolve round ledgers and documents. Concepts built on
  records, registers, counts and papers are reworked into Argonian life (the Hist, eggs, trade by water, raiding,
  ruins, beasts, kin, memory carried in speech and carving), keeping a few where a document is natural (an outsider's
  papers). The rework stays faithful to canon and to the one extrapolation spine, history and faith above all: a fact other places rely on is kept and only the way it is carried changes.
- 2026-11-09 (in session, the nw-03 interview): the place builder and the studio. **Built for every place.** The
  tooling is built from the ground up for any place seeded on any source place. **Real ground and plants.** The draft
  and the studio use the real current in-game world: heights, water level, trees, plants, ground cover and scatter are
  read from the built game file, checked identical to the deployed one. The draft seats every placed thing correctly
  in or on the terrain. The agent clears vegetation as appropriate while drafting; the owner can clear more and
  un-clear in the studio. The owner's terrain edits finalise into the land records that are then deployed. **Extent.**
  The layout is adapted to fit our terrain wherever possible; a land patch is the last resort. Our record's radius is
  corrected to what was built. **People.** Every service person our place record promises, working, with a bed and a
  routine; guards and a crime faction; residents counted from the measured counts of Skyrim's places of that kind;
  each of the nine houses its own interior. **Hosting.** The studio is drawn in the tablet's browser and served from
  the build machine behind the owner's Cloudflare login; the machine stays awake while a studio tab is open.
  **Interiors.** Open in the studio from the first night with the same tools; routines run unbroken from street to
  room. **Finalise.** One tap runs record, build, learn and report unattended. Lessons from fault edits land in the
  skill as their own revertible commit; taste edits never become rules. **The phase file.** The owner's wording in a
  phase plan is preserved; agents add below it, never rewrite it.
- 2026-11-10 (in session): the commit guard. When `tooling/lane_commit.sh` refuses a commit as undoing recent work
  and the change is deliberate (a redraft's own output, files of a room the drafter dropped, the owner's finalised
  edits), the agent uses `LANE_ALLOW_REVERT=1` or commits the deletion itself; the owner is not asked to run it.
- 2026-11-10 (in session): the studio and the review. No "worth a look" list goes to him: a fault is fixed (below the 90 per cent bar it stays in the work log). No timing or
  frame-rate measurements on the build machine. Nothing already proven is tested again, and a test that is itself
  wrong or tests nothing the owner needs is fixed or removed, not satisfied. Code review runs as lanes, and the lead
  keeps the skills current with what the review finds. A session with a goal never idles waiting on the owner.
- 2026-11-10 (in session, later): lanes and models. The lead plans and orchestrates; work goes to lanes and subagents.
  Model and effort are read only from the agents' frontmatter (`.claude/agents/`) (owner, chat 2026-12-07). No subagent runs above medium effort; the quest reviewer runs at medium and the deliver agent at low (owner, chat, 2026-12-11: "Quest reviewer agent: change to medium effort. No subagent should have higher than medium effort. Change deliver effort level to low.").
- 2026-11-10 (in session, later): the studio draws exactly what will be in the game. People's routes are found on the
  built place's own walking mesh; streets, patrols and door arrivals lie on the built walkable network; nothing the
  game does not draw (editor markers, effect shells) is drawn; everything placed shows at any zoom; the owner leaves
  notes for the agent in the studio, about the place or about selected things; the Atlas opens inside the studio from
  the built page, its place map being the studio's own code copied in each time the Atlas is rebuilt (2026-11-29).
- 2026-11-10 (in session, later): stocking is part of nw-03 (building Helstrom "in its entirety"), as its own
  skill `place-stock`. Set dressing is kept where it fits our place, and what does not fit goes (owner, 2026-12-11: "Just because something comes with the source doesn't mean we have to keep it"); a trader's wares on show are their own goods; anything more significant is authored on purpose
  from who owns it, what and where the container is, and the place's record; no random loot, nothing levelled.
  Value, level and strength are derived on one fixed scale (danger of the ground, the place's facts, the owner,
  security, effort, provenance; cities are safe ground with costly things hard to steal). Every promise of the
  place record is delivered, or the record is edited case by case with a reason, never as a way out. Contents are
  editable in the studio, optionally. The full text is in the nw-03 phase file.
- 2026-11-10 (in session, evening): the owner's own text ranks above agent text. A note or reason the owner writes in
  the studio is stored at an owner statement tier above anything an agent wrote, and an agent's later pass never
  overwrites it. World facts of people, economy and stock live in the database in third normal form from the start,
  populated more fully later (nw-05). The skills are brought up to date with every outstanding improvement.
- 2026-11-10 (in session, evening): travel. The map never offers fast travel (owner, #128, 2026-12-15: "I don't want
  it to come up as an option in the first place"), and places promise only the travel network. The place records' fast-travel promises are
  rewritten as promises about the travel network (boat, coach, rootworm), authored sensibly place by place, and
  delivered by the place build as a service.
- 2026-11-10 (in session, evening): Helstrom's stock and record. (1) A city has no hostile occupants unless it has
  dungeon-like interiors (a dangerous cellar, a sewer); no extra place, such as a whole village, sits inside a city's
  own extent. (2) The smith carries and sells Argonian sword and armour: Helstrom is the capital city and has good
  things.
- 2026-11-10 (walk 5, `tmp/walk-5-feedback-2026-11-10.md`): too many people early on repeat each other: the dialogue
  writer skill must be context aware, so that several conversations in one space are written first time without
  repeating each other, the opening act's flow above all.
- 2026-11-10 (in session, evening): the studio. A day and night view that approximates the game's lighting in
  both states, without shadows, so the owner can judge whether a place is lit enough and add or remove lights and
  see the effect. Notes are part of editing: the owner changes one thing or several and leaves one note for the
  agent about them, smoothly, without a separate step.
- 2026-11-10 (in session, night): redrafts. A whole place is never redrafted to change one part of it: what needs
  changing is changed and the rest is kept, and a whole redraft only when a narrow change truly cannot be correct. The
  rule stands for all future work, and the owner's edits made in the studio are applied the same way: only what the
  edit touches changes, and no later draft step regenerates over a place the owner has edited. The rule is a line in
  CLAUDE.md.
- 2026-11-10 (issue #60, the owner's reply): A, the fights removed from small settlements are restored as encounters
  at the measured minimum distance from the place (hostiles are never in or right beside a friendly place,
  2026-11-30). B, a friendly place's goods are capped by its wealth as well as by the land round it. C, Helstrom stays
  in wealth band 4. D, the studio needs no shadows; in the game no spot of a room has more lights reaching it than in
  any Skyrim room: four that cast shadows, six in all (2026-11-29). E, Nordic pieces: the Nordic rule under The game.
  F, the travel network stands as built, and every route is a two-way pair with an operator at each end (2026-12-07).
- 2026-11-10 (in session, night): law. A native Argonian place has no jail (the lore: the Owing, no cell). The
  Owing is the playable sentence: the game's jail mechanism re-dressed as days of work, no cell. Capital
  punishment is part of native law: a person who resists arrest is fought to the death by the guards. The studio
  shows a kept invisible wall as a faint box when selecting, as it shows lights.
- 2026-11-11 (in session, morning): the LOD is built for our worldspace only (Argonia), never for any other world in
  the load order. Each LOD run is checked for it: xLODGen's world list, DynDOLOD's preset and the folders and logs
  each tool writes.
- 2026-11-11 (in session, morning, before leaving the session unattended): (1) Far-off shapes (LOD models) for the
  placed things that have none and are too heavy to draw far off as they are (fallen logs, stumps, boulders): "how
  simple would it be to just make these too, in whatever is the most Skyrim native way that you can do? ... If there's
  a known simple and reliable way then just do it please." So a lighter far-off model derived from a placed model is
  allowed where a known, simple and reliable way exists (the lead's reading: this is a derived build output like the
  rest of the LOD, generated on the machines and never committed). (2)
  Parallelism wherever sensible: an agent on every known item unless a stated dependency or a measured resource limit
  stops it, with no fixed counts (2026-12-05, 2026-12-07). (3) Everything rerunnable must be right first time: clean
  recipe skills are written and maintained for whatever of this work agents will need again (the object and tree LOD
  is built once, at the very end, 2026-12-05). (4) Long jobs run once: every check that can be made before a long job
  is made before it, and what it finds is fixed and checked again first; checks are not a formality. (5) Break bad
  patterns and going round in circles when found.
- 2026-11-11 (in session): tidying is automatic. The build machine's disk and the bucket are cleared of what is
  no longer needed periodically and whenever appropriate, in every session, without the owner asking; no worktree
  is left abandoned or orphaned when its lane has ended.
- 2026-11-11 (in session): reviews are weighed by what the player would notice. A review ranks each fault by its
  effect in game; a fault that breaks the game or is plainly noticeable is fixed; a tiny fault, or one that would
  not really be noticed in game, is not worth hours of fixing and rebuilding (fix it only where the fix is cheap
  and needs no long job; otherwise note it in one line and move on). And for any long-running tool or job there
  is always a fast way to find faults and test fixes (for the LOD, a small world first): it is built before the
  long job is relied on.
- 2026-11-11 (in session, evening): the owner edits placed plants and rocks one at a time. "I will also want to be
  able to edit plants without having to regenerate/re-place all of them (e.g. if I remove a tree or move a rock in the
  studio it would be madness to re-place everything else)." An owner's edit of a placed thing in the world (remove,
  move, add) is its own record applied over the placement; it never re-places anything else, and a rebuild after it
  redoes only what that thing touches, which since 2026-12-06 is only the cells a row of
  newworld/sources/flora_patches.jsonl names (the `place` stage never runs again unless he asks).
- 2026-11-12 (in session, nw-03b): hostile NPC bands are "widely varied (in a lore consistent way) in terms of
  appearance and gear", gear quality and value by danger band and by who they are (the owner's edit of the phase
  file).
- 2026-11-12 (in session, nw-04 calls, issue #64): Skyrim's Nordic towns are accepted as layout sources ("they get
  adapted to our land anyway"); more mods are sourced and mined for ruins and "any other bad gaps as well (e.g. the
  villages that got mapped to shrines)". Sourcing mods is the lane's own job: "I do not want to be just presented with
  a list of mods to download at the end"; a gap is reported only after a proper search ("Improve your search
  ability"). Every kind whose allocated sources are of another kind or culture, or score low, gets more sources, first
  by mining what we hold more finely, then by new mods taken as layout sources and asset dependencies the player
  downloads (never redistributed).
- 2026-11-12 (in session, regional distinctiveness): after the walk of the new world the regions "still don't feel
  that different to each other". The owner asked for all of the lead's levers (sound, music, a wider air, water look,
  ground-cover colour, small signature things, creatures), planned in nw-03b's "Regional distinctiveness" section and
  delivered. Music: our own, made with Fal in the style of our existing soundtrack (2026-11-17), consistent as one
  soundtrack yet distinct.
- 2026-11-12 (in session, music, issue #65): Morrowind's compositions are not recreated. The soundtrack is original,
  to the roles Morrowind's tracks have, with a music system of one named slot per role and a drop-in folder, so any
  file the owner makes himself replaces a piece without a code change; the music is made with Fal in the style of our
  existing soundtrack (2026-11-17).
- 2026-11-12 (in session, creature mods of lanes C and D3): "I have checked and we have permission to use them in
  this way if we don't ship their assets directly and we make their mods dependencies for ours." Recorded on each of
  the eighteen creature mods' rows in mods/sourcing-register.json (`permission`, `permission_condition`). Before
  release the creature mods' plugins become real masters of our world file rather than record copies (owed in
  docs/archive/5-scale.md).
- 2026-11-12 (in session, nw-03b music and lanterns): the death sting is ours and approved; the level-up sting is
  recut from the owner's own Overture. Wild Hist lanterns stay only near places ("they are presumably placed there by
  people"): within 2 cells of a place in Murkwood, as built.
- 2026-11-12 (evening, nw-03b music): the discovery sting is ours (slot sting-discovery, recut to its first 4 s with a
  fade ending near 7 s): our override of the four discovery music types is restored. The level-up follows Skyrim's two
  parts: the UI sound UILevelUp plays our 8 s sting (sting-levelup), the level-up music type a 19 s cut of the
  Overture (music-levelup).
- 2026-11-12 (walk 6, the quests; tmp/walk-6-quests-feedback.md): the opening and the start of the main quest were "a
  complete mess". "Let's have nothing more complicated than Morrowind-level scripting for all of our quests, and do
  much less world-editing for each quest." The barge is kept; the player starts locked in its hold, is named by Okeeh,
  and Dralin speaks first on the landing (2026-11-16, 2026-12-06). Quest markers on the map and in game for objectives
  and things to pick up or use. "Anyone in our game can die" (who gets the message is ruled next). An off-game paper
  playtest played by a fresh agent, on the game's own built version, part of authoring, never a gate, tests only the
  information the player is given (2026-11-17, 2026-12-05). Issue #68.
- 2026-11-12 (in session, walk 6, anyone can die): "only people who are essential for *major* quests get our version
  of the 'thread of prophecy' message if they die. Main quest and factions, not just any old minor side quest. If
  you kill someone necessary for a minor side quest it should just close the quest as failed or something with a
  journal update." The message shows for a person the main quest or a faction's quest line cannot go on without;
  a minor side quest whose person dies ends as failed with a journal entry and no message.
- 2026-11-12 (in session, the new world's first pass of fitting quests, nw-05): "I don't want the quests and story
  to feel like they're patched or shoehorned into that world, I want them to feel really naturally and deeply
  integrated with it, whilst keeping the overall factions and spirit of the original. You have creative license to
  rewrite and reauthor, I want it to flow like a really nicely written exciting story throughout that any elder
  scrolls fan would fall in love with and have a lot of fun playing through. (The 'using in game skills' for every
  quest is really key to the fun as well btw)". For nw-05: the factions and the spirit are kept; everything else
  may be rewritten so the story grows out of the new world's places, people and regions; every quest is played
  with the game's own skills.
- 2026-11-12 (in session, who writes the story, nw-05): "The overall story for the main quest and each major faction
  should be written by Fable by the way, it's comfortably the best writer. It should be aware of our various quest
  rules though and Morrowind level scripting so it doesn't write an overall story that is undeliverable. The art
  really is in achieving what Morrowind achieved: beautiful storytelling, deep world building, compelling narrative
  lines, moral ambiguity, genuinely interesting conflict (of various kinds) all within the constraints of minimal
  scripting". The main quest's and each major faction's overall story is written by the lead, on Fable,
  itself, never by a subagent on Fable (2026-12-23), with the quest rules and the Morrowind-level ceiling in its brief;
  delivery lanes build quests from that story; each agent's model lives in `.claude/agents/` frontmatter.
- 2026-11-12 (in session, walk 6, the skills learn from the paper players): "the feedback from these agent players
  should be used to improve the skills as we go along (obeying the other rules about always having them simply as
  clean recipes for how to deliver high quality output). Especially after agent players give good feedback on
  something that was previously poor, that shows we figured something out and properly fixed it. With the quest
  skill toolkit, you can create new skills if you think sensible (e.g. having different types of quest skills more
  specifically tailored to different types of task), and/or restructure the whole set of skills however you see
  fit (I'm imagining a sort of skill graph making up an overall system for creating our high quality quest system
  or something)". A paper player's finding that a fix then clears (a later player is no longer confused or bored
  there) is generalised into the recipe that produced the fault, as owner-verified fixes are; the lead may add,
  split and restructure the quest skills into one connected set.
- 2026-11-12 (in session, nw-05, a reader loop for the story itself): the owner proposed "something like the 'agent
  player' loop" for the story and factions rewrite: "You author an overall story, then you take a fresh agent through
  it chapter by chapter or quest by quest without it knowing the context or what the ending will be, and it does the
  same sorts of things ... thinking aloud and giving its feedback. You use that feedback to improve your story, and
  loop until you decide you've reached the Morrowind level quality bar. For the main quest and each of the factions."
  Adopted by the lead for nw-05 (the owner asked "what do you think?"; no objection is recorded yet): the story is
  told to fresh readers one quest at a time as a player would meet it; at each step they say what they think is going
  on and what they expect (since 2026-11-17 paper readers test only whether the player gets the information needed at
  each stage, with no personas and no opinion or taste checks); fresh readers every round; a separate reader checks
  each chapter can be built at the ceiling; readers are evidence, not votes; it stops when a round can retell it and
  raises nothing new the author agrees with.
- 2026-11-12 (in session, review loops must not go in circles): "with your overlapping checks (e.g. the separate
  deliverability check) ... you must not create circular issues - e.g. the player readers giving some feedback that
  leads to a change that the deliverability reader then says is undeliverable that leads to a change that then the
  player reader doesn't like... I think you need to get the feedback from all of them and make coherent sets of
  changes that resolve everything together and leaves the output in a state that resolved all of their issues without
  creating any new ones." Every round gathers all readers' findings first (players and the deliverability reader), the
  author makes one set of changes that answers them together inside the ceiling, and the next round checks that set
  whole.
- 2026-11-12 (in session, nw-05, the story rewrite's vibe): "remember our golden rule about the vibe of Argonia, about
  minimising bureaucracy, and avoiding 'tallies' and 'rolls' and ledgers and paperwork and bureaucracy and process
  generally. Lean towards activity and action (of various kinds, I don't just mean combat, use your imagination and
  anchor on the variety of in game skills) over processes and procedures and records. And remember about different
  builds being able to complete main; factions have their own build leanings". For the rewrite: each quest turns on
  something the player does with a skill (records and paperwork are rare, as the next entry says); the main quest can
  be finished by any build (each main quest offers ways through for different skills); each faction's line leans on
  that faction's own skills.
- 2026-11-13 (in session, the vibe ruling softened): "Doesn't have to be absolutely *no* records or ledgers or
  whatever, should just be at most a very small amount across the board. Might be some particular people or
  factions or contexts where it's appropriate. Use your judgment". Records, rolls and paperwork are rare, kept for
  the people, factions and places they truly belong to; the lead judges case by case.
- 2026-11-13 (in session, factions must be exciting): "The chainbreakers main thing being about buying people out
  sounds kind of boring by itself ... that's basically just chores. 'Chainbreakers' sounds like an exciting faction.
  Make them exciting. I'm not saying you have to get rid of the concept of buying people out entirely, but the
  quests themselves need some drama to them - do you have to pickpocket somebody to get a key to break into their
  house to change something on a record about owed months, for example. Use your imagination, make them fun. Same
  goes for all the factions. They should be fun and intriguing and exciting and have drama and tension, all of
  their own". Every faction's line has drama, tension and intrigue of its own kind; a faction's premise (buying
  people out) may stay as background, but each quest is something daring the player does.
- 2026-11-13 (in session, lines true of the built world): "quests and dialogue must be consistent with the actual
  world and the context in which they are spoken. There's no point someone talking about tides when our province
  has none. We can't have someone saying 'there's a spear in the grass next to us' at a time of day when they are in
  a different part of their routine and they're not next to the spear (so the dialogue should instead say the
  spear's location relative to things that don't move). We can't have people talking about a house that's on fire
  if there's no house on fire; we can't have people talking about 'hatching sheds' if there is no building that
  clearly reads as a hatching shed; or talking about how their job is lifting crates if they don't actually do any
  crate lifting ... The actual game world and built places and dialogue and quests all need to be completely
  consistent with each other. This is super important". Every line, journal entry and record is true of what is
  built: what exists and reads as what it is called, where things are relative to things that do not move, what
  the world's systems do (no tides), and what the speaker is actually seen to do. It is built into the skills and
  checked, and kept to.
- 2026-11-13 (in session, truth of the world built into how quests are made): "behind quests I never play needs to be
  the thing about quests and dialogue consistent with the real game world. Not just as a check but somehow built into
  how quests are created in the first place. ". The method (quest-system): a story names places by what the world's
  data says they are and lists anything physical it needs as a need of that place; the place's record carries the
  needs as promises and the place is built to them; a quest's record and its words are written only on a built place,
  from measured spots and the speaker's surroundings sheet; the truth reader is the last check, not the method.
- 2026-11-13 (in session, what the player can know): "agents will be like 'ok we'll use this house for the hatching
  shed that the quest needs', but then to the player there's no way to know it's supposed to be a hatching shed, it
  just looks like a house ... the agent doesn't think about what the player will know or how they'll know. That
  creates major issues". Whether a place or thing is what a quest calls it is judged only from the player's side:
  its look, the names the game shows on doors, rooms, markers and things, what stands there, what a person has told
  them. Every promised place and thing carries how the player will know it, and that is tested by a fresh reader
  given only what the player would see.
- 2026-11-13 (in session, nw-05): (a) the story hooks in each place's data: "I hadn't checked whether [they] were any
  good or not. They were kind of rough I think and not based on that much. You can and should review and change them
  wherever you think it's a good idea to, in order to make our story better." The hooks are raw material, not canon: a
  writer may take, change or drop one, and the place's notes are then brought into line with the story. (b) On the
  deliverability reader finding none of Act I's outlines buildable: "if it's easy for a reader to tell this, it should
  be easy for the writer to know it as well, and therefore to write buildable output in the first place. Make it so.
  Agents follow instructions, its instructions should clearly say how to design something buildable." The story-line
  skill tells the writer how to design a buildable quest and gives a mechanical check to run before any reader sees
  it; a reader finding an outline unbuildable is then a fault in the skill, fixed there.
- 2026-11-13 (in session, the place studio and the story): "stuff about the story may affect decisions I make about
  whether and how to edit places. It must always be mindful of the fact that I won't have the story in my head or know
  who people are etc, generally won't have much context for any of it." The studio shows, for any place, what the
  stories need of it in plain words that assume no knowledge of the story, who each person is to a player, and a
  warning (never a block) when an edit touches something a quest needs; the owner's edit stands and the story is
  changed to fit the place. The panel is generated from the story sources each time it is opened, never hand-written
  (2026-11-13).
- 2026-11-13 (in session, what a choice or ending means in play): "what matters here is what the different endings
  mean for the player. Beyond just description and text I mean. Like, what are the actual gameplay impacts? In terms
  of powers, rewards, abilities, unlocking fun stuff, etc. there must be some more we can research online about how
  to make this shape of thing good. Do that and think all of this through and bake it in wherever multiple
  outcomes/choices are concerned (again, aiming to instruct writers & builders to get it right first time
  primarily)". Every choice and every ending says what it gives and costs the player in play (a power, a thing, a
  service or place opened or closed, standing), researched and written into the skills as instructions, with the
  tools able to build it.
- 2026-11-13 (in session): (a) what a quest can give the player is audited widely: "What else did Morrowind do? What
  other types of in game impact could quests have? We should have the same, plus any other equally simple ideas you
  can come up with. You are very welcome to make engine changes or whatever you need." And: "'Standing' by itself
  doesn't sound like very much ... 'standing' is only as useful as what it unlocks/enables": standing is never an
  outcome alone; it is named with what it opens or closes.
- 2026-11-13 (in session, the studio): (a) "Opening the studio - make it start the build machine, like how opening the
  play stream starts the play machine." (b) Notes: those attached to changes travel with the save and are read when
  the owner finalises; submitted notes are actioned at once over his open autosaved session (2026-11-23). (c) Rewards:
  items and gold are the simplest and stand first; also "crafting recipes, potions recipes, perhaps some other fun
  stuff from Morrowind"; spell crafting is dropped (2026-12-02; he can reverse it with `spell crafting: keep it`).
- 2026-11-13 (in session, closing nw-05): "Try using sonnet 5.5 medium [for the player agents] so they're faster and
  cheaper": paper readers are Sonnet at medium effort (which Sonnet: 2026-12-23).
- 2026-11-13 (in session): "Don't make 'choices divide the readers' a hard bar". Whether paper readers split on a
  choice is weighed, never required: each option must have an honest case and something of its own to give in play,
  and then the choice stands however the readers chose.
- 2026-11-13 (story explorer notes on the main plot, read from his drafts): (a) the main quest's plot is overhauled to
  his outline: freed from an Owing gang by the Toh-Reel-Ka, which hauls ties-less outsiders out of gangs as disposable
  spies; sick Hist trees; the Unbound draining sap; a long treasure hunt "like the film National Treasure" for the Eye
  of Argonia; the Toh-Reel-Ka's dream cellars as the twist; three endings (take, use, give) with play effects. (b)
  Everything in a story must be known to be deliverable, chosen while writing from the known set. (c) "Talker" is not
  a build; builds are melee, ranged, stealth and magic in their mixes, stealth always paired. (d) Every story and
  quest passes through the text rules; paragraphs a few sentences at most. (e) Something early "sells" why the trees
  matter. (f) Riddle side quests with no marker until found, their rewards made for the final fight. (g) Faction ranks
  with proportionate rewards. (h) A power explained once at the right point needs no "each says why". (i) He leans to
  fewer factions. (j) Endings as visions with end music, trees shown dying and villages abandoned; post-game hard
  dungeons with a mark of achievement. Recorded in owner-bar the same day.
- 2026-11-13 (#71, the main plot's six ceiling calls): "Approved on all 6." The six are: one staged ending scene (fade
  to black, music, the trees shown changing) for the endings' visions; the final choice on a message box;
  Cuts-the-Old-Knot called and sent away by a power as the Give ending's reward; a stage that kills one named person
  (the Eye in the Use ending); riddle side quests with no marker until found; sick Hist bark darkened by the recolour
  tool. Each is a new block proven once before its first use. All but the staged ending scene are open to any quest
  (2026-11-16); the staged ending scene is for the main quest's ending visions only: "The ending visions: a fade to
  black, music and effects on the trees at the endings. Yes means the ceiling is raised to allow one staged ending
  scene." The cutscenes he asked for at the endings are that staged scene; there is no film block. On the ally: "are
  you talking about the antagonist in the finale? They wouldn't have been "summoned" at that point, they would already
  be there when you arrive, like I said": in the finale Cuts-the-Old-Knot is already there when the player arrives,
  never summoned, and nobody follows the player through the door.
- 2026-11-16 (story explorer batch of 77 notes; 21 were his earlier drafts, answered on 2026-11-13; 56 new). His
  two long notes are kept word for word in
  [nw-05c](phases/nw-05c-factions-overhaul.md). **The main plot:** (a) the player starts locked
  in the barge's hold with the gang, new and on the way to the camp; someone in the hold asks their name and
  profession ("Morrowind style, choose from classes or a custom set of preferred skills ... choices alter your
  starting base skills"); then the door unlocks. (b) The strongbox is a side quest: it holds what the friend in
  high places said the player should have; the player starts with a lockpick or two; lock and pocket are easy
  enough for level one. (c) The mystery is subtler than cut roots: the trees shrivel and stop giving sap; the
  Unbound drain too much and seal the tree with a paralysis poison of their own recipe, to starve the Toh-Reel-Ka's
  dreamers; the player finds the poison by clues and is left asking why she seals trees when she could kill them;
  the recipe is a reward. Every "cutting" and "cutter" goes. (d) The handler does not want the Eye for the Toh-Reel-Ka:
  it must stay locked and guarded where it is. A Toh-Reel-Ka officer was the enemy's captor and lies about her. (e) The
  Collector stays in the hunt and out of the ending. (f) Quest places must fit the danger band of their point in
  the line (Nenria is D4), and this goes into the skills. (g) Stories are written from how each place is built (its kits,
  or the source place the owner allows).
  (h) Blackrose's branches are worked through as he set out (stopped at the gate: pay, persuade or duel to a
  yield). (i) Divers tell the way; nobody is followed. (j) The final guardian is the hydra of Nexus mod 63082,
  with custom boss music. (k) Side quest rewards include attacking scrolls and spell tomes. (l) Taking the Eye is
  what cuts the Root; about 30% of the province's trees die; the Use ending turns the Unbound's friends on the
  player; the visions are cutscenes made in a later phase, with the cellars and the Toh-Reel-Ka's rage as text. (m) Quest
  1 is "No Name on the Work Roll". **The explorer:** the note bar clear of Chrome's popup; "The story"; the app's
  own text to the writing rules; faction pages cut down, what the faction is at the top, acts and one paragraph a
  quest. **The atlas:** each place's source place, in prose, with how it is adapted and what it needs; place
  records reviewed for what can be delivered (Bell Station's lowered bells; a platform that the map shows on an
  island). **The factions:** overhauled completely to his list (the Chainbreakers, the detectives, a thieves'
  guild (now the Eelskins), the Shadowscales, the pirates, an Argonian magic and alchemy order with a Jel
  name, Dunmer necromancers at Thorn, Imperial merchants at Gideon; the Toh-Reel-Ka and the Unbound of the main
  quest; a Dunmer house of Owing-profiteers that cannot be joined), with as many quests as Morrowind's and
  Skyrim's guilds, his earlier faction rulings found and used, the lessons of the main quest's overhaul put into
  the skills first, the old faction stories and quests deleted, the plots written first with no reader or player
  loops. Every faction's line climbs an objective ladder of difficulty with
  hand-made rewards in proportion. Recorded in owner-bar the same day.
- 2026-11-16, reward gear: "Yes to the Reed rank armour. Find unique interesting reward items for the other factions too if you can. I am happy to auto approve. You decide for me." Stormhold Warrior Armor (Nexus 96559) is the Toh-Reel-Ka's rank armour; six more asset-only reward mods were chosen and added as rows and credits without asking (each row also needs the dated reading of its page for an AI-use term, 2026-11-29); the table is story/design/quests/reward-gear.md.
- 2026-11-16, tests: "Are there any tests that aren't necessary? Either unnecessary for this work specifically (in which case skip them for this work), or unnecessary in general and leftover from some legacy thing, in which case we can delete them?" and "can you make it so future work only runs the tests it needs, automatically, without me having to remember to ask". `make land` (also `make check`) is the lane check, under two minutes, and runs only the checks a change reaches; `make check-all WHY=deploy|phase-close` runs everything, once before a deploy and at a phase's close, never for a landing (2026-12-04, 2026-12-05). No test was found guarding dead code, so none was deleted.
- 2026-11-16 (in session, on #73 and #71): "I'm happy with all 11 ceiling things on that issue", and "Let the quest
  authoring thing use all these blocks though if they want to": the eleven blocks beyond the ceiling that the main
  plot and the faction plots use are approved and open to any quest, each proven once before its first use
  (docs/design/blocks.md, "Blocks approved, all built", quest-system and owner-bar). "Yes open those too": the six
  blocks of #71 are open to any quest as well, each proven once before its first use, except the staged ending scene:
  "Oh but actually not the one about cut scenes. They will be a pain to make I think. So whichever one that is, only
  narrow for that (the end of the main quest)". "I don't think those are different things. The 'film' you're referring
  to *is* the staged scene. That was my intention anyway": there is no film block; one added block is narrow (the
  staged ending scene, for the main quest's ending visions only) and the rest are open to any quest.
- 2026-11-16 (in session): "I don't like the [old] name for the pirates (now Bramman's Brethren). All factions should
  have well researched lore-grounded names appropriate for their region and culture and role in society and goals.
  Change that one". The pirates are renamed Bramman's Brethren, after Red Bramman, the canon pirate-king of Topal Bay
  whose heirs they are; faction names are otherwise final unless he says, and a new name is researched and grounded in
  the lore. The rule is in the owner's bar under "The factions".
- 2026-11-17 (story explorer notes on the plot pages): four writing rules. "Hold" is overused for a group occupying a place ("unbound scouts hold the cave"): hold and keep are used only literally (2026-12-06, below). "You also overuse the passive voice": the actor is the subject, "the player fights them or passes them by stealth". "You cannot fight a yard or a hall, you fight people or creatures in them." Agents are too concise about buying and selling ("sell that" for "sell this information"; "sold the course of the best ship" meant telling other privateers where it would sail, for gold): say in full who gave what to whom for what. Added to story/design/text/style-core.md and style-guide.md, the dialogue linter (B14 to B17) and the owner's bar under "People and talk".
- 2026-11-17 (story explorer note): "We have no Alten Corimont in our world. I think we should. Find a candidate in
  the atlas somewhere town sized and in approximately the right place per lore and where we have relatively little or
  no canon info about, so we can easily swap it out ... Maybe Yulca?" The map's Yulca (place id `yulca`, kept; alias
  Yulca) is now Alten Corimont, the freebooters' free port on the great lake's east shore. The Agaceph keep their
  hamlets and lose only their town.
- 2026-11-17 (story explorer note): "Need to reconcile many things (in main quest and probably all factions) against
  story/lore/extrapolation/argonia-4e201-state.md. E.g. what happened to the An-Xileel successor state? ... Give me
  some options before changing anything. ... Actually I have decided we should overrule the earlier thing about a
  successor state called 'An-Xileel' still being in charge. I just don't think they'd survive Umbriel. I like the idea
  of it being a new party/faction who gained power largely by being *not* the An-Xileel, but who are now becoming
  increasingly like them, ironically, by the means they use to try to prevent the atrocity that is the reason
  everybody wanted rid of them (Umbriel). Let's call this party Xeech-Leel — People of the New Beginning. And the
  [main quest's order] becomes the Toh-Reel-Ka — Secret Warriors. ... The Toh-Reel-Ka would be the Xeech-Leel's elite
  intelligence and security organisation." And on a faction page: "Stuff like this ['The Archwardens'] (here and for
  all factions) will need to be reconciled with whatever we rewrite for the main quest regarding the ruling
  party/faction that succeeded the An-Xileel, and the titles and roles they use". In 4E 201 the An-Xileel fell after
  Umbriel; the Xeech-Leel rule from Helstrom and keep the Archwardens as their office of fort, road and toll wardens;
  the Toh-Reel-Ka keep the dreamers. Written into the lore (argonia-4e201-state.md §1, §2.5, §10, §11.2), the rename
  map and owner-bar.
- 2026-11-17 (story explorer notes on the main plot): what quests and stories should be like. Every major thing
  asked of a place, every item and every creature is checked against its source and says how it is made ("every
  time you refer to something that requires something major of a source place, check that the source place has
  it, and say in brackets that you've checked it"; "We must only have items authored that we know we can
  deliver"). The player is "explicitly told" what a Hist is and how to recognise one, "or at least have dialogue
  topics available to ask about them"; Umbriel "is not exactly a secret, the whole province knows". The fast travel
  network must let the main quest be done by "short-ish walks and swims, plus fast travel between places that make
  sense as fast travel locations", with arduous travel only where authored, and "the player needs ways to get gold
  to actually use the network as well, especially early on". A player detected while sneaking "should be attacked,
  i.e. move into the hostile condition". Robbing or killing must have a point ("What would be the point of doing
  either of these?"). Visions are "a black screen with the scene described in text", told afterwards in dialogue.
  Truth or comfort needs "actual impact ... for the player in-game". People to talk to and buy from are "set to non
  hostile initially ... but also made so that attacking them is not a crime". Recorded in owner-bar.
- 2026-11-17 (story explorer note on the main plot's guardian): "We do make music, we've made music already using
  Fal. Change whatever rule says we can't, I am very happy to make music and we should for this final boss fight. It
  should be in the same style as our existing music." Music is made with Fal; the guardian's boss track
  is ours, in the style of our existing music.
- 2026-11-17 (the reconciliation call, issue #75): "I don't think the faction names call *is* still open - I answered
  it conclusively here [#74]." Every sale of a person in 4E 201 is a sale of an Owing (no Telvanni buyers now); the
  Toh-Reel-Ka do not know the Shadowscales survive and offered them no charter; no tree-minder knows of the dreamers.
  Applied to the ten plot pages, the lore and owner-bar.
- 2026-11-17 (#76): "It sounds like you've put Alten Corimont in which is good but I can't see it in the Atlas
  artifact. Same for Bramman's watch and other stuff." The Atlas is republished when the place records it shows change (2026-12-27, the last entry of its subject):
  only the lead publishes it, and the deploy check fails while a republish is owed.
- 2026-11-17 (in session, the main quest's records): "Write the detailed quest records for the main quest only." The
  paper player loop changes: "get rid of the different personas, and all the judgment about how good it is and any
  value or opinion or vibe checks. I've done that myself now." Its one focus is "providing the player with the right
  information they need in order to understand what's going on and what they're expected to do next". While writing
  every quest record the writer "explicitly needs to reason through precisely what needs to be provided to the player
  (map/in-world quest markers, information and explanations in dialogue, dialogue options for the player to ask about
  what Jel terms mean and about faction history or backstory, journal entries and the journal update toast lines,
  names on doors/items/containers etc) and at what point". The loop runs between the writer and a play-on-paper agent
  (Sonnet, medium) that tests "whether the quest gives the player what they need, at every milestone and point
  within the quest", back to the writer "until the play on paper agent gets it right (i.e. correctly knows what's
  going on at every milestone within the quest and knows what options it has for what to do next)". "The key outcome
  for me is just that any player playing through our main quest always understands what's going on and has the
  information they need to make their own decisions about what to do next, at every milestone and stage throughout."
  The paper playtest runs on the designed record and on the built plugin; the writer checks its own written lines
  against their intents (2026-12-05; no reader since 2026-12-20). In quest-write §3a, quest-record (`information`, `terms`),
  quest-playtest, quest-system and the owner's bar.

- 2026-11-18 (#77): "Add a toggle-able layer to the atlas for the fast travel network. Make it so it will be
  automatically always up to date if we make changes to the network". The Atlas has a "Fast travel" layer drawn from
  the travel network at each build, and the deploy check fails while the published Atlas is behind the network.
- 2026-11-18 (in session): "change default model type to opus 5.5 medium effort for planner sessions (I'm out of fable
  usage for this week)". The lead session runs Fable 5.2 at medium effort by default (2026-11-24); sessions started by
  the build VM's wake (infra/build-vm/resume.sh) and the queued next session (tooling/next_session.sh) run on Opus 5.6
  at medium effort only when Fable usage is out.

- 2026-11-18 (#78): "Currently the place edit studio is served from the build machine. I would like to be able to use
  it on my tablet offline, make a bunch of edits and leave notes etc (including saving locally and going away and
  coming back etc), then go online to 'save and finalise' when I choose to. I'm fine with having to (e.g.) load it up
  while online and choose 'download' or 'continue offline' or something before doing offline work. Note that we are
  not talking about distributing assets here; only I have access to the page (it's behind my own personal cloudflare
  login) so don't treat that as a blocker". The studio's Offline panel takes a place onto the tablet ("Use this place
  offline"); offline, every edit, save and note is kept on the tablet; back online nothing is sent until he chooses
  "Send my offline work" or "Send it, then save and finalise", and a save that moved on meanwhile is never
  overwritten (docs/design/place-studio.md, Offline).
- 2026-11-18 (story explorer notes 1, 3 to 6, 9, 11, 14 to 17): writing and quest rules. "Keep" is used only
  literally, as "hold" is (2026-12-06). Journal calls to action vary, "I'm to" at most once a record (B19). The
  journal only records what the player learnt in the world, with a call to action; nothing is learnt from it. Each
  quest says what happens out of sequence or too soon (skip ahead cleanly, or refused and sent back) and opens to one
  place at a time. Every sneak way says what happens when caught and what is locked; every quest has a no-stealth way.
  Markers show the obvious route; the sneaky way is mentioned. Reminders are an optional topic, never repeated
  entries. Odd beats invented in paper playtests are dropped; findings get the plainest fix. Landed in quest-write
  §3a, principles/general.md 25, quest-review 5, 7 and 13, quest-playtest §5, the style guide and core, owner-bar.

- 2026-11-19 (#80, Act I drafts): a place draft is handed over only when nothing that's plainly wrong is left in it. Every building stands on ground. Every door's arrival is on ground. No street runs through a building, and streets go round buildings. Walking paths reach every door and entrance, and no part of the place that people use is an island. Every person the place and its quests need is created, named and given paths and routines, with any missing base taken from another source. The source is the starting point, adapted to the record: nothing from the source the record has no use for (no mine in a camp whose record names none), and only what is logical to keep (a town's trader). Fine as a first draft: NPCs not walking from a barge onto its gangway (only the player must), bedrolls overlapping inside tents, a person with no bed. Every Hist stands over a pool of Hist sap, not water (lore: hatching pools), made from existing assets recoloured or retextured and checked by eye in a loop, and listed in the studio's asset search. Quest-placed things (a cage, a captive) are shown and movable in the studio, linked to their quest in the story explorer. The rootworm (story note) travels through Hist root tunnels, not open water; lore is checked before any claim.
- 2026-11-19 (story explorer notes on the main plot, Acts I and II): joining a faction the story needs is the
  player's own choice, offered and never assumed; a refusal leaves the offer open to take up later (MN02). What the
  player can plainly see on reaching a place (someone in a cage) is a way of learning it, and the journal records it
  with the marker moved to that person; a prisoner never calls out and breaks a sneaking player's cover (MN04, on the
  approved arrival block). No lore claim without checking `story/lore/` and UESP first: the rootworm is the canon
  "Underground Express" that travels the tunnels the Hist roots form, swallows riders and lets them off at air
  pockets (MN04). The rootworm is open to anyone who pays, like Morrowind's silt striders. A throwaway place claim
  ("off the market") is checked against the drafted place and its source before it is written.

- **2026-11-26, magic (decided by the lead, for the owner to confirm; owner call #105).** The proposal
  [docs/research/magic/PROPOSAL.md](research/magic/PROPOSAL.md) answers #104; he accepted it on 2026-11-30 (below). It
  was rewritten whole the same day from what the plan already holds, after he found the first version had ignored the
  planned spell sellers. Calls made in it: Mark and Recall are re-tiered and sold by Dunmer and Imperial mages
  (2026-11-29); Levitate stays as ruled; no seller of fire is added; new names are plain English and spells the quests
  already name keep their names; a player of any race may be given a tree's communion as they may its blessing.
  Withdrawn: "necromancy and soul trap are foreign only" (an Argonian teaches them in House Cardruhn's line). Lesson
  for proposals: start from the plan's own records and story lines, then the built game.

- **2026-11-26 (in session), magic.** His earlier rulings on magic may be overridden: "my thinking is evolving as we
  go" (this lifts "reuse Magic Expanded rather than build magic" of 2026-10-30 as a limit on the magic proposal).
  Levitate in the starting Magic menu "was only ever temporarily as a quick test"; he wants it in the game
  somewhere, not at the start. Mysticism is cut: "it's not a Skyrim school". The schools are Skyrim's five and
  Mysticism leaves the list of quest skills (owner-bar, quest-write and the lore page changed the same day).

- **2026-11-26 (in session), the project.** "It is time to retire the BM&V experiment/version of the project, and
  promote the 'new world' version to be 'the' project we are delivering." The repo is to read as focused on delivering
  that project, with a short note of the history, not a patchwork; redundant things are deleted; the new world's phase
  plans keep their names and his words, and may be added to ([0042](decisions/0042-the-new-world-is-the-project.md)).
  Calls made by the lead in doing it: the phase files moved up to `docs/phases/`; the BM&V phase plans kept unedited
  in `docs/archive/`; BM&V stays a mod we depend on for source places and pieces; the stack's owed walk checks carry
  over to the new world and the BM&V world's walk checks are dropped; removing BM&V-only code is a later piece of work
  listed in PROGRESS.
- **2026-11-29 (in session), writing.** Two sentence shapes are banned in all text and dialogue, both "annoying":
  "They farm what grows" and its variants, where "what" stands in for the thing; and "activate the door: it opens"
  and the like, where a colon hands a sentence to its own result. In the style guide (§1.6), the dialogue linter
  (B20, B21) and the [owner-bar](../story/design/owner-bar.md).

- **2026-11-29 (#108), magic: his feedback.** One proposal, not option levels. Make much better use of the mod scene
  and curate rather than author; include Magic Expanded, not all of it; Mark and Recall at Morrowind's level and
  magicka; Argonian-style Destruction (lightning as the wamasu, rot, decay, poison, water, sludge, drain) and
  Conjuration (marsh creature summons up to behemoth class); classic Destruction and Conjuration sold by Dunmer and
  Imperial mages; communion designed per tree and tree-minder, with the shout-learning effect; the Argonian order of
  magic considered properly; spells that make sense keep their names, only authored ones are named; pointless effects
  and invented names out; Call the Wind out (sailable boats are dropped). Gaps in what the plan holds are approved for
  filling. The proposal was rewritten whole to it ([PROPOSAL](research/magic/PROPOSAL.md)).
- **2026-11-29 (#108), magic (decided by the lead, for the owner to confirm).** Calls made in the rewrite: minimum set
  Magic Expanded, Odin, Apocalypse, EDM Redux, extended set Triumvirate and CACO, each line of spells from one mod
  only; Mark and Recall are Magic Expanded's records re-tiered to Apprentice Alteration at 40 magicka each, sold by
  the Dunmer and Imperial mages; 12 summons of held creature records, never levelled; three sludge spells; 17
  communion trees, none at Umpholo (its lukiul cannot hear a Hist) or at the Hist-shoot shrines; the Greybeards'
  word-giving effect stands in for the word wall's streams, which are built into the Nordic wall mesh; CACO's blood
  harvest from people is switched off; Resist Disease is kept to the three blessings and one tome, since diseases are
  common but mild. Spell Crafting for Skyrim (19697), Natura, Druid Essentials, Mysticism and Spell Research are not
  adopted, for the reasons on the page.

## 2026-11-29: homes and shops lock as Skyrim's do (decided by the lead, for the owner to confirm (#108))

- Every lived-in home of a place is owned by its household and is private; its front door is locked on the inside,
  more strongly the richer the household (the poorest not at all, then Novice, Apprentice, Adept, Expert), and
  everyone in the household carries the key. A shop is private and locked at Adept, its key with whoever works it.
  An inn, a tree-minder's or healer's hall and the guards' quarters are public and never locked. This holds in
  native villages and camps too, as Skyrim locks its Orc longhouses. Measured from Skyrim in
  docs/research/skyrim/routines-and-locks.md.

## 2026-11-29: rooms by Project Tamriel's interior guides (decided by the lead, for the owner to confirm (#108))

- Each household's tableware and floor coverings follow its culture and how wealthy it is, from one table covering
  our eighteen cultures (docs/design/room-goods.md). Each entry is marked as lore, reasoned from the lore, or simply
  the piece we hold. Argonian homes use bone, wood, shell and painted clay; silver and gold mean imported wealth;
  floors in marsh houses get mats, reeds and woven rugs, never fur.
- A room never has more lights reaching one spot than any Skyrim room does: four that cast shadows, six in all.
- A rug is resized only within Skyrim's own range (0.9 to 1.5), and only once moving it or swapping it for another
  rug cannot make it fit.

## 2026-11-29: people's looks (decided by the lead, for the owner to confirm (#108))

- People's looks are resolved from a hierarchy of profiles (province, race, culture or people, household, person) by
  where a person comes from, never where they live; faces and bodies are generated to vary and match, not only picked
  from existing NPCs (2026-12-02): no two people of a place look alike and no face is shared within a household; story
  people and leaders get faces of their own. The plan is docs/design/appearances.md, with the three calls for the
  owner at its end.
- **2026-11-29, modding toolkits (decided by the lead, for the owner to confirm; #108).** From the Claude Code
  modding toolkits studied (docs/research/modding-skills/README.md) we take three things into our own tools: a crash
  log reader that names the likely cause of a game crash, a sound-file checker and converter, and a measuring tool
  for building ruins and dungeons from modular kit pieces, with a new place skill for it. Music and ambient sound
  stay as WAV files, about 29 times larger than the game's own compressed format, because no Linux tool can write
  that format. Code taken from other projects under the GPL licence stays in our build tools and never goes into the
  game plugin or our SKSE plugin.
- **2026-11-29, the sick Hist's look (decided by the lead, for the owner to confirm, #108).** The sick and dead Hists
  now have looks of their own, made from the Hist's own textures (from Skyfall's Sleeping Hist Tree Overhaul, as King
  of the Murkmire carries them) by our tool on the machine, never shipped: the sick Hist's bark is greyed and blotched
  with black weeping lesions ringed in yellow, its leaves yellowed, browned and half fallen, and its sap pool fouled
  black; the dead Hist's bark is bleached bone grey with its crown gone. This is how Skyrim shows the Eldergleam and
  the Gildergreen dead and alive (a second copy of the tree swapped in by the quest). Because the Sleeping Hist Tree
  page states no terms, the textures are made on the player's machine from their own download, as LOD is, and never
  published. The young Hist at the Teel-Fen outpost (outpost-m6-m66) is sick at the start too and gains a healed state
  for the Use ending, as Jal-Veesa's has.
- **2026-11-29, the opening's spells (#108), decided by the lead, for the owner to confirm.** A new character now
  starts with one novice spell for each school of magic among the five skills their trade raises, and no other: the
  game's usual Flames and Healing are taken off the player's starting record and given back only through the trade.
  The spells are Sludge (Destruction), Lesser Swift Swim (Alteration), Conjure Mudcrab (Conjuration), Clairvoyance
  (Illusion) and Healing (Restoration), as the ruling of 2026-12-06 below says; Sparks stays the spell tome Dralin
  offers on the landing. The choices, with their reasons, are one small table
  (`newworld/story/data/opening-school-spells.yaml`), so the magic proposal can swap them later in one place.
- **2026-11-29, decided by the lead, for the owner to confirm (#108).** The two banned sentence shapes (the vague
  "what" clause and the colon that hands a sentence to its own result) were rewritten out of the new world's text: the
  place, region, culture and people records, the main quest's records and the line pages. Where a place record did not
  say what was traded or found there, the rewrite uses the goods its region's data gives.
- **2026-11-29 (#108), the block test (decided by the lead, for the owner to confirm).** The block test is kept and
  moved to the new world as the proving ground: a clearing with one domed mud hut in the Valley of Storms, about 585 m
  north of Stormhold, reached by the Argonia Travel power's new "Proving ground" button. It tests block shapes, not
  one sequence: 14 small stations, each a tiny quest built like any other, cover every shape and pairing our quests
  use or plan, in about 30 minutes, and none depends on another. A recorder of ours shows PASS or FAIL for each
  station and logs every step, and the log comes to us with the saves. A shape counts as proven when a station or a
  quest walk has passed using it; nothing refuses a quest for a shape no station has walked, and a station is made
  only to narrow down a fault a quest walk found and could not explain (2026-12-07). The fifteen blocks not yet built
  have their stations written and are added the day each block is. The old test on Lilmoth's dock is removed.
- **2026-11-29, place drafting: swaps and interiors (decided by the lead, for the owner to confirm; #108).** The first
  step after a source place is carried is a like-for-like swap pass done by the drafter by hand (place-adapt): pieces
  plainly of another culture are found with the piece index and swapped after looking at them in place and at the
  candidates side by side. The easy-swap table still seeds a new place's swaps, but each seeded swap is looked at in
  place and kept or reverted. In a carried interior the drafter keeps the shell, its doors, its floor and every thing
  a person, quest or promise names, and freely moves, swaps, removes and adds furniture and clutter for the household
  that lives there; where more than three buildings of a place share one source interior, the others get a different
  carried interior that fits the building, and every house's rooms are used differently by who lives there. No two
  rooms may be near copies.
- **2026-11-29 (in session), journals.** A journal entry does not list the ways to do a thing ("fight them, shoot
  them from the bank, or sneak up and take the note" is "too much hand holding"): it says what must be got, where
  from, and that it is guarded; "players will know for their build what their preferred approach will be". Not too
  vague either: the thing, the place and the obstacle are named. To be fixed "everywhere in quests". He also
  confirmed that the Eye and the Root are not to be explained again in every quest's journal. In the
  [owner-bar](../story/design/owner-bar.md).
- **2026-11-29 (in session), the tick.** The tick is the lead "talking to the lane agents and finding out what
  patterns and approaches they are using", reasoning about whether any are slower than they could be, and guiding
  them; commit times and job tables are not that check, and "steps done by hand is exactly what we want a lot of
  the time" ([tick](../tooling/tick.md)). The heavy-job queue admits by measured memory, not a fixed number of
  slots ("sounds like an arbitrary number").
- **2026-11-29 (in session), later the same day.**
  - Journals, refined: "without listing the ways" is broadly right, but where a quest has an alternative route the
    journal may say there is one "without totally spelling it all out"; and the journal "just records things you've
    been told or found out or seen", it is never where something is learnt first.
  - A place's streets and town plan are worked by hand: "place drafters/builders *must* be working mostly 'by hand'
    (and iteratively) not by blind script. That goes for the street network/town planning too. Previous attempts at
    place building by script were a disaster". Furnishing and dressing left this rule on 2026-12-23: they are authored,
    then placed by code.
  - Nothing of #108 is left "written up as next steps": "just get it all done (unless something is really massively
    out of scope)"; a room made new from a kit is to be built.
  - The lead's guidance of lanes for quality and the tick for speed: the lead decides how best to combine them;
    since 2026-12-25 each lane is set its bar and iterates to it, a complicated one sends its design note, and the lead's
    hour is for the whole ([tick](../tooling/tick.md), [lead-guidance](../tooling/lead-guidance.md)).

- 2026-11-29, decided by the lead, for the owner to confirm (#108, D3): from the item-by-item audit of the modding
  toolkits (docs/research/modding-skills/AUDIT.md):
  - Every person's slot in a quest accepts a dead person, so a quest whose person died before it began still starts
    and moves on.
  - Every load door of ours names the walking mesh beside it, as Skyrim's doors do, so people can path through it.
  - Every carried room takes the location of the ground it opens onto.
  - Text the player reads is plain ASCII: no curly quotes, long dashes or one-character ellipsis.
  - A quest may not teach a vanilla spell whose effects are tied to that spell's own quest.
  - The world's origin is at map cell (8, -166), on the owner's word (2026-11-30).
- 2026-11-29, decided by the lead, for the owner to confirm (#108, D3): a fight that ends in a yield is built as
  Skyrim builds its brawl. The fight's own quest makes the opponent and the player Essential, but only while the fight
  runs, so the beaten opponent yields (drops to bleedout) instead of dying. The flag clears when the fight ends. This
  is not a breach of "nobody is essential", which is about the people the story lets the player kill; outside the
  fight the person can die (docs/design/blocks.md, "A fight that ends in a yield").

## 2026-11-29: moving the world's origin (decided by the lead, for the owner to confirm (#108, W1))

- The world's origin can be moved only by an even number of cells on each axis. The map counts its own cells two of
  ours a side, and the scope, the regions and the database count map cells. The tool takes any even offset you choose.
- The move is a relabel of the world as built, never a regeneration. Every plant, creature and walking mesh keeps its
  place and its form id under its new number, and the rebuild after the move writes the world file alone. Rebuilding
  the stages after a move would scatter about a third of the cells' plants differently (computers round positions
  differently far from zero), and would move plants under the drafted places and your clearances. So the tool
  relabels what the stages wrote and proves every file is the old one moved before it marks a stage current.
- After a move of the origin, the world's walking mesh (navmesh) is made again at the new origin, and everything else
  is moved exactly and proven. The navmesh tool computes in a precision that depends on how far from the origin it
  works, so the remade mesh matches the old one moved in 12,328 of 12,375 cells and differs by a few triangles or
  links in 47. No player meets the difference; the place builds and checks after the move prove that people's stops,
  door arrivals and patrols stand on it. Making the navmesh tool exact under a move would cost half a day for an
  exactness nobody meets, so it is not done. (Decided by the lead, 2026-11-29, for the owner to see; #108, W1.)
- 2026-11-29, decided by the lead, for the owner to see (#108, D3): a place's walking mesh is judged on what a
  player meets.
  - Walkable ground nothing reaches is left as it is, as Skyrim leaves its own 2,293 unlinked pieces. "Walkable" means
    at least 4,415 square units, the smallest 1% of Skyrim's linked pieces; "nothing reaches" means no link to a
    neighbouring mesh and no door. Nobody paths there either way, and changing the mesh would only add risk.
  - Such ground fails the place only when something of the place stands on it: a stop, a patrol point, a marker,
    furniture or a door's arrival. That is a placement on ground nobody can reach, and the place's agent moves it.
  - Floors stacked close together inside a mesh are noted, not failed: Skyrim ships them in 3% of its interior meshes,
    half of those under 8 units apart.

## 2026-11-30: mod permissions are parked (owner, #110)

- Mod permissions are parked until there is something releasable. If and when there is, we audit what we actually
  intend to use and check or get every permission thoroughly then. Until then no agent reads permission pages,
  raises permission points with the owner or holds work on them. The owner's words: "We aren't building an add-on
  anyway, we're using these mods as dependencies for ours, which is standard modding practice."
- The studio falling behind because of unlanded agent files is the agents' matter: the owner is posted no issue for
  it (owner, #112).
- A move of the origin is always described to him as where the origin goes on the map, never as a shift of the
  province's numbers.

## 2026-11-30: the world's origin chosen, the isles as worldspaces of their own (owner, #111)

- The origin goes where the owner put it on the Atlas: map cell (8, -166), just east of Julo on Lake Ulaish. He chose
  it so that both outer isles are wholly outside the mainland's square and a little more of the Gideon area is
  inside. He did not run the in-game test; the move is made on his word.
- Aphon Isle and Skeith Isle are each a worldspace of their own, reached only by the authored travel routes. From an
  isle the mainland is seen in the distance (distant land), and an invisible wall keeps the player from walking or
  swimming to it. Both isles are on the Argonia travel power.
- The mainland has an invisible wall at the limit.
- The story, quests, places and everything else the move or a place's move touches are reconciled in the same piece of
  work.
- 2026-11-30 (story explorer note, MN03 "The quest, beat by beat"): A thing "meaning", "showing", "saying", "telling", "suggesting" or "proving" something is the same fault as
  personification, and it is also the trap of trying to be too concise. The owner's note on MN03: "'Jars by a hide
  mean' is a sort of pseudo-personification. AI seems to be obsessed with nouns performing verbs. It is also falling
  foul of the classic 'AI trying to be too concise' trap. I would phrase this sort of thing more like 'In the vision, I
  saw a stack of jars at the entrance of a concealed hide. It looked like someone might be keeping stolen sap in
  them'." Say who saw what and what they made of it, in full sentences, never compressed (lint B24). The writing rules, the
  text, dialogue and quest skills and the prose linter (B24) carry it; the quest records and plot pages were swept.

## 2026-11-30: the magic proposal is accepted (owner, #105)

- The owner accepts the magic proposal (docs/research/magic/PROPOSAL.md) and says yes to every recommendation in
  its section 16.
- It is delivered through the world build, never as a thing he has to ask for again: a phase file for magic in the
  form of the others, linked to the proposal; whatever can be done now is done now; everything later has a pointer
  in the phase file it belongs to and, where a skill will meet it (place drafting, people, services, stock, quests,
  dialogue), in that skill. His words: "I basically don't want to have to remember to specifically ask for the plan
  to be delivered later on, I just want to progress through the world build and for this magic proposal to be
  delivered integrated throughout."
- 2026-11-30, decided by the lead, for the owner to see (#105): the proposal leaves the tier of the re-tiered cures open; Magic Expanded's Cure Disease (Expert, 500) and Cure Poison (Adept, 250) become Apprentice spells, cheap and sold widely, since nothing here heals by itself ([nw-magic](phases/nw-magic.md) M9).

## 2026-11-30: the new-art proposal is approved, with changes (owner, #94)

- Approved: faction emblems; shop and trade signs (cell by cell held, sourced or made; a made mark comes from Fal
  edited from the held piece, 2026-12-01); the Eye of Argonia; the tribes' signature weapons (claw, rapier, halberd),
  with a record of each stand-in kept so we can switch back, and each measured against Skyrim's weapon models so that
  it fits the hand and is held correctly (the glaive's pole read too thick to hold); the Argonian room kit, to be used
  from now ("Sharing 13 interiors amongst 500 buildings is not going to feel very interesting for the player"), merged
  with Project Tamriel's interior guides into how place drafting does interiors.
- Approved for the point we need them, with the owner reminded by the work itself and never by his memory: the
  tailfall carvings (written into the "build everywhere else" phase); the root-overgrown Xanmeer pieces and the
  Root's chamber (tried when the first place that needs them is drafted, his judgement asked then).
- Not made: bells (the place hooks that needed them are re-authored to hooks that depend on nothing we lack; those
  hooks were rough ideas from the map maker, never properly authored); a whip (Animated Armoury's whips are used).
- The Root-Folk's houses are rewritten to fit what we have.
- A texture job on a model covers every texture the model uses: "each model is very much not just one texture".
- The proposal is rewritten once more to this, and delivered through the world build by a phase file of its own with
  pointers in the other phases and the skills, as magic is (#105).

## 2026-11-30: text, music, issues and place drafts (owner, #108, second reply)

- Banned in all writing: two nouns butting up against each other with the joining word left out, with any verb ("the
  cow buffalo avoid", "the tree cats climb", "the temple people pray at"), including a clause of who-says-what
  squeezed inside a noun phrase, as in "a town built around a Hist its people say is asleep" ("its people" being the
  second noun). It is awkward, it packs in too much, and it is overused: "another example of agents trying to be too
  concise". Say it in a variety of ways: "According to the people who live there, the Hist around which the town is
  built has been asleep for [x years]", or "The town is built around a sleeping Hist". One rule covers both and
  directs the writer to **varied** other constructions, shapes and ways of phrasing: "varied is important".
- The text-writing rules apply to every text a person reads, not only in-game text: artefacts, plans, research
  documents, issue posts. The lead and every sub-agent follow them while writing; documents (plans, research, posts)
  get no separate review pass, while place, region and culture prose is reviewed by cheap reader agents, never by
  the writer (2026-12-07); dialogue is written once by its writer from the brief, with no reader review (owner, chat, 2026-12-20).
- The owner is happy with the new music in the explorer; every new piece avoids the high floaty reed flute and varies its lead (2026-12-07).
- "Allow the compile check": a script compile check may be installed on the build machine (build packages there).
- A place must give the player reasons to go into its buildings ("otherwise what's the point of having them?"):
  the balance of indoor and outdoor services, and of where people work, is measured in Skyrim and King of the
  Murkmire by kind of place and followed.
- A quest marker on a place map shows a plain name and what it is there for, never an id.

## 2026-11-30: placing hostile and hidden things at a place (owner, #108, third reply)

- Hostile people and creatures are never placed in or right beside a friendly place: it "renders it not actually
  friendly and would just feel kind of stupid anyway" (the Unbound's hide at Teel-Fen Weir; a crocodile and a mudcrab
  on Ashgate Landing's dock; the weir and the crocodiles at Reed-Sill Weir).
- A thing the story needs hidden is placed where the people of the place could not plainly see it and go to it: "if
  they could see it they would obviously just go and check it out and find the notes, not to mention get into a
  fight". It is "further away and unseen from the main place": the minimum distance holds for every hostile or hidden
  thing, and being out of sight is required only where the place's people, seeing the thing, would act on it (below).
- This is a rule of place drafting from now on: "Drafters need to be intentionally thinking about this stuff and
  about spacing and the local semantic logic of it all."
- Nothing of a place stands far under the ground (an evidence chest about 100 m underground at Teel-Fen Weir):
  checked at every place.
- In the studio the owner must be able to see and move every quest person and quest thing of a place (the Unbound
  sap-takers, the note).
- Work of his lost with the closed tablet tab is not chased further: he will check the places again.
- 2026-11-30 (owner, in session, on hidden chests): "you decide what's best to do for us". Decided by the lead, for
  the owner to see: a merchant's stock chest is hidden under the floor or ground at the depth Skyrim uses (its own
  stand a median of about 2 m down outdoors, 9 m at most), never tens of metres; a chest of goods taken from the
  player under native law follows Skyrim's jails: in a room of the place where the player can reach it if our design
  lets him recover the goods, hidden only if nothing in play ever opens it by hand; the studio labels a hidden chest
  as hidden and leaves it off the place map; anything else more than 2 m under its ground is a finding at every
  place.

## 2026-11-30: the late evening goes by the kind of place (owner, #108)

- The owner, on the report's line "evenings are spent at the inn": "what, for everyone?? Always? Surely that can't be
  right. I mean, what if a place has no inn for example?? Think you've probably read too much into just one Skyrim
  place or something." He was right: the first rule came from Riverwood and Ivarstead alone.
- Measured over every Skyrim settlement with a named adult in Skyrim.esm and Update.esm (434 adults in 43
  settlements) and King of the Murkmire (119 adults in 5), where each adult is at 18:30, 19:30, 20:30, 21:30 and 22:30
  on an ordinary day (docs/research/skyrim/town-life.md, section 10): at an inn a fifth of a city's adult-evenings
  (a quarter of its adults at 21:30), two fifths of a town's with an inn (four in ten at 21:30), about a fifth of a
  village's; where there is no inn, nobody; there about half are at home, a quarter to a half outdoors, the rest at
  work or travelling; a farm or stronghold two thirds to nine tenths at home.
- The rule now (skill place-routines, rule 8): a place with an inn sends a quarter of a city's adults, four in ten of
  a town's and a fifth of a village's to it in the late evening; a place with no inn sends nobody and gains no inn
  for this; about half its adults are at home and the rest outdoors or at work. The draft's people stage applies the
  inn share by the place's kind (`evenings_at_inn(folk, kind)`).

## 2026-11-30: a ruling of his is applied for him, to his own placements too

- His words (in session): "Mudcrabs - move them wherever they should be moved, don't make me do it. Same for
  anything resulting from stuff I've ruled on (like in this case the ruling about hostiles in friendly places)".
- What was wrong: at Ashgate Landing two mudcrabs stood 26 m and 37 m from the nearest beds where his own hand had
  put them, and the lead left them there and told him to move them himself, on the rule that what he places is
  never moved.
- The rule now: a ruling of his governs everything it covers, his own earlier placements included. Agents make
  every change that follows from a ruling without handing it back to him: the least change that meets the rule,
  reported in plain words (what moved, from where to where, why). "What he placed is never moved" still holds
  for taste and look; it gives way only to a rule he made afterwards (skills place-system and place-story).

## 2026-11-30: out of sight only where the logic needs it; the distance is for everything

- His words (in session): "I don't think mudcrabs *necessarily* need to be \"out of sight\" do they? ... mudcrabs
  and secret/hidden Unbound agents aren't really the same ... It's not a blanket out of sight rule on everything,
  it's out of sight if logical for that to be a requirement. The minimum distance thing is a blanket rule though".
- What was wrong: the rule written that morning made every hostile both distant and unseen.
- The rule now (skill place-story, "Who sees what"): the minimum distance holds for every hostile and hidden
  thing. Out of sight is required only where the place's people, seeing the thing, would act on it: a thing the
  story needs unfound, and enemies or people there in secret. Wild creatures need the distance alone. The
  drafter says which applies in the plan's hostiles row, and the spacing check tests sight for those rows only.
## The owner's issues: items acknowledged on his issue, confirmed once at the close (owner, 2026-11-30, #108; 2026-12-11)

- His words, 2026-11-30, in session: "Make it so I don't have to keep asking for this proper issue behaviour and
  planners/agents will just do it all correctly and stop doing it wrong"; on #108: work on an issue he opened is
  answered on that issue, never on a new issue. 2026-12-11, chat: "Confirmations question: delete my earlier rulings
  on this. There are way too many comments on the issue. Confirmation should just come at the end in future."
- The rule: work from something he wrote on an issue is acknowledged on that issue and split into items in the ledger
  `docs/owner-items.jsonl` (`--item-add`, then `--ack`). Nothing is posted when an item lands. At the close, one
  comment per issue (`--confirm N --item K,K,...`) lists every item: what was done and where he can see it, and for
  an item not finished, why. Checks and calls go on the open issue they come from; a new issue only for a topic no
  open issue covers (`--post` needs `--on N` or `--new-topic`); no status comments; only the lead posts, a sub-agent
  returns a few words and puts the text and the issue number in a file or ledger for the lead. No tool, tick reading,
  hook or stop asks for a confirmation before the close.

## 2026-12-01: painted art is judged beside Skyrim's own, by eye, on every round (#94)

- His words: the first signs "look bad ... too high contrast and flat looking ... like kids designs in paint. Having
  them each in one different flat colour looks incredibly dumb ... Skyrim doesn't use just one flat colour per design
  for these"; "Have an agent do edit work ... in a loop with its Skyrim equivalent side by side and with visual
  inspection in each iteration"; the board "looks basically Nordic"; "wouldn't we want different underlying sign board
  models for different architectures"; "Do we really need to generate new signs for all of these anyway rather than use
  ones available from vanilla/tropical Skyrim/mods"; a table of our real architectural styles against the trades,
  each cell settled as held, sourced from a mod, or to be made, then made one at a time against its closest
  comparator. Of the banners: "the same thing about single flat colours will look bad"; "how does Skyrim do it?".
- What was wrong: the pieces were passed on whether a mark could be read at a distance, never on whether they stood
  beside Skyrim's own without looking worse.
- The rule now: before anything is painted, say what the piece is for and measure how Skyrim paints the same kind of
  thing; reuse a held or sourced piece before making one; a made piece is worked in a loop beside its nearest Skyrim
  or mod comparator in the same light and looked at on every round, and is shown to him only when it stands beside
  the comparator; one flat colour is never a finish. A page shown to him is opened in a real browser first.

## 2026-12-01: the Chainbreakers' emblem hangs down the banner (in session)

- His words, on the reworked banners: "Chainbreakers emblem should be vertical on the banner. These look like they are
  improving btw".
- The rule now: the Chainbreakers' three links run down the cloth's length, the broken link in the middle
  (`newworld/sources/art/faction-emblems.json`).

## 2026-12-01: a made design starts from whose hand and whose world, thought through by the lead (in session)

- His words, on the first trade pictures: "They look like something from flaticon for going in a PowerPoint
  presentation. And the bread and mead inn sign - does that even make sense semantically/logically for an Argonian
  location? Please just... Really think through all of this design work much better yourself please".
- What was wrong: the pictures were asked for as a European shop-sign list and drawn by a picture generator in a
  modern icon's style; the lead agreed a bar on wear and tone without asking whose hand and whose things they were.
- The rule now: before any design is made the lead writes its brief himself: what the thing means to the people who
  make it, from the lore; how those people paint or carve, from the pieces we hold; each item's content checked for
  sense in the marsh. The trade marks' brief is `docs/research/new-art/sign-design-brief.md`: made marks come from Fal
  edited from the held piece, then finished by hand (2026-12-01, below).

## 2026-12-01: trade signs are made by Fal with the held piece as the style reference (in session)

- His words: "No don't do that. Make the table that I asked you to make, going through it cell by cell to get us to a
  list of what we actually need to make vs use held vs source. For those we need to make, generate them with fal but
  use the held spiral design as the reference style image".
- The rule now: the table's cells decide held, sourced or made, cell by cell, as a list he can read; a made mark is
  generated with Fal from a reference style image of the held piece it joins (the woven disc's painted spiral for the
  Argonian marks), never from a bare description and never drawn by a stroke script.

## 2026-12-01: signs and banners, the owner's choices (in session)

- **Sourcing includes replacers.** "'Replacers of the Nordic boards' may be used too! Visually inspect and check." A
  sign replacer's art is a candidate like any other; it is looked at, never ruled out by its kind.
- **The Argonian disc marks are made by approach A** (Fal, the held disc as the image it edits), then finished by
  hand: "fade it slightly more, make the line less even/slightly sketchier, and add visual variation/wear along it so
  it's not all just exactly the same colour for all bits of the line. Use this approach for all other A-type signs
  too." More reference examples may be given to Fal; the lead judges whether that helps.
- **Trade banners (B2) are kept as a second kind**, "for situations where it is appropriate ... make place drafters
  decide case by case", and tried on the same model in Argonian materials ("crocodile skin, snakeskin, some sort of
  dried marsh plant weave, leather, or similar"); the lead picks the best one or more and how many kinds we keep.
- **The nine faction banners are final**: "finalise and use them, get them in the asset index, make it so place
  drafters will be aware of them (for swaps and as pieces etc)", and then "I approve that final set of faction
  banners!" (on tattered linen, with the Brethren's boat hook and the Lampbearers' lantern without rays); a change to
  one is made only on his word.
- **The held inn board** (tankard, loaf and wheat) "is fine for imperial and timber inns if culturally appropriate for
  the place, let place drafters decide case by case"; a banner or board carried from a mod is in general replaced by
  our own version on the held model (2026-12-07).
- **The Company factor's sign** goes on the blank Imperial and timber board sign model, not a plank.
- **The Morrowind-style Dunmer shop banners** are accepted "for where they are appropriate"; a banner carried from a mod is in general replaced by our own version on the held model (2026-12-07).

## 2026-12-01: drafters know the signs and banners, and use them by judgement (in session)

- His words: "make sure [place drafters] know about the availability of all these things we're making, can find
  them easily in the index, are directed about when to put them in as 'swaps' or placed pieces for a place's identity
  (or identity of a specific locale or thing or whatever within a place as well - e.g. ships, shops, halls, camp
  grounds, forts, whatever - don't be restrictive - basically just want to be clear that place drafters have these
  things available and should use their judgment place by place and case by case about exactly where and when and
  how to use them)".
- The rule: every sign and banner we hold or make (faction banners, Argonian disc marks, trade banners in leather,
  reed, crocodile and snakeskin, the Morrowind shop banners, the held inn and trade boards, the Company's board) is in
  the piece index under plain words, and the place skills present them as a palette with what each is for; where, when
  and how is the drafter's judgement, place by place. The skills give no list of permitted spots, except that a
  faction banner hangs only for its own faction (2026-12-07).
- Also ruled the same day: the smith's disc mark shows a knapped stone blade and its tool, not a leaf and flames;
  crocodile and snakeskin trade banners are kept, with a pale emblem painted over the pattern; the Brethren's second
  weapon is a plain-shafted boat hook; the Lampbearers' lantern has no rays; the Company's board keeps its dark ship,
  centred.

## 2026-12-01: how many signs and banners: the drafter's judgement, no default either way (in session)

- His words: "we don't want to go crazy with signs and banners and have too many! So place drafters should make that
  judgment call for their place as well, about what an appropriate number is; they are the designer they can make the
  call. It can measure a Skyrim comparator for reference but shouldn't have to stick to its exact numbers." And, when
  the lead wrote that as "restraint is the default": "I don't think the default should be restraint *or* excess, the
  default should be think about the place at every scale and holistically and use your judgment to decide what it
  needs".
- The rule: the skills set no default number and lean neither way. The drafter thinks about the place as a whole and
  at every scale and decides what it needs. A Skyrim comparator may be measured as a reference, never a quota, and no
  check counts signs.

## 2026-12-01: writing: "but", no "nobody", nothing left open without its reason (#108)

- His words are quoted in full in [owner-bar](../story/design/owner-bar.md), "People and talk", the three rules
  dated 2026-12-01: a contrast takes "but" (and "yet" where the thing is still to come); "nobody" and "anybody" are
  not used of development work, since one human and many agents work here: say "by you or by any agents"; work not
  done or left open is explained, and in general nothing is left open: it is done.

## 2026-12-01: Archon's spell seller and fletcher banners (#94)

- His words: "Archon spell seller using telvanni banner: yes. Archon fletcher using smith weapons banner: yes." Both
  cells of the sign table are held: the spell seller hangs the Telvanni banner and the fletcher the smith's weapons
  and armour banner. The table is 30 cells: 18 held, 12 to make, all 12 made.

## 2026-12-02: the wake relies on GitHub alone (owner, #117)

His comments of 16:41 and 16:45 UTC did not start the build machine: GitHub had an incident ("Incident with Webhooks
and Actions", from 16:26 UTC) and ran the wake workflow seven minutes late. A second path was built (the play page's
worker reading the repository every two minutes) and he ruled against it: "mm no i don't like that solution. we can
just rely on github, they don't have incidents very often." The second path is taken out (4b3232c9b) and the worker
redeployed without it. No second wake path is built or proposed again; when GitHub is late, he starts the machine by
hand.

## 2026-12-02: rulings from his walk of the six places (owner, #118)

- Guards are not named: "It's actually surprisingly confusing having them have names rather than being called just
  'guard'." They are called "Guard" (a town or city's guard shows "<Place> Guard" and a camp's shows who they are; the
  names rule of 2026-12-07 says who else goes unnamed).
- A new game starts at Ashgate Landing.
- The Bosmer follower is dropped: "never heard of this before. Have no plans for this. Don't need it."
- Ashgate's hold: the old Nordic banners stay down, and "something of ours" goes "in their place, for whoever owns
  the ship/the place", hung with fastenings that fit.
- The main menu plays our Black Marsh Overture, not Skyrim's theme.

## 2026-12-02: the guards' outfit (lead's call on his #118 walk, corrected after his question)

The 24 November guard kit was chosen on purpose and stands: the Saxhleel bone-and-leather robe, boots, hood and
  helmet, and the Saxhleel and bog-iron arms. Only a piece proven to throw the grey planes is put right or replaced;
  the audit cannot say which piece does, so nothing is taken away on a guess.

## 2026-12-02: the end of the #118 work (owner, in session)

- The full music and the correct soundscapes are delivered and in the game as part of that work.
- He left the work unattended: decisions are made for him and recorded; the session stops itself when everything
  is delivered or when only a blocking call of his remains.

## 2026-12-02: spell crafting is dropped (decided for the owner while unattended, #118 item 55)

- The owner asked "Do we need spell crafting?... Can we just drop it? It was always a nice to have for me rather
  than essential", and left the lead to decide for him. No quest, person, place or story row depends on it, the mod
  and its helper were never in the game, and keeping it costs days of work. It is dropped: the book of spellmaking,
  the two mods (Fourth Era Spell-Crafting, Dynamic Persistent Forms) and the Sisei-Xul's gift leave the plan. Lore
  still allows spellmaking to exist. He can reverse it with `spell crafting: keep it`.

## 2026-12-02: decided by the lead while the owner was away, for him to confirm (#118)

- Ashgate Landing holds 8 people (gang-master, cook, six cutters), not 15, unless a quest needs one of the others:
  Skyrim's camps hold 6 to 11 and its villages at most 13. Helstrom's 110 stays, inside Skyrim's range for a city.
- Unnamed: guards, shown by the place's guard name, except one who leads the watch and anyone a quest names; everyone
  else is named (owner, 2026-12-07).
- Teel-Fen Weir's bedroll by the Hist moves to a hut's side; the Hist's ring is left to the minder.
- The market stall trader at Jal-Veesa gets a sign, as every trader and service does.
- The lighting does NOT go back to Tropical Skyrim's sky and colour grade: the owner corrected this the same night
  (in session): he had later overruled Tropical Skyrim's look because it was not what he wanted, the attempts since
  are still not right, and he wants all of them reviewed and a new look designed that gives the feel he wants, never
  a revert to an earlier version he also disliked.
- Overheard town scenes (two people speaking written lines to each other, as in Skyrim's cities) are taken, reopened
  by the owner's call for a study "covering absolutely all aspects" of a living place: each city's and town's arrival
  moment and two or three town scenes are a small quest of the one form (its `arrive` box, `scene` lines and
  `play_scene`, the place's own people as its cast), with no new block; unvoiced lines are timed by Fuz Ro D-oh and
  read as subtitles, which the play machine now shows for what people say to each other
  (docs/design/town-character.md). People also stand in pairs at markers and seats, as before.

### 2 December 2026, later the same night (in session, on the people work for #118)

- A change is done with everything it drags in: "do the cut, action anything that needs actioning as a result. Same
  for everything else in this session (sort the database, place record, anything else)". Ashgate Landing's cut to
  eight people is done whole, with the story database, the place record and his open studio sessions handled.
- The ways into Helstrom "really didn't feel intentionally designed... nothing like the quality of Bethesda's": a
  thorough designer's study of how Bethesda designs approaches, thresholds and main streets, then a design and
  implementation method of very high quality for Helstrom and every town and city after it. No agent walks in game
  to do it.
- The rootworm's travel drop-off is a way in too, and is designed as one.
- A second study, beyond placement: how Bethesda makes its cities feel alive, the design principles of towns in
  open-world fantasy RPGs, Skyrim modding guides and any other sensible source, "covering absolutely all aspects...
  everything else about how you make a place feels properly alive and with real personality"; critically evaluated
  and applied to us, keeping our approach of starting from a source place and adjusting.
- An experiment, once: an agent does one short in-game check by hand, sending commands to the game and looking at
  screenshots and data at each step (load, main menu, new game, character creation, travel, the check), never a
  blind script, always asking whether a capture shows what it meant to show. The lead draws conclusions on whether
  this becomes part of active development (never a test or gate). This is the owner's exception to "walks are his".
- No two people of a place may look alike: "I cannot have three identical clones in one place!" One source person
  serves at most one person of a place, in every place.
- The autosaved studio edits at Ashgate Landing and Reed-Sill Weir, which he did not know were unsaved, are applied
  to the place files as his edits, as finalise would: "Yeah apply the edits now." For these two autosaves only.
- Autosaved studio edits are not put in the game automatically: "No I don't want auto save edits put in the game
  automatically." Save and finalise stays the step that does it.
- People's faces are made, not only picked from a pool of existing NPCs: "I could create as many different versions
  of a character through character creation as I wanted by varying different sliders so you should be able to for
  NPCs as well... surely we *can* if and when we want to". Researched and built as a face generator.
- Generated people vary in body as well as face, and the two match: "Not just faces! Matching bodies too. You can
  vary parameters for bodies as well".

## 2026-12-03: voices for Argonians (lead's call while he was away, on his #118 words)

- His words: "Voices for race and sex - only one for each combination? ... That's still going to sound pretty bad."
- Decided by the lead, for him to overrule: Argonians take from fourteen male and thirteen female voice types of the
  game that carry a full set of shared lines and read as neutral, dealt across each place by age and standing so
  that neighbours and households differ; the native Argonian voice stays the most common. The Nord, Khajiit, guard,
  bandit and haughty-elf voices are never used.
- The ceiling, said to him: only the two native voices sound Argonian, and one to three in a hundred shared lines
  name Skyrim or Nords. King of the Murkmire's six Argonian voices stay unused: its terms forbid any use.
- Open for him: whether to ask King of the Murkmire's author for leave to use its voices; whether we may make our
  own Argonian bark voices (that would be new art).

## 2026-12-03: a gate stands in a wall (owner, in session, #118)

On Helstrom's South Gate the owner said: "freestanding gates are pointless right? As in, gates are in walls! The
reason they exist is to be a way through a wall. But Helstrom doesn't have city walls does it? I guess the other
thing it could be is like a ceremonial or symbolic arch if the piece is right for that so you should check and
decide."

The rule for every place: a gate is built only where a real barrier runs from one natural barrier to the next, so
that nobody can walk round it. A place with no wall gets no gate and no stretch of stockade standing for one. Its
way in may be marked by a ceremonial or symbolic arch, if the piece fits the people who raised it.

Later the same morning, on the still of the South Gate from 20 m: "Don't overcorrect on the arch for Helstrom btw,
this image does look quite cool with the stockade if we can get a better arch." So Helstrom's South Gate keeps its
stockade and braziers; only the arch changes, for one that is not Nordic stone, and its banners are the ruler's (the
Xeech-Leel's), never repurposed faction banners (2026-12-07). The stockade's ends meet something (water, a bank,
roots, a building), so that it is a barrier and the gate is a way through it.

## 2026-12-03: the studio draws the game's grass and ground cover (owner, in session, #118)

"The studio is still clearly not drawing grass or ground cover btw. You will need this for the agent's stills
judging appearance on walks, otherwise what you're looking at will be very different from what I see in game."

The rule: the studio's scene and the stills agents judge by draw grass and ground cover as the game does, with the
game's own models, densities and colours. A still that stands in for the game is checked against a real in-game
still of the same spot.

## 2026-12-03: Helstrom's buildings get rooms; one deploy (owner, in session, #118)

On the Helstrom account the owner said the door items seemed "to have just removed a bunch of door related things
rather than fixed". 24 of Helstrom's 46 buildings had a room; 20 had a shut door and 2 an open doorway. Every
building now gets a door into a room of its own, and the 17 houses that share one copied plan are re-planned. No
new people: existing people move, or a building becomes a store, workshop or guest house of a named household.
Asked whether to deploy the rest first and the rooms after, he said: "Wait for one deploy".

## 2026-12-03: a city is designed as a city in a game, by the lead (owner, in session, #118)

On Helstrom's rooms the owner said (spoken, lightly tidied): because doors, buildings and interiors are being
redone, the design check is applied again: what is the point of each building for the player. A player needs a
reason to explore and go into places, and must be able to get into a decent proportion of them, at least for some
of the day: not a city full of locked doors. Refer back to how Skyrim does this and how Morrowind does it: how
those games spread different functions across the buildings of each of their cities, from more than one city.
"This isn't just a city of people's houses in the real world. It's a game. It needs to be designed as a city in a
game and be fun to explore and interact with." And: "I want you as the lead designer not to delegate that to
Opus. I want you to do that overall holistic city design work."

The rule: the lead designs each city's buildings as a whole (function, owner, access by hour, what is worth
finding inside) before rooms are made; agents gather data and build to the design.

He added: the design will touch other things, place records and cosmetic or minor points of the story among them
(never the story's key shape or functional points; things like where in the city a person is found may change).
"Thoroughly figure out everything this work touches and do whatever is necessary to leave the whole in a 100%
consistent state."

## 2026-12-03 (#118, in session): the session ends by a loop of deploy and agent walks, hand-driven

The agent's in-game walk experiment succeeded, so the owner replaced "one build at the end": "1. Get to the point
where you think you've delivered everything 2. Build & deploy such that everything is in the game on the play
machine 3. Do the agent hand-driven walks to check it all and record issues/things that are incomplete/not
delivered fully/etc 4. Loop back to 1. Continue the loop until everything is verifiably delivered (to the extent
that you and agents can do that - some things may only be possible for me to check, but I think you can also
include 'feel' and vibe checks)". "Do it as efficiently as possible, e.g. one 'walk' could test multiple things
... you definitely shouldn't have to shut down the machine or start a new game or whatever for every walk."

On the tick: "keep that up during that loop as well, as I can imagine it could very easily become inefficient or
low quality by accident so you'll need to be really on it."

The rule, for this session's work on #118:
- An item counts as delivered when an agent has judged it by eye in the deployed game, from beside the thing (the
  console moves the walker there; only the last few steps and the act are by play), with a capture, on a walk sheet;
  feel is judged too and marked as the walker's impression.
- A walk is a route that checks many items in one loaded game; the walker moves and sets the hour by console.
- No scripted route, no automatic verdict on a capture, no pass computed from state where an eye can look. The console
  also passes blocks, written on the row, and reads what the eye cannot see (a lock, an owner); dialogue and
  directions are proven off the game.
- Build-time records checks stay a gate on the build and are never evidence of delivery in the game.
- The play machine is used only when the owner is not streaming.

## 2026-12-03 (#118, in session): the lead missed what was obvious in agents' stills

The lead reported two new Helstrom rooms as reading well. The owner looked at the same stills: "use your judgment
more effectively on all of these. I mean look at it. There is an outdoor campfire in the middle of an indoor room,
and a cook pot floating in the air I think? And look at the walls - what are these weird flat green or red
textures/paint? These are just two small examples of types of things that are immediately obvious to me and that
you missed. There are likely many others. What can you change in your process or our rules or whatever so that you
will always notice things that would be obvious to me, including but also far beyond these two sorts of examples?"

The cause: the lead read each still against its brief (is the hearth there, is the counter stocked) and against
the agent's account, and never read it as a stranger would. The rule, in the place-look skill ("The cold look")
and in tooling/lead-guidance.md ("Looking at a picture"): a picture is described cold, thing by thing and surface
by surface, before it is judged against anything; each thing is asked whether it would be here, what holds it up,
what it is made of, whether it is in use, its scale and its light; an agent's explanation of an oddity is a claim
to check; a reader that has seen no brief reads every still that stands behind a report; the same for captures
from the game on the walks.

## 2026-12-03: no plain single-colour walls

Shown the Stew Pot in the real game (the first still from the bench), whose walls are orange glazed plaster between
timber posts, the owner ruled: "I strongly do not like the plain orange, and would not like a plain single colour of
any colour."

The rule, for every room and building of every place: no wall, floor or ceiling shows an open field of one plain
colour. A room takes a plan whose shell is boards, timber, cracked mud, reed or root; where the right plan has glazed
or plastered panels, each is faced as a builder of the town would face it (plank walling, woven reed or mat panels,
hides, nets, shelves, hangings), varied from room to room. It is a row of `newworld/places/rulings.jsonl`
(`no-plain-single-colour-surfaces`).

## 2026-12-03: the owner should not have to find each room's faults

Of the same still the owner pointed out a large basin on a chair seat, which the lead had missed: "I cannot be
constantly directing you and doing all these detailed checks on every room, I don't have the time, I need you to be
better."

The cause: the still was read whole. Read as six enlarged tiles it showed twelve faults. The rule, in the place-look
skill ("The cold look") and tooling/lead-guidance.md: every judged still is read tile by tile (which stills are taken of furnishing and dressing: 2026-12-25, delivery), with a written list
of each thing and what it rests on; a room is read from three views; the lists go with the stills at hand-over; the
lead sends the owner no still it has not read that way; a fault is never excused as a leftover without proof.

## 2026-12-03: agents do the owner's walk checks where they can

The owner, in session: "This agent hand driven walk thing seems to work quite well. Plan to use it to do as many of
my walk checks as possible as well please. But reflect as it goes along, is it working, is it getting bogged down,
is it too buggy? If so you can stop it at some point and give me the remaining walk checks to do instead."

- Every open owner walk check is first tried by an agent's hand-driven walk, its stills read by an inspector.
- The lead judges at each session whether the walks are working (checks settled per hour, tool faults per session,
  stills that had to be retaken); when they bog down it stops them and posts the remaining checks to the owner.
- A check only a person can judge (feel, sound balance, taste) still goes to him, said plainly as such.

## 2026-12-03: a door out into the open world says "Argonia"

The owner, in session, on the doors of Helstrom's rooms reading "Black Marsh (Argonia)": "Inner doors should just say
Argonia (for situations where skyrim's say Skyrim)."

- The mainland world's name is "Argonia" (`newworld/sources/worldspaces.json`, `NewWorld.cs`), so a door out of a room
  in a place of the open world reads "Argonia", as a Riverwood door reads "Skyrim".
- How Skyrim does it: a door out reads the name of the world it leads to. The five walled cities are worlds of their
  own, so their doors read "Whiterun", "Solitude", "Markarth", "Riften", "Windhelm"; every town and village in the
  open world reads "Skyrim". Our places stand in the open world, so they read "Argonia"; the isles read their own names.

## 2026-12-03: a city's doors read the city's name; walks cover every place and every open check

The owner, in session:

- On the lead's claim that a Helstrom door could only read "Helstrom" if Helstrom were a walled world of its own:
  "are you sure? Surely you can find some way to make it read Helstrom without this?" So a city's doors read the
  city's name, by the cheapest sure way that is not a separate world; every other place's doors read "Argonia".
- "Agents walks - have you done these for the other drafted places? Not just doing them for Helstrom right?" Agent
  walks are done for every drafted place, not for the place in work alone.
- The goal on #118 is the 55 points and also "the hand-driven agent walks for all of my outstanding checks as well
  (and anything that needs checking as a result of the work you're doing on the 55 things), reporting any issues,
  fixing, and looping until everything is complete."

## 2026-12-03: what the walks teach goes into the place skills

The owner, in session: "all of the feedback and improvements and fixes you figure out from doing all these walks
should be used to improve the network/system of places building skills (can add more to it as well if sensible to
do so) such that we maximise our chances of building future cities (and other place types) to a high standard first
time, without having to go through tonnes of iterations like Helstrom has. Bear in mind that different cities may
require different amounts of adaptation from the source place, Helstrom has required a *lot* as the source place
wasn't very high quality, others may require relatively little."

- Every fault class a walk finds, and its cure, is written into the place skill that owns it, as the clean recipe.
- A new skill is added where no skill owns the work (the design of a city as a city in a game; the agent's walk of a
  place in the game).
- The recipes scale with the source: a place's plan judges its source's quality first and sizes the adaptation to it.

## 2026-12-03: faults are rows; each fault class is caught earlier

The owner, in session: "What I want is loops that use agent hand driven walks to test and iterate/fix things that
would otherwise be my in game walks, as much as possible, and as efficiently as possible at every level". When the
play machine is updated and walked is the loop (Working with the owner, "The loop", 2026-12-07 and 2026-12-08).

- **A fault is a row, and a re-check is one still.** Each fault is kept with the spot and heading it was seen from,
  where the walker starts to re-check its cure with one still: it moves until the thing is framed, records the still
  it judged by, and never walks the place again.
- **Each fault class is caught earlier next time.** Whatever the game showed that a record or the studio could have
  shown gets a check there (a test, a place check, the studio drawing what the game draws), so the machine is kept
  for what only the game can show.

## 2026-12-03: windows, inside and out

The owner, in session: "with interiors and exteriors don't forget about windows!"

- A building's outside and its room agree on windows: where the outside shows a window or an opening, the room has
  one on that wall, and a room's window has its opening outside.
- A room's daylight has a cause the player can see: a window, a smoke hole, a door. As Skyrim does it, a room's
  window is a lit pane in the wall, not the sky let in.
- A house without a single opening is judged: a dwelling wants a window or a smoke hole unless its kind (a mud dome,
  a root cave) honestly has none.

## 2026-12-03: hanging signs, the swaying option too

"Yes please try that option too and compare" (the owner, in the session, on a sign that hangs from a fixing and
sways as Skyrim's own signs do). Both are built: the still copy (on main) and a hinged copy made the way Skyrim's
hanging signs are made; one sign of each stands at Jal-Veesa for a walk to capture, and he compares the two.

## 2026-12-04: populations, disk, estimates, the guards' gear

The owner, in session.

- **Populations are rebased on Skyrim's.** "11 people feels like way too many for a place this size anyway, just
  like at Ashgate landing, it feels like you are putting too many people in small places generally, rebase against
  Skyrim populations (measure from all Skyrim places by type)." Every kind of place's ceiling of people is the
  measured count of Skyrim's places of that kind; a cast over its kind's range loses people until it fits; the
  number under it is the designed cast (2026-12-19).
- **A camp of guards and workers is built as Skyrim builds such a camp.** Of Karsh-Naal's five hostile guards among
  six calm workers: "Is that going to feel kind of weird? What does Skyrim do for camps like this?" The answer is
  measured from Skyrim's own mixed camps and Karsh-Naal follows it.
- **Disk: cut the bloat at its source before buying storage.** "The main thing is we should cut out sources of
  *unnecessary* bloat rather than just throw more money at storage. If we genuinely do need more storage though
  then fine." Clearing by hand is cheap and is no reason to grow the volume; the volume grows only when what is
  needed does not fit after the rubbish is gone.
- **No guessed times.** "Do not guess any times. You have detailed time logs from all past work. Don't guess,
  measure and extrapolate logically." And on 2026-12-08, of an agent's "half a day of tool work": "never guess stuff
  like this, you are awful at estimating times". No guessed durations from the lead or any agent: an estimate is
  computed from the time logs and job logs, with the arithmetic shown, or none is given.
- **The guards keep the working cuirass.** "Guards yes obviously don't revert back to the broken gear."
- **Sign posts stand his way everywhere.** Asked whether a sign post is the wrong way round, and told that Skyrim's
  own inn signs stand with the post away from the building and the arm reaching back to the wall: "Do the signs my
  way everywhere." A free-standing sign post has its upright by the building and its arm projecting out toward the
  street, in every place.
- **Old session transcripts go.** "Claude transcripts - yes delete the older than a week ones, always."
- **A dashboard of time and projection.** Every couple of hours the time spent and the projection are recomputed
  from the logs and shown on one page: time so far, time left with a range, progress over time carried forward to
  the projected finish, and how the estimates themselves have moved, which also feeds the estimate's confidence.
- **The tick watches the big picture too.** "You also need to be somehow tracking whether agents are creating new
  faults by 'curing' other things, at a big picture level, and therefore tracking whether they are actually making
  progress Vs going in slow circles, and proactively break them out of those bad patterns to ensure progress. Do
  this as part of your regular efficiency/quality tick." Every fault has an origin (made by a cure, missed before,
  or new scope), the ledger reports each place's churn, and the tick breaks a circling place's pattern by
  replacement ([tick](../tooling/tick.md)).
- **Signposts at road junctions.** "we need signposts between places at road junctions. Don't think that's in the
  plan anywhere. Add to your goal, record as a comment on the issue." Item 56 of #118: at each junction of the
  world's roads a signpost with an arm for each way out, naming the next place, by Skyrim's own rule.

- **Stills on the dashboard and the Atlas** (owner, in session, 2026-12-04): "for each place, a few of the latest best and worst looking stills, updated each time new ones land. To include an overall view of the place obliquely from the air … as well as from walking level. Include these in the Atlas as well for built places … pins on bits of it that there are recent stills for, and I can click on them to bring them up." Item 57 of #118.

- **A check never judges the wrong build; landings are right first time** (owner, in session, 2026-12-04): of walk 3 judging an old plugin: "this is unacceptable waste. Make this never happen again." Of landings refused five times: "Can't you make them be right first time somehow … sort this bottleneck out properly." Essential tool fixes and faults we find count as work found, never as scope he added. The whole walk at the end is dropped: "unnecessary."

- **Agent walks judge in 3D** (owner, in session, 2026-12-04): "are they looking at things from multiple angles and positions? … may be ruling things as faults when actually they're fine and just look wrong from one angle, and conversely some things may be fine from one angle but bad from another. They should use their judgment to decide how many stills (1 or more) from how many angles they need to judge properly in 3D." A flat sign needs one still; anything with depth is judged from at least two directions about 90 degrees apart, and once from low or above where height matters; a fault opens only when a second angle agrees; a cure is seen only when no angle shows it; a ledger row lists all its stills.
- **Arriving on a ship's deck facing its mast is expected** (owner, in session, 2026-12-04): of Ashgate Landing's barge, where the player comes out of the hold facing the mainmast at arm's length with the hatch rail across the view: "This one is fine btw for coming out of the barge hold, it's what I'd expect to see". Such an arrival is not a fault (Ashgate F008 marked not-a-fault). The hold's own first view, a wall corner, stays open until seen fine from two angles.
- **Walks and re-checks are hand-driven by an agent, never a blind script** (owner, in session, 2026-12-04): "don't drift into any blind script stuff as part of the checks, we want it to be hand-driven by agents throughout"; "walks must be agent hand-driven! And not done by blind script". The rule: no bulk or scripted still-taking in any check, re-checks included; a row's recorded stands are where the walking agent starts, and it moves and looks by hand between every still. The batch still-taker (tools/ingame/batch.py) was removed.
- **A wall's texture is judged from where a walker sees the wall whole** (owner, #118, 2026-12-04): of Helstrom's Causeway Watch outside wall, which a walk row (F031) called a flat olive field printed with log-end discs: "this looks fine to me? The capture is just close up". A surface is never called flat or wrong from a close-up at a door; step back and look again before opening a row. Recorded in `newworld/places/helstrom/rulings.jsonl` (close-up-texture); F031 is not a fault.
- **A place's story is not boring and is deep in its own lore** (owner, #119, 2026-12-04): of Helstrom's first city design: "in terms of the 'story' of Helstrom and its conflicts, it is boring and doesn't feel very lore consistent. Do a deeper dive into the lore and vibe of Helstrom as a place. Read our quest and story writing rules and skills. Read our main quest story overall ... Don't copy it for Helstrom's story, obviously, but it should be complementary." The rule: before a place's conflicts are written, its lore page, its region's and the topic pages are read whole, with the quest rules and the main plot; the story grows out of what the lore says of that place and no other, complements the main quest without copying it, and fits the buildings and people already planned so that changes are cheap. Helstrom's replanned story was withdrawn by the owner the next day and is a parked draft (the ruling of 2026-12-05 below).
- **A place's most notable building is described inside** (owner, #119, 2026-12-04): of the same design: "It also says nothing about what's actually in the Xanmeer despite the fact that it will be the city's most notable building." The rule: a place's design says what is inside its most notable building, room by room, as a player meets it. Helstrom's Xanmeer is described as built in the city's design table (newworld/places/helstrom/design.md, row 45).
- **Helstrom's central story and side quests are withdrawn for now** (owner, in session, 2026-12-05): "Helstrom: ditch the central tension and story for now. We will come back to it later, as well as side quests. Keep everything else that makes it feel alive but we will properly author its stories and quests further down the line". The rule: a place is built as a living place (its quarters, trades, hours, hearths, housing and things to find) without a central story or side quests of its own until the owner authors them; a drafted story is a parked draft, never the world's truth, a promise or a brief. Helstrom's parked draft is `story/design/quests/lines/helstrom.md`; its place notes, design table and promise list state none of it.
- **The LOD is built once, at the very end** (owner, in session, 2026-12-05): "I also think there is little point in doing LOD until genuinely right at the end, i.e. once that done line is pretty much at the finish, because it is super slow and you will just have to keep redoing it every time something that has a distant model changes". The rule: no LOD build until the walks are done and place changes have stopped; one LOD at the very end; a stale LOD never holds a deploy or a walk. In the skill `world-lod` and docs/PLAN.md.
- **Helstrom's Xanmeer is the city's seat, planned with the whole city** (owner, in session, 2026-12-05): "It feels like it should be an important seat of power building, or something other major thing like one of Vivec's cantons, and/or play some general important role in the lore of the city and in the player's journey/experience of the game (like the Jarl's seats in Skyrim). We will add side quests later but I want it integrated in the city properly from now"; "consider as part of the overall holistic city design ... perhaps the Toh-Reel Ka themselves should be based there rather than in some random mud huts". The rule: a city's great building is its seat, with people, hours and services, planned as part of the whole city's design (what moves to it and what that leaves); the plan is in newworld/places/helstrom/design.md, "The Xanmeer: the city's seat". The suggestion on the Toh-Reel-Ka is taken for the handler's work under her cover (the Runners' Room) and not for anything that names the order; the main quest's meetings move there by the quest lane.
- **A village's sick Hist named in talk is sick in that village in the game** (owner, in session, 2026-12-05): of the planned later hearings in Helstrom's Xanmeer changing as the main quest's Hist sickness worsens: "the actual trees in the actual villages they say they are from will need to fall sick in game as well as the main quest progresses to fit with this. Bake this into the plan somewhere so it will get picked up without me remembering." The rule: any hearing, talk, rumour or journal line that names a village's sick Hist is true of the built game: that village's own tree is built as a sick state of that place, falls sick at the main-quest stage the line speaks from, and no line speaks before it. The schedule is `story/data/sick-hist-schedule.jsonl`; each such line is a row in `story/data/sick-hist-lines.jsonl`; `tools/places/sick_hist.py` (tested by `tools/tests/test_sick_hist.py`) fails on a break. In docs/phases/nw-10-implement-major-quests.md, the skills place-story, talk-write, dialogue-write and quest-write, and the parked Helstrom draft.
- **Fog, mist and haze stay as they are, everywhere** (owner, in session, 2026-12-05): of Teel-Fen Weir's walk row F003, whose text called "white fog at midday" a fault: "The fog here is fine, it looks nicely like steamy jungle mist/humidity to me. I like the fog/mist/haze everywhere as it currently is". The rule: fog, mist and haze are never a fault in any place; none is recorded, cured or shown under a still to fix. The fog clause of F003 (the rest of the row, the flat green slab, the two people overlapping and the bare sand, stays open) is dropped from the progress page captions by `plain()` in `tools/newworld/stills.py`, which drops any clause naming fog, mist or haze.
- **The proving ground's looks are never fixed or walked** (owner, in session, 2026-12-05): "don't worry about fixing the visuals for the proving ground as it is only a temporary place anyway. The walks at the proving ground I think should be about doing the proving itself right? I.e. running the in game test things to test out the quest blocks and connections? This should be hand driven by agents, with log outputs and in-game visuals inspected for results, looped until all the blocks work as you want them to so we can be confident that we can build quests out of them". The rule: The proving ground's looks are never fixed or walked (a temporary place); a station is made only to narrow down a fault a quest walk found and could not explain (2026-12-07), and an agent hand-drives that station in game, reads the logs and the screen for each result, and loops cure-and-retry until it passes. A hand check is never a gate. Rows about how it looks (road paint, LOD, door names, dressing) are closed not-a-fault; rows about a block, a quest thing or a connection not working stay. In docs/design/blocks.md, block-test.md and agent-walks.md.
- **Discs are for trades, banners for factions; no town has a mark of its own** (owner, in session, 2026-12-05): "I can confirm they *are* the spiral. We don't have specific markers or banners per town. Discs are for trade signs, banners are for factions (and some banners for trade signs too)." Of the two spiral discs on Jal-Veesa's north gate, placed as the town's mark. The rule: a woven disc is a trade's sign, hung at that trade's door or stall; a banner is a faction's, hung where that faction runs the place (some banners are trade signs too); no disc or banner is placed as a town's or place's own mark; the held spiral disc (`ArgonianLakeHouse.esl:000010`) stands for no trade and is not hung. Place-dressing "Banners and signs" and town-approaches say so.
- **A walkway end over a sand heap takes a short plank steps piece; the ground stays** (owner, in session, 2026-12-05): of Jal-Veesa's walk row F022: "on jal veesa and the sand heap issue - it is actually fine as it is basically. And the bench next to it. Just add a short plank steps piece leading up onto the walkway (sunk in the ground so it's top edge snaps cleanly onto the deck). Do the same for this sort of thing in future too". Where ground meets a walkway or deck end, a short plank steps piece of the place's own kit is sunk so its top edge meets the deck; the ground is not regraded for it.
- **A small banner or cloth sign hanging flat on a wall is fine** (owner, in session, 2026-12-05): of a walk-film frame captioned "The town's gate marks are easy to find now, but the elders' banner on the upper walk is still a small dark cloth flat on a wall that you only see face on. That part of the banner fault is still open." (a hut wall with a small cloth sign hanging flat beside a door): "Re this, this kind of thing is fine". The lead's reading: a small banner or cloth sign hanging flat on a wall is fine and is not a fault; no row, caption or cure names its size, darkness or flatness. Jal-Veesa F026 is not-a-fault; the elders' banner rehung on a rod today stays. Indexed as S-small-flat-banner-is-fine; every place in `newworld/places/rulings.jsonl`.
- **No second paper playtest after dialogue; written lines are checked against their intents** (owner, session, 2026-12-05): of the paper playtest after a quest's dialogue is written: "It's not necessary. The playtest has already been done with the gist of the dialogue in, so as long as the written dialogue delivers what the gist intended, then this will be fine". The rule: the paper playtest runs on the designed record, whose topics' intents stand for their lines (moment 1), and on the built plugin (moment 3); there is no playtest of the written dialogue. In its place the writer checks every topic's written lines against the topic's intent and the facts the stage's information plan needs the player to learn there, one row per topic (topic, intent, delivered yes or no, what is missing); a "no" goes back to the writer. In the skills quest-system, quest-playtest and dialogue-write, and in story/design/owner-bar.md.
- **People differ as Morrowind's do; lines are not squashed** (owner, session, 2026-12-05): "I definitely do want the stuff about different people having recognizable personalities. Not caricatures per se, but across our people and across our places we want a range of personalities. Some of them, a small number, can be extreme. ... I don't want everybody to always speak in short plain lines because then they'll always just sound the same ... one of the issues with AI writing is that it's often too short ... too concise, and then it ends up being really confusing and hard to read." Each person's sheet holds situation, attitude, what they care about and register; reply length follows Morrowind's measured range for its kind (dialogue-write, "Who a person is" and "Length by kind").
- **No gimmicks in dialogue** (owner, session, 2026-12-05): "Be very careful with these, as they can quickly become kind of stupid and gimmicky ... made somebody say 'my friend' in every single sentence ... I just don't think Morrowind ever did this sort of thing ... I want our overall dialogue to feel like Morrowind's, basically. Or maybe also like Skyrim's ... It's like corny AI rubbish." No trait scales, habits, pet subjects or catchphrases; `personality gimmicks` checks.
- **No check rewards telling a person from a few lines** (owner, session, 2026-12-05): "If you have to be able to tell what somebody's personality is ... concretely from one thing they say ... or even just three things they say ... that feels like it might push it in quite a gimmicky caricature direction". The writer reads its person's talk in order and asks whether they sound like everyone else and whether anything reads as a gimmick; `personality gimmicks` and `lint.py --phrases` count what code can (no reader since 2026-12-20).
- **A debt of work is counted in days, never months** (owner, in session, 2026-12-05): "'Months owed' should always be days owed; months sounds silly, it's not granular enough." Said of the Owing (the cutters at Ashgate Landing "count the months they still owe"; a gang-master marks bundles short and adds "a week more"). The rule: the Owing and any debt of work is counted in days everywhere it is said (lore, story, quest records, places, people, talk); a nushmeeko is one day of owed work; a number is said as a person would say it, rounded (four months became a hundred days), exact only where that matters to the speaker and given only where it is needed, keeping people's debts in proportion; calendar months, seasons, ages and how long ago something happened stay as they are. In story/lore/topics/labour-and-bondage.md, story/design/owner-bar.md and the dialogue linter's B26 (`.claude/skills/dialogue-write/bans.yaml`, tested by `tools/tests/test_dialogue_lint_owing.py`).
- **An answer on screen is one or two subtitle lines at a time** (owner, in session, 2026-12-05): "the Morrowind dialogue UI was very different, so it could fit a lot more text on screen at once … for ours, you would need to split a big chunk or wall of text out … 1 or 2 lines that come up at a time, like how Skyrim does it". The rule: an answer is built as several responses of one or two subtitle lines each, cut at sentence ends, never one wall of text. In story/design/owner-bar.md.
- **No arbitrary caps; measure and manage** (owner, in session, 2026-12-05): of "a limit of two heavy jobs at a time": "arbitrary cap. Never do this. Measure and manage properly". The rule: a limit on jobs, sizes or counts is derived from a measurement (memory, time, disk, what the machine was seen to bear) and stated with that measurement; never a round number chosen by feel.
- **Where the record and the built place disagree, the record gives way** (owner, in session, 2026-12-05): of Teel-Fen Weir's promise of five Veesa-Teeleel against the three people built: "can we safely just change the record whilst delivering the quest's core needs? If so we should always do that as it's much cheaper than changing what's built". The rule: Where a record and a built place disagree and what is built meets the quests' core needs, the record gives way, changed everywhere it is said; what is built changes only when a quest's core need cannot be met otherwise. Teel-Fen's promise p14 and its place note now say three (Hulzeeth, Paa-shei and Heem-Jasa); MN03 needs only Heem-Jasa. In docs/design/consistency.md.
- **A change joins main on its first lane check; lanes land themselves; main is checked after** (owner, #117,
  2026-12-05; chat, 2026-12-19): "'Landing' has been the bottleneck before as well … It's always just to do with bad
  process. You really need to sort this out. You have my clearance to do absolutely whatever is necessary, including
  overturning earlier rules or rulings related to process, to clear this bottleneck." And: "I have heard this kind of
  thing from you over and over and over. Agents should not be having to 'attempt' to 'land' things multiple times.
  This is basic. Sort out this workflow." A lane lands with `tooling/land.sh` once its lane check is green; no
  queue; the shared test's table (`tooling/ready_build.sh`) judges main after. The lane check judges only what the
  branch changed (a place's changed rows and the rules they reach, `tools/places/lanecheck.py`, the command a place
  agent also runs after each hand change); a finding main already has is printed apart as main's and never blocks; no
  whole-place build or check comes before landing. Whoever moves main cures what it reddens (a world run levels the
  places it moved; a quest text change rewrites the promise rows that say it). A lane's second red of a day is owed
  at the tick with its cause. Overrules the earlier rules that the lead lands lanes one at a time through a queue,
  that a landing builds or checks places, and that a place change lands only after its whole built check.
- **At each projection tick the lead finds and removes whatever holds the done line flat** (owner, in session, 2026-12-05): "on each of the 2 hourly time measurement and estimation ticks, after the calculations have been done, look at the data behind the 'done' line. If it is not going up as it should be (e.g. it's been flat or very slowly rising), figure out why, identify the bottleneck and fix it. I was doing this job before (e.g. when I asked you to overhaul the 'landing' bottleneck). I want you to do it for me now. Do not guess. You have complete authority to totally overhaul or rewrite any test suites, gates, deploy process, landing processes or any other process equivalents to those things. You know the outcomes I want, those remain the same". The rule: at every two-hourly projection tick the lead, after recomputing, reads the done counts and hours per category in `docs/projection-history.jsonl` against the rows two and four hours back; where done is flat or rising slowly it finds the cause by measurement (never a guess), names the one bottleneck with its numbers, and replaces the process at its root in that tick, with full authority over test suites, gates, the deploy process and landing; it also checks that finished work is being counted. The cron and its prompt are in `tooling/projection-tick.md`. Indexed as F-projection-tick-fixes-flat-done.

- **Nesh-Deeka is in charge of the city's runners, in the Runners' Room** (owner, in session, 2026-12-05): of her cover as the assembly's tally-keeper in the Tally Room, "AI agents seem to be obsessed with bureaucracy and tallies and roles… It is not at all black marsh in vibe"; to the lead's proposal that she be in charge of the city's runners, "Yes to the Runner Room thing. She'll need some dialogue topics you can ask about as well, for her to either uphold the cover story (if you haven't gotten to her in the main quest yet) or explain the 'Runner Room' name and cover story to you if you have joined the toh-reel-kah." The rule: her cover is being in charge of the city's runners (who carry word and small loads between Helstrom and the towns) in the Runners' Room behind the Xanmeer's throne, said so everywhere; her topics, shown by gate on Toh-Reel-Ka membership, uphold the cover before the player joins and explain the name and the cover after. In story/design/owner-bar.md (Writing: not bureaucratic), Helstrom's rulings.jsonl and MN05.
- **The opening offers one topic at a time** (owner, session, 2026-12-05): "Okeeh initial new game topics first needs to just be the one about your name, then your trade, then unlock the others". The rule: at a new game the race, face and body screen comes first with no name asked, and Okeeh then offers only the name topic, which opens the name entry alone; then only the trade topic and its answers; once the trade is picked, her other topics (Where am I, Who are you, the Owing, a Hist, Jal-Veesa) open, by the quest form's gates on MN01's stages. The lead's reading, labelled as his: a first conversation that sets the character up offers one topic at a time. In story/design/owner-bar.md (People and talk) and MN01. His words (chat, 2026-12-07): "it should just come up with the race picker and face and body creation screen first, like normal, but then not ask you for your name, and then you only get named when you speak to Okeeh".
- **The world's plants are a fixed base beside the ground** (the lead, for the owner under his order of 2026-12-05 to make decisions for him, his to overrule; 2026-12-06): his words on plant edits, "it would be madness to re-place everything else", and his rule for the ground, "a fixed base, never regenerated unless the owner asks, every change a local patch". A change to the road verges re-placed every plant of the province on 2026-12-06 and moved 756 of the 1,436 world plants round Helstrom. The rule: the placement as it stood at 00:22 that night is pinned with the ground (`newworld/sources/ground_base.json`); the `place` stage never runs again unless he asks; a changed placement rule reaches the world only in the cells a row of `newworld/sources/flora_patches.jsonl` names, by the `flora-patch` stage, which prints each cell's things kept, added and removed before it writes. In the world-build skill.
- **A creature's borrowed race is a fault only where it is really jarring** (owner, in session, 2026-12-06): of the Black Marsh crocodiles, "they are basically reskins of wolves - they run around and move like wolves and even bark and howl like them"; then "They're only a problem if the behaviour and sounds will be really jarring like with the crocodiles. If the behaviour and sounds look and sound enough like the animal then it's fine", and "Don't bring me nexus candidates just sort it all out yourself." The rule: a mod's creature that wears a vanilla race is judged by whether that race's gait and voice are really jarring for the animal; a jarring one is replaced by a proper version in a mod we hold, else by our own record change (a fitting vanilla race, or its sounds swapped or silenced), a new mod only by the normal sourcing rules; the fine ones go on the ecology check's allow list (`BORROWED_RACE_ALLOWED`, tools/newworld/ecology/anim_audit.py) with a one-line reason; no candidate lists for him. Done 2026-12-06: crocodile and wamasu (wolf race), marsh turtle and haj mota (mammoth race), tree viper (chaurus race) moved to Here There Be Monsters' own-race creatures; lizards (skeever), big cats (sabre cat), forest spiders (frostbite spider) and forest guardians (flame atronach) kept.
- **Out of the barge hold at Ashgate the first person met is Dralin** (owner, in session via the lead, 2026-12-06): "Ashgate - looks like the first thing you see when you come out of the hold is hara jeel. That makes it seem like they should be part of the opening, but they're not, they're a random side character, so they should be somewhere else. The first person you should encounter after leaving the hold should be Dralin." Done: Dralin Uveran's day stop from 9 to 15 is on the landing at the jetty's land end, where MN01 already sets his speaks-first spot, and his afternoon from 15 to 19 is by his hut, where the road scene with Naa-wulm plays. Hara-Jeel's day stop stays aboard (she sleeps in the hold, and a ship's people keep to their side of the gangway) but moves from the deck between the hold door and the gangway to the bow, behind a player who steps out facing the gangway.
- **No quest creatures by Ashgate's landing** (owner, in session, 2026-12-06): of main quest 1's two mudcrabs on the river bank below the landing and its young crocodile, "Yeah just edit this out and leave the mudcrabs and crocodile further away (which I think was already done) so you don't get attacked in the camp or by the landing". The rule: MN01 places no creature of its own at Ashgate Landing (outpost-m13-m65); its cast, placements, the place's promise and its record's dangers note no longer name them; the world's wild creatures are the only ones about, and none stands where it can reach the camp, the landing or anyone on them. In Ashgate's rulings.jsonl and MN01.
- **The opening's spells come from our magic plan** (owner, in session, 2026-12-06): "The spells you get for naming magic skills or choosing a profession for magic skills in the opening: these should ideally be low level spells from our magic plan - I.e. not just generic 'flames' and healing or whatever, but from the list of more Argonian relevant magics that we've authored. Part of immersing you in the world immediately". The rule: Each school's opening spell (MN01, a trade or a named magic skill; newworld/story/data/opening-school-spells.yaml) is the magic plan's native Novice spell of that school where the plan authors or adopts one (Sludge for Destruction, Conjure Mudcrab for Conjuration), never a generic Skyrim spell when a plan spell fits; where the plan has no native Novice spell of a school, Skyrim's novice spell on the plan's native list stands, with the reason in the table. Alteration takes Lesser Swift Swim, the Novice step authored of the plan's native water line (Swift Swim is Apprentice); Illusion (Clairvoyance) and Restoration (Healing) keep Skyrim's, which are on the plan's native lists at Novice; Sparks stays Dralin's tome.
- **Core exchange first** (owner, session, 2026-12-06): "Like with Okeeh, some of dralin's topics should be in sequence, with the general ones only unlocked when you've been through the core sequence first. What other dialogue should be like that during quests too? Key shape to get right across currently authored quests and going forward. Am sure Skyrim does it". The rule: Core exchange first: while a person's core exchange of a quest is open (a first meeting the quest stages, the naming, the offer, the choice, the report back), that person offers only its topics, each step opening the next; their general topics, other quests' topics, place talk and rumours return when the stage moves on. Written as core: true on the record's topics; the compiler refuses a general topic at a core stage; the builder (CoreHolds) holds every other player-chosen response of the person by GetStage != n. Skyrim's Blocking branches do the same (728 in 249 quests). In story/design/owner-bar.md (People and talk), docs/design/quest-form.md, blocks.md, quest-write and MN01 to MN05.
- **Whoever would take the initiative leads** (owner, session, 2026-12-06): "Dralin's 'talk first' greeting seems to just say 'yes, Sera' then give you a topic for 'I came off the barge'. This feels odd. If someone is talking first to you then they should be leading the conversation. He should recognise you and be talking to you, not waiting for you to prompt him and tell him you came from the barge. generally, people who you would expect to be taking the initiative in the conversation (through quests or sometimes for other reasons I guess) should do so". The rule: Whoever the player expects to take the initiative leads: a person who speaks first says their own opening line (they know the player and say what they came to say) as the start topic of a Blocking branch, never copied as a topic the player starts or under a greeting (speaks-first-leads); anyone else who leads (one who sent for the player, one the player is brought before, a guard who stops them, one reacting to what the player did) opens with a greeting gated to that stage, which the player's first prompt answers. In story/design/owner-bar.md (People and talk), quest-form.md, blocks.md, quest-write and MN01, MN02, MN04.
- **Quest topics head the menu** (from the owner's walk of MN02, reported by the lead, 2026-12-06): (walk of MN02, reported by the lead) quest topics listed after the four place topics, so the menu must be scrolled to find them. The rule: A quest's topics head the dialogue menu: quest topics at topic priority 60, place talk and rumours at 40, as Skyrim's quest-line topics (50 to 99) sit above its town talk (30 to 40). In quest-form.md.
- **Hostile guards attack on sight** (owner, session, 2026-12-06, of MN04 at Karsh-Naal Camp): "They should attack on sight. If they 'see you at the pouch' it means you were sneaking and then have been seen. I.e. they attack on sight: they couldn't see you, then they do, then they attack you." Nothing changes in the camp or the quest; MN04's record and walk plan say it so.
- **Guards never speak of a Jarl** (owner, chat, 2026-12-06): "I noticed guards saying 'by order of the Jarl, stop right there'". The rule: Our guards never speak Skyrim's guard talk: no Jarl, hold, Thane or Skyrim. Their arrest exchange and shouts are our own (ArgoniaNWPlaces CrimeTalk, as Dragonborn gives Solstheim's guards their own quest and dialogue faction), worded by the place's law (the guards belong to whoever rules the place, and their lines and whom they answer to follow from it, 2026-12-07): native places the Owing under the elders, foreign places the Archwardens' cells; guards are never in GuardDialogueFaction nor of a GuardVoiceTypes voice; the place check (guard_talk_problems) and tools/tests/test_arrest_talk.py fail otherwise.
- **Quests can be finished by directions alone** (owner, chat, 2026-12-06): "Throughout, it must be theoretically possible to complete all quests by following people's directions (which should get recorded in the journal), plus standard wayfinding things like road signs and in-game fast travel network, rather than just blindly following the quest markers. [...] when you're sent somewhere the quest giver just needs to tell you how to get there (if it's far away this should include fast travel option - like boat from X to y then to z then follow the road north etc - and an on-foot option), and for that to be recorded in your journal, and to be correct against the actual game/world. [...] the location you're going to could be a dialogue topic with other relevant people who you might expect to know about the place, so you can get supplementary directions from them too. [...] some initial quest-giver directions could be like 'ask around in stormhold for rumours of a cave nearby. You may need to grease some palms' [...] Earlier rulings about Morrowind style directions still stand." The rule: every stage that sends the player to another place carries `sends`, told by the giver and written in the journal (a way on foot unless the line says why the player takes only the travel route; for a far place the travel network's way too), checked on paper by agents against the world's data, never walked in the game and never judged by a tool; a compass point is a broad brushstroke, alone only for something close; markers stay ([quest-form](design/quest-form.md), "Directions").
- **Ask around for a place** (owner, chat, 2026-12-06, same message): people who would know a quest's destination hold a topic about it with their own directions; a giver may name a town to ask in, where several people hint and tell on a Speech check or a bribe, the telling written in the journal ([blocks](design/blocks.md), "Ask around").
- **Player settings for markers, fast travel and cities** (owner, chat, 2026-12-06, #118): "Find out if there is some inbuilt setting for toggling quest markers on/off. Same for map-based fast travel. If not, implement one for each so I can try it out. ... The 8 major cities should be marked on the map from the start so you've got something to aim for, but also give me a setting to turn that off as well (I guess these should be 'MCM' settings or something? I'm not sure, you decide". The rule: the MCM page "Argonia" (MCM Helper, quest ARG_Settings) has three switches, the compass bar (off by default, below) being the fourth: quest markers (compass, map and floating; the compass itself stays) and the eight major cities on the map (Archon, Blackrose, Gideon, Helstrom, Lilmoth, Soulrest, Stormhold, Thorn: shown from the start, as Skyrim shows its hold capitals). Defaults: cities on, quest markers and the compass bar off. The map never offers fast travel and no switch turns it on (owner, #128, 2026-12-15: "Fast travel from map still comes up as an option ... I don't want it to come up as an option in the first place"); boats, rootworms and other paid passages work. A quest still gives a marker for every stage; the switch is the player's choice to hide them.
- **The compass bar starts off; a small dial shows the facing** (owner, chat, 2026-12-06, #118; the later ruling over "the compass is back on" of the walk of 2026-11-07): "I am planning for us to turn the top-of-screen compass bar off entirely in the HUD settings btw so make the game start for me with that as default. Are there any mods or anything in settings for base game or one of our existing mods for just a minimal compass type thing just to show what direction you're facing (in terms of compass directions)? That would be useful". The rule: the game starts with the compass bar off (the prefs stack.ps1 lays, and the Argonia page's fourth switch "Compass bar", default off). Neither the base game nor a mod we held had a heading-only readout, so Simple Compass Hud Widget (Dylbill, Nexus 66178, with Dylbills Papyrus Functions) shows a small dial whose needle gives the facing. Quest markers still show on the map and over the target. 2026-12-11, on the map markers: "no our game doesn't use the compass strip and we aren't planning the paper map any more. Only needs to read on the in game map" No paper map is planned and nothing is designed for the compass strip; a marker or icon need read only on the in-game map.
- **One command puts the work on the play machine; plain words for it** (owner, chat, 2026-12-06): "the language is annoying. 'A seal that lays whole' sounds like a seal laying an egg! Use plainer English." `tooling/update_play_machine.sh` builds what changed on main, checks it and copies it onto the machine in order, or changes nothing and names the faults; when it is run is the loop (2026-12-07, below). People read "the checked game files", "update the play machine" and "the game files check", never coined nouns ([process-history](design/process-history.md)).
- **Work is delivered and walked by agents; the path is designed once, in plain English** (owner, chat, 2026-12-06): "I don't care how you do it, what I care is that you deliver work and get it walked by agents on the play machine. I don't want that held up by any bad patterns or processes. Sort it out. It still looks like a weird patchwork to me. Don't be afraid to design again from the ground up." The path from a finished change to an agent walking it is one design ([process-history](design/process-history.md), at its top), with nothing a person must start or wait on by hand, and every word a person reads is plain English with no coined process nouns.
- **Never "names" as a verb of saying** (owner, chat, 2026-12-06): "ai agents overuse 'names', as in 'names the fault' or 'names the antagonist' or 'the villain is named' or using name in various other ways like this. Should use a variety of different constructions to express these sentiments instead." Never use "names", "named" or "naming" as the verb for saying, listing or pointing to something ("names the fault", "names the antagonist", "the villain is named", "named in the record"). Use a variety of other constructions, and vary them from one sentence to the next: says which, tells you who, points to, lists, shows, gives, calls it, introduces, mentions. A character having a name ("her name is Tsaxi-Rei", "a boatman named Aweeta") is fine; the tic is the verb. Prose linter B27 warns. Recorded in [owner-bar](../story/design/owner-bar.md), "Writing"; lint B27.
- **Plain English for everything the owner reads; no process words** (owner, chat, 2026-12-06): "I never know what build, land, lay, stage, deploy etc any of that I don't know what it means, use plain English for everything." In anything the owner reads (issue posts, plans, reports, documents, in-game text), use plain English for everything: the process words build, land, lay, stage, deploy, seal, gate, lane and preflight are replaced by what happens, in plain words ("put onto the play machine" for deploy; "checked and added to the main copy" for land; "the part of the world that was changed" for lane). He does not know what these words mean. Prose linter B28 warns, run with --owner-facing, and owner_inbox.py runs it on every post and comment. Recorded in [owner-bar](../story/design/owner-bar.md), "Writing"; lint B28.
- **Say "the game files", never "the build"** (owner, chat, 2026-12-06): "I don't know what 'the build' is either." In everything a person reads, "the build", "the checked build" and "the build check" become "the game files", "the checked game files" and "the game files check" ("the game files were made and checked", "making the game files stopped on a fault", "update the play machine"). Script names, flags and state paths keep their names. Prose linter B28 now says so; recorded in [owner-bar](../story/design/owner-bar.md), "Writing".
- **Quest walks carry the places' owed checks** (owner, chat, 2026-12-06): "Quest walks can do incidental place checks as well btw if there are any owed - they are walking in the places after all, and taking stills, so they might as well be checked for anything else they usefully can be at the same time. Just more efficient." Before a quest walk, each place on its route has its `STATE.md` in-game list and open fault rows read; those stills are taken on the way and recorded against the place's rows, and the walk queue entry lists the places (docs/design/agent-walks.md, "A quest's walk").
- **Agents know up front what their change is tested on** (owner, chat, 2026-12-06): "No set of game files has passed its test since 09:19?? ... That would be a crazy long time for nothing to pass. How do we give agents what they need to know up front so they can design their work to work first time rather than failing tests later and then finding out?" Agents are told before they start what their change will be tested on, by kind of change, in one plain sentence each with its one command (docs/design/what-your-change-is-tested-on.md); every red found only after a change reaches main becomes, the same day, a sentence on that page and a check an agent can run on its own change first.
- **Every red fixed teaches a skill** (owner, chat, 2026-12-08): "every time we have a test red and fix it, a skill should be updated to tell future agents how to prevent that red from happening in the first place so we avoid them in future." The rule: whoever fixes a test red also writes, in the skill that owns that kind of work, the clean-recipe line that would have kept the red from happening; a red found only after the change reached main is also a sentence on docs/design/what-your-change-is-tested-on.md with a check an agent can run first (2026-12-06, above).
- **Directions said in many shapes** (owner, chat, 2026-12-06, reading the directions of MN03 to MN05): "I can see a writing issue straight away - overuse of the 'a good walk'/'a fair walk' format. This is like the problem we had with 'I'm to' earlier. We need to have a wider variety of different ways of expressing this, not just one or two all of the same shape (and don't just swap for one other thing because then that will be overused instead). Check Morrowind and Skyrim for inspiration and phrases." The rule: Directions are said in many shapes, as Bethesda's givers say them: mostly by landmark and leg, distance words the exception; no one shape of saying distance or route is overused across a quest line or a place's people (a lint cap measured from Morrowind's own spread), and a replaced phrase is not swapped for one other.
- **Directions follow the journey as walked** (owner, chat, 2026-12-06, reading the directions of MN03 to MN05): "Agreed that these clearly need more landmarks. I am pretty sure I would miss it if I were just told 'a good walk east'. We need to be referencing specific landmarks and thinking through the journey step by step as the player will make it." The rule: Directions are written from the journey as walked, step by step: the leaving point, each turn or decision, what the walker crosses and passes in order (bridges, fords, streams and which way they run, forks and signposts, travel stops, built places in sight and the side of the road or water they stand on), and the arriving landmark; an undrafted place may be named as a landmark where it will be a good one (the entry on undrafted places).
- **The first trip to Helstrom is by rootworm only** (owner, chat, 2026-12-06, reading the directions of MN03 to MN05): "For the first Helstrom visit in the main quest, they shouldn't tell you the on foot directions, they should just tell you to take the rootworm because the overland route is too dangerous for you right now." The rule: The first trip to Helstrom in the main quest is told as the rootworm only, with the reason that the overland way is too dangerous for the player yet; a send may have a travel route only when its line says why (this replaces the rule that every send also tells a way on foot, where the two differ).
- **A name heard is a topic of the place's people** (owner, chat, 2026-12-06 and 2026-12-08): "Throughout, in cities and towns, if you ever hear someone's name in dialogue with someone, most other 'normal' people in the same place should gain a dialogue topic where you can ask them about who they are and where to find them. If they are linked to a hearing that has happened, the person could also tell you what they've heard about the outcome for that person, as a rumour." The rule: In cities and towns, once the player hears a person's name in dialogue (a quest sending him to them, or any talk), most other ordinary people of that place gain a topic about who that person is and where to find them, each in their own words; a few say they do not know; unnamed crowd people give the shortest pointing answer; where that person was in a hearing the player saw or missed, the answer may carry what they heard of its outcome for them, as a rumour. Checked by count per place and the building and way told existing. A person's topic opens while a quest sends the player to them or once their name has been said to the player, whichever comes first; where both apply, the quest's answer is said first.
- **Routes pieced together; a minor place by its major place** (owner, chat, 2026-12-06, reading the directions of MN03 to MN05): "'No road and no boat or rootworm link the whole way' - that rings alarm bells for me. It shouldn't only have options for 'fast travel whole way', 'road whole way', or off road walk. It should be able to piece together directions from a combination of things. E.g. road south to x, then from there a boat to y, then a boat to z, then ask around (or then walk east until you hit a river, then follow the river south, etc) that sort of thing, whatever combination makes most sense. When going to minor places near more major places (e.g. a cave near a city, a ruin near a town) I'd expect generally they'd direct you to the more major place and tell you to ask around (and we'd then need to make it so people in that place can give you directions). [...] we want variety with this remember, like sometimes you should have to speech/bribe people to get local directions, etc. I guess that's part of quest authoring." The rule: Routes are pieced together from whatever makes most sense: roads, boats, rootworms, rivers or coasts to follow, and walks between; a minor place near a major one is reached by sending the player to the major place and asking around there, where its people give the last stretch; some local directions need Speech or a bribe, varied across a quest line by the author.
- **No paces; a compass point is a broad brushstroke** (owner, chat, 2026-12-06): "I overruled that paces thing, we don't actually want paces anywhere I don't think, pretty sure Morrowind never did. Compass directions are ok as broad brushstroke but rarely the whole set of directions (can be if close, like the hide west of the Weir for that quest, and broadly if far, e.g. 'it lies far to the north west of here' as long as there are then proper directions too)." The rule: No paces anywhere. A compass point is a broad brushstroke: alone only for something close by (the hide west of the weir), or as the opening of a far way ('it lies far to the north-west of here') followed by proper directions.
- **Directions are checked by agents, not a tool** (owner, chat, 2026-12-06): "We shouldn't have an automated tool checking against the world anyway, it won't be able to get the nuance, just have agents check against the world themselves." The rule: Directions are checked by agents against the world, never by an automated tool judging the prose: the author walks each journey on the world's data and writes from it; a fresh reviewer follows the written directions and journal alone, leg by leg, and says where a player would go wrong. Tools only lay out what a walker meets.
- **Undrafted places may be landmarks** (owner, chat, 2026-12-06): "Also they can reference places that haven't been built yet as well, if they will be genuinely good landmarks/way points, as we will come on to build them later." The rule: A place not yet drafted may be named as a landmark or waypoint where it will be a good one; each use is listed for that place (promised as a landmark by the quest, seen from where) so its draft carries the promise.
- **The next places in main-quest order** (owner, chat, 2026-12-06): "For the next slice of places, record in the plan that we want them to be done in the order you would get to them through the main quest following the directions (walking or fast travel or a combination), including if you were just passing through." The rule: The next slice of places is drafted in the order a player reaches or passes them through the main quest following its directions, on foot, by travel or both.
- **A way out is told so it can be picked out** (owner, chat, 2026-12-06, on Heem-Jasa's line): "Should say which road the Ushaan Camp road is as well - is it north, east, south, west? How will I know which one it is? Is there a sign? Consider this for all such directions." The rule: a road, gate, path or street is told with the side of the place it leaves from or the landmark beside it, and its signpost; a road relied on with no sign there is a signpost owed.
- **One way out per route** (owner, chat, 2026-12-06): "That sentence doesn't make sense to me. Do we have others like it too? Need rules about this. (on "Leave by the walks off the north road and follow the road south")" The rule: A route leaves by one way out, told so the player can pick it out; never a second road named by compass as a waypoint in the same leg. Each leg is one road, walk or path, from what he sees to what he reaches.
- **Signs and roads do not act** (owner, chat, 2026-12-06): "'the signpost's arm for Teel-Fen Weir shows the way' breaks the personification rule." The rule: A sign, signpost, arm, banner, road, street, lane or walk never acts (shows, points, leads, brings, takes you), nor does a hall, building, town or place do a person's act, though a body of people (the elders, a council, the Legion) may (2026-12-07): the player takes the arm marked Teel-Fen Weir, walks the lane to the square. Lint B01.
- **No tag by negation** (owner, chat, 2026-12-06): "'You will go by the rootworm and no other way' - 'and no other way' is sort of annoying here for some reason, and I think I would find that shape of followup annoying everywhere so figure out a rule against it in the writing rules." The rule: No emphatic tag by negation after a statement ("and no other way", "and nothing else", "and no one else", "and not before"): say the thing once. Lint B29.
- **A street is pointed out, not named** (owner, chat, 2026-12-06): "Directions in Helstrom - how would the player know which one market street is, or which way is 'up'? Same for 'climb the main street to its very head'. Same for asking about keel-ra, player wouldn't know which one market street is or hist road." The rule: A street's name is never the instruction: say what the player sees where he stands (what stands at its mouth, whether it climbs, what it runs toward, left or right at a junction he is walking through); the name may follow once it is pointed out; up, head or top only with uphill or downhill said where the slope is plain.
- **Left or right when the way climbs** (owner, chat, 2026-12-06): "'and follow it uphill' wouldn't hurt to say if you're turning right or left to do this." The rule: Where a line turns the player onto a way uphill or downhill, it says whether he turns left or right to do it, from the way he is walking.
- **A response is a line or two on screen** (owner, chat, 2026-12-06): "Remember with all of these in the dialogue display they should be split so there's only ever a couple of lines on screen at once, like Skyrim does." The rule: Every response shows as a line or two on screen, within the limits of the next entry but one.
- **What a giver mentions can be asked about** (owner, chat, 2026-12-06): "she should then have a dialogue topic added for you to ask about what the rootworm is, and she should tell you (and she gives 25 gold for the fare at that point)" The rule: A giver who mentions a thing the player cannot yet know (the rootworm) gets a topic to ask what it is, answered by her; a giver who sends the player by a paid travel gives its fare. MN04: Vosh-Leera's How do I get to Helstrom? becomes What is the rootworm?, and she gives 25 gold for the fare (the hundred for the work stays).
- **Helstrom has signposts and guiding lights; street-name plates stay out** (owner, #128, 2026-12-18): "Add signposts within the city, and lights that guide you along the paths (e.g. torches along the edges or whatever you think most appropriate, design intentionally)." The rule: Helstrom has direction signposts at its junctions and lights that guide along its paths (torches along the path edges or what its drafter judges fits), designed intentionally; it overrules the earlier "no street signs in Helstrom" for direction signposts. Street-name plates stay out of Helstrom; they may stand in ordered cities such as Gideon and Archon (drafter's call). Junction signposts on the world's roads are not affected.
- **Helstrom's local map shows door names** (owner, chat, 2026-12-06): "Yes to checking that the game's local map works in Helstrom as Skyrim's does (door markers show each trader's and hall's name). No written guide to the city: that's corny." The rule: Helstrom's in-game list carries a check that the local map shows each trader's and hall's door marker by name, as Skyrim's cities do; no written guide to a city is made.
- **A term is explained the first time** (owner, chat, 2026-12-06): "Nesh-Deeka is in charge of the city's runners, who carry the elders' word out to the towns. (approved rewrite)" The rule: The first telling of a term the player cannot know (the city's runners, the Owing, root-herald, Sedge-Wardens) explains it in a clause.
- **Responses packed to Skyrim's measure** (owner, chat, 2026-12-06): "count how Skyrim does it. Yours looks a little shorter than necessary. Presumably we will have some automated tool for this when doing it properly." The rule: The builder packs whole sentences into responses within 120 characters (Skyrim's 90th percentile of 44,470 responses), never cuts a sentence; one sentence may run to 150 (its 99th percentile); the writer writes plain sentences, rewrites an over-long sentence as two sentences, and never breaks one by hand.
- **MN04's rootworm text approved** (owner, chat, 2026-12-06): "With the above sorted, approve, and update all relevant skills accordingly" The rule: MN04: Vosh-Leera's Helstrom report and her What is the rootworm? answer are the owner's approved text, applied as written; she gives the hundred and twenty-five more for the fare.
- **Keep only literally** (owner, chat, 2026-12-06): "That 'keeps' rule is too narrow then. It should ban any figurative use of 'keeps' like that. For me, I'd only really ever use it for things like 'he keeps his wine in the cellar', like that quite literal use of it. Or 'she keeps her dagger close by'. That meaning. No others." The rule: Keep, keeps, kept, keeping and keeper only for literally storing or holding a thing somewhere; every other use is out (a charge or trade, keeper of, keeps watch, keeps to, keep on past, keep east). Nesh-Deeka is in charge of the city's runners. Lint B31 flags every use as a pointer, and a reader agent judges the literal ones from the figurative. Our documents' prose too.
- **Hold only literally** (owner, chat, 2026-12-06): "Same for the 'holds'/'hold' rule, as a verb only use 'hold' in literal contexts. Perhaps very occasionally things like 'hold the line' are ok, or established idioms like 'hold your tongue' or 'hold yourself back' or whatever, but never as a general purpose figurative use like 'a crocodile holds the eastern shore' or any of that nonsense." The rule: Hold, holds, held, holding as a verb only for literally holding a thing (hand, container) or a set idiom used rarely; never occupying, ruling, believing, containing in the abstract or lasting. Lint B32 flags every use as a pointer, and a reader agent judges the literal ones and the idioms from the figurative. Our documents' prose too.
- **Burn down the known work; a failed cure is the same work** (owner, chat, 2026-12-06 and 2026-12-07): "Like 50 or 60 items of new work turned up in the last few hours, according to the graph. Let's stop finding new faults and focus on burning down the known ones. If a 'fix'/cure is delivered but then it hasn't worked in game, that's not new work, it's the same work as before."

"Add no *new* work unless it is something that stops a player going on or looks very visually broken (on the same level of 'broken' as e.g. doors not attached to buildings, things substantially sunk in the ground or hovering in the air when they're not supposed to, people clipping through each other or walking through walls, obvious visual artefacts/bugs like the earlier 'screen blocking charcoal grey planes' issue). A fix that fails in the game is not new work, it reopens its own item - this includes if a fix has technically been delivered but the goal of the original item still has not been met (e.g. for an item like 'can't get into building', if you added a door but the door was found to be in the wrong place or badly seated then that should reopen the item not be new work, as the intent of the original item was to have a correctly implemented entrance to the building). Feed each walk's lessons into the skills, obeying the rules about updating skills per Claude.md. When doing so, decide whether it will be most sensible/efficient to add to an existing skill or to break a skill into >1 sub-skills, per our skills network/system approach." (owner, /goal, chat, 2026-12-07). He settled what a walk writes down (owner, chat, 2026-12-08): "What I meant by 'write down all the faults, blocking and non-blocking, that they find' for the quest walker was that it should write down all faults with the quest that it is checking (I.e. things where the implementing agent has failed to implement what it intended to). By blocking, I meant things that block the walk agent from continuing on to the next bit of the quest that it's walking. And by non-blocking, I meant things that don't do that, but that are still a fault with how the quest has been implemented. So this is nothing to do with adding new work. It is to do with checking whether the original work has been done properly or not, and then those faults will later be used to reopen the relevant cards that they came from. … So that *is* about burning down known work. And yes, if a walker of any kind, quest or otherwise, spots anything generally during its walk that looks very clearly broken per the [bar already set], then that can be made into new work, unless it actually just relates to an older piece of work, in which case that older piece should be reopened." The rule: A walk, of a quest or a place, checks whether the work it walks was done properly: it writes down every fault of that work (where what was meant to be built was not built as intended), blocking (it stops the walker going on to the next part; passed by console and written down) or not, and each fault reopens the card it came from, never a new card (work_status.py reopen <id> --evidence, --redo when the cure must be made again; faults add --earlier reopens the ledger's own row). A cure that fails in game, or is delivered but leaves the card's intent unmet (a door added but in the wrong place or badly seated, for a card about getting into a building), reopens its own card. A new card only for something very clearly broken by the bar already set (it stops a player going on, or is plainly visually broken: a door not attached to its building, a thing sunk or hovering, people clipping through each other or walking through walls, an artefact such as the grey planes that blocked the screen) that belongs to no older piece of work; where it belongs to one, that piece is reopened. An ask that repeats earlier work is merged into it (work_status.py merge). Each walk's lessons go into the skill that owns the step.
- **Directions are never walked in the game** (owner, chat, 2026-12-07): "I'm not sure about getting an agent to walk the directions that people give you in-game. I just think that harness will be too buggy in itself. I'm happy with the on-paper checks we've already done ... checking the directions against the world data. That is the case for everything to do with directions going forward. Don't make an agent walk them." The check of directions is the paper one: the author follows each way against the world's data and a fresh quest-reviewer follows it leg by leg. Written into quest-write, quest-review, quest-build, dialogue-write, talk-write and quests-on-a-world.
- **The quest walk is the block proof; a station only narrows down a fault** (owner, chat, 2026-12-07, asked; the lead's decision on his lean): "if we're walking quests in the game anyway, then do we really need the proving ground at all? Aren't we kind of duplicating if we're testing something in the proving ground and then testing it on the actual quest as well? Why not just test it on the quest?" A proving-ground station is made only to narrow down a fault a quest walk found and could not explain. A shape counts as proven when a station or a quest walk has passed using it (`proven --quest-walk`); nothing refuses a quest for a shape no station has walked. The open station items left the work pile (`work_status.py drop`); station pg24 folds into quest MN04's walk.
- **Messages are a few words** (owner, chat, 2026-12-07): "Literally just put one or two tokens as a placeholder. I'm not reading these. Apply this rule to all subagents as well. It should override all other rules about message styles." The lead's and every subagent's return is a few words: verdict, item, sha or path; a shortfall is the word SHORT and its item; details live in ledgers and files. Text the owner does read (issue posts, owner checks) stays full plain English.
- **Whether a way exists on foot is never judged in the game** (owner, chat, 2026-12-07): "Beware of this shape of thing going forward (walk agents claiming something is unreachable on foot just because they can't find a way to it), they are not reliable sources of evidence for that kind of check and other tools should be used instead. That's why I want them to mostly move around by console. Make this hold going forward." Also: "I explicitly do not want these 'walk' agents to actually do more than a few steps of walking around as they are notoriously bad at route finding." The rule: an agent in the game moves by console to beside the thing and does only the last few steps and the act itself (E, talk, pick; a fight only by console) by play; whether a way exists on foot is settled by the place's walking mesh and the collision floor under it (`python -m tools.places reach`, probe --mesh, playwalk); a fault of the kind "cannot reach / blocked / no way to" is recorded, and a place changed for it, only with that measurement (`faults add --route-evidence`); a blocker is also recorded as a fault row passed by console with the command written (`faults add --forced`), and the walker goes on to check what is behind it. Stands in CLAUDE.md, the agent definitions, place-walk and its pointers, tick.md and lead-guidance.md.
- **A quest walk goes through the whole quest, forcing past blocks** (owner, chat, 2026-12-07): "I think they should be trying to go through the whole quest, and if they come to a non-blocking fault, record it on a list. If they come to a blocking fault, then unblock it by doing set stage or something with the console else or whatever, so that they can move past the block and get the quest to the state that it needs to be for the next bit, and then continue from there, so that they can go through the whole thing or as much of it as possible and write down all the faults, blocking and non-blocking, that they find, then get those fixed, then rewalk, then repeat." Every quest walk runs start to end: a fault that does not block is listed and the walk goes on; a block is listed, passed by console (setstage, startquest, additem, moveto) with each forcing written down and the state it set (walkfilm forced), and the walk goes on from that state; the hand-back is one list of every fault, blocking or not, and of what was forced; the faults are fixed and each cured part is checked again from its own stage, set by console; a quest is done when every stage of its main line, and of each route using a block not yet seen working, has been seen unforced (D-walk-routes-by-pieces, 2026-12-12), across any number of runs, never by walking it whole again (2026-12-08, the walk is resumable). A forced walk proves nothing it forced past.
- **Each quest is walked alone, with its seam** (owner, chat, 2026-12-07): "We should be testing each quest one at a time, including that there's seams between them, i.e. that it starts the next one. We don't need something to walk through all of them sequentially, because ... when we're then testing the final quest, it's going to have to run through the whole 50-hour game." A quest is walked alone: a new game, the console sets the state it starts from (tools.questform.startstate: the earlier quests' stages that start it, the things it expects held), the walk runs from its first stage to its end and stops once the next quest is seen started; a walk after a cure goes by console straight to the cured stage; never one walk through several quests.
- **Only owed quests are walked** (owner, chat, 2026-12-07): "don't order walks that aren't owed. So if 3 and 4 are owed, fine, run 3 and 4 back-to-back, but don't run 1, 2, 3, and 4. Or if just 4 is owed, just run 4." Only owed quests are walked; owed quests that follow one another may be walked back to back by one walker in one game; an earlier quest is never walked to reach a later one: the console sets the start state.
- **Search thoroughly before calling anything absent** (owner, chat, 2026-12-07): "always do the thorough search version, especially important if you are looking to rule something out/decide if something is there. This could have cost us a lot of duplication." Before saying something is missing or ruling it out, search thoroughly: plan_find read to its end, then a find agent over the whole repo, data, skills, rulings, git log and past sessions with synonyms; never a quick grep. The demographics design (story/design/world/92-demographics.md) was called absent after a quick search and found by the thorough one.
- **Each place's people are cast to a race mix worked out from the lore** (owner, chat, 2026-12-07): "In our place records, data, place drafting skills (and any other relevant skills), do we have anything about logically deriving/estimating local demographics (from lore, lore extrapolation, and any other sensible sources) and using that to plan who the NPCs should be and their races? ... I want this to be intentionally designed and delivered place by place when we get to each of them. Current places are fine so far. Across our province in total we should have all 10 races represented, in sensible proportions for each region and each place." And, on the province tally: "This is ok as a safety net but I'd prefer for us to focus more on getting the bottom-up approach right so that we get the diversity in naturally, then the tally is just a count afterwards for reporting." And: "how are their source characters chosen, surely that's relevant?" Who lives in a place, by race, is designed bottom-up and place by place: each region's shares of the ten races are reasoned from the lore and its places (newworld/sources/demographics/regions.json); each place's record carries its demographics, written when it is researched (approximate shares as counts, a reason for every race but the Argonians, from its region's shares scaled by its kind and then its own facts); its people are cast to them when it is drafted, race and sex first, and each person's source actor is found for the race and sex cast (draft.people_from; demographics actors); the draft check fails a race further off than a whole person or a tenth of the cast (whichever is more) without a recorded stray (2026-12-19). The province tally is a count for reporting; no check fails on it and no race is put into a place to fill a count. The places drafted before 2026-12-07 stand as built, counted (basis as-built). The method is story/design/world/92-demographics.md; the recipes are place-research (write it), place-plan (a source whose people can serve it) and place-people (cast to it).
- **A place walk forces past its blocks** (owner, chat, 2026-12-07): "With the place checks, a bit like with the quest check walks... if an agent hits a blocker, then it stops checking the things behind the blocker there and moves on... I would expect it to use the console to get in and complete its checks of that place, rather than wait until the door is fixed to then go do them. That way we will gather more of the things that need fixing at once, and then be able to fix them as a batch... This is not restricted narrowly to just this door situation. It's anything of this shape where checking a bunch of stuff about an area or a building or a location or people or whatever inside a place has an in-game blocker at some point. It shouldn't stop there. It should use the console to overcome the blocker if it can, and then test the rest of things about that specific location and continue with its checks. Basically doing as much of what is owed as is possible, using the console to overcome blockers where necessary, if it can." A place walk's blocker is a fault row, passed by console with the command written on the row (faults add --forced); everything owed behind it is checked in the same turn; a forced look is never a row's seen; the rows are cured as one batch (place-walk, "A block on the way").
- **The time-left chart counts only what agents do and check; a made fix counts as fixed, ready to check** (owner, chat, 2026-12-07): "We're only testing things that we've shipped/fixed right? So either they don't need to be looked at, in which case you can take them out of the pile, or they are checks of something we've built/fixed, in which case they should be counted in the 'fixed, ready to check' pile." and "this chart should only be for things agents are doing and checking for me." The rule: an open piece of work whose every step before the look in the game is done (an ask finished in the shared copy, a place's dialogue made into game files, a quest made with every fault of its walk cured, a cured fault row, an owner item whose fault rows are all cured or whose fix is recorded) counts as fixed, ready to check; one with a fix still owed is the gap, listed by name under the chart ("No fix started yet", `tooling/projection.py --gap`); the owner's own confirmations are not counted anywhere on the page. All derived from the ledgers (tooling/projection.py, tooling/work_pile.json `check` and `faults`).
- **Nothing known sits with nobody on it; parallel work is as much as the machine sensibly bears, measured** (owner, chat, 2026-12-07): "'About 20 were real fixes nobody was working on' - don't allow this going forward, actively manage what we're doing in parallel and do as much as you *sensibly* can at once, managing memory and CPU actively as relevant, considering any sequencing/dependency issues, and anything else you think you should manage as the delivery lead. Do not use arbitrary caps (e.g. for how many things happen at once for memory reasons)." Then (owner, chat, 2026-12-08): "instead of having like one agent per task or whatever, I want you to have one agent per set of tasks that are in some way sensible to do together. So we can have bigger batches being done all at once without having to have more agent sessions in parallel. The Opus 5.5 agents are more than capable of having lots of tasks given to them and deciding their own sensible sequencing and everything." The rule: nothing known sits with nobody on it, and work is grouped: one agent per set of tasks sensible to do together (a place, the quests, the talk, the process), given the whole set at once to sequence for itself; a new card of its kind goes to that agent, not a new one. At every tick the lead runs `python3 tooling/projection.py --gap` and gives each card nobody has to the agent whose set it belongs to, or starts an agent for a new set, unless a stated dependency or a resource limit measured then (`free -g`, `uptime`, `python3 -m tools.places.heavy_lock status`) stops it; no fixed count of agents or jobs anywhere: heavy steps and the look daemon are admitted by measured memory (tools/places/heavy_lock.py, tooling/heavy), test runs and headless renders by measured processor room (tools/cpu_room.py).
- **One play machine, for good** (owner, chat, 2026-12-07): "We will only ever have one play machine, close that." The rule: there is one play machine; a second one is never proposed, planned or costed, and the question is closed.
- **Every travel route goes both ways for the same fare** (owner, chat, 2026-12-07): "all fast travel routes (including but not only rootworms) should be two-way, so there needs to be a person in Helstrom who can send you back again for the same fare. Like with morrowind's silt striders." The rule: every boat, coach and rootworm route is a pair, with an operator at each end who sends the player back for the same fare, as Morrowind's silt striders do; a ride comes up at the destination's stop beside its operator (its `<place>.ARRIVAL<MODE>` heading marker), as Skyrim's carriages land beside the stables. The network fails a route with no return (tools/newworld/travel.py) and the place build a stop with nobody serving it.
- **Agent walks in first person** (owner, chat, 2026-12-07): "agent walks should largely be in first person though just to make the camera clearer, but they can switch to third and back for judging certain things if they want to." Agent walks are taken in first person (walk_ready.sh sets it once the game is loaded, whatever the game's default view); third person only to judge something that needs it (the player's body or gear, a door, a tight room), then back (place-walk, "The camera").
- **One session checks everything** (owner, chat, 2026-12-07): "can't a single walk generally check pretty much everything on the 'waiting to be checked' list all in one walk? I don't really see why not, unless there are any things in it that require a fresh new game, but that could still be done by the single agent as part of its hand-driving work rather than having to keep starting new sessions/walks?" One session on the play machine, held only when the owner has asked for it, checks every card whose fix is in its game files, from one list (python3 -m tools.ingame.walklist): cards needing a fresh new game first, together, in one new game; then place by place; then each quest in its stage order, from its own start state. No separate walks or starts per place or quest; each card is marked seen or reopened as judged. The walk is resumable (owner, chat, 2026-12-08): "When you get to the walk: it is *crucial* that it is resumable and its work is saved as it goes along. We *cannot* have any situations where e.g. it does a load of the walk, then there's some error or game crash or timeout or something that results in everything being lost and it having to start again from the beginning. Plan assuming crashes of some kind will happen, with work being saved along the way so it's not lost, and a record of where the walk is up to always live, so it can just be picked up and continued from that point (with no requirement to then do another one whole all the way through or anything)." The session may stop and resume any number of times: every judgement is saved as it is made and a live record says where the walk is up to, so after a crash, error or timeout it is picked up from that point; nothing already judged is redone and no whole pass in one run is ever required (decision 0037).
- **The walker judges its stands and its order; one film cut by place** (owner, chat, 2026-12-07): "Agent hand-driven walks - the agent should also reason about their 'stands' as they go, and adjust/move/change coordinates etc if the initial stand doesn't quite capture/frame what they need it to, then take the stills from where they judge to be the best position(s). Don't restrict them too much, give them guidance but also freedom to make judgements for themselves about how to drive. Also, make sensible decisions about the order to check the cards in on the walks, to maximise efficiency. Film the whole thing and cut it by place for the purposes of the video files on the artifact." A recorded or planned stand is a starting suggestion, never a constraint: the walker moves, turns, steps back or goes round until the thing is framed and takes the still where it judges best; the still it judges by is what the row records, and no check ties a still to a stand's coordinates. The list's order is a suggestion the walker changes as it goes. The session is filmed whole and cut by place and by quest (a chapter at each walklist begin or walkfilm mark); each place's and quest's film on the pages is made from its chapters.
- **The loop** (owner, chat, 2026-12-07, restated 2026-12-08, adjusted 2026-12-09): "Focus on getting everything fixed, then all of it on the play machine correctly (you must root cause and deal with any test issues slowing or preventing that step), then all of it walked and tickets either kept open or marked done; then repeat. That's the loop from here, with the play machine off when it's not needed to save money. Then when everything is confirmed done, then you do the final closing tickets (Lod etc)". On 2026-12-08: "the loop from here is that you fix everything, THEN AFTER THAT put everything on the play machine, then walk everything", and of a tool that refused an update while closing cards stood open: "Don't do this. This will make you do the end-of-chain stuff before the next update as well, which I still don't want. Just get rid of this refusal." The rule: fix every known item (a place's furnishing and street figures apart: 2026-12-25, delivery); only then one update of the play machine (`tooling/update_play_machine.sh`; any test or tool fault slowing or stopping it found at its root and cured); then only when the owner has asked for a walk session, one session walks all of it and each card is kept open or marked done (owner, chat, 2026-12-13). On 2026-12-09: "'Fixes for the reopened cards follow the walk.' I think you can start writing the fixes as they are discovered, just wait until they're all in before updating the play machine and doing the next walk of all the things that then need to be checked at that point (which should hopefully be a smaller number than are being checked this time!)" So during the walk each fault's fix is started as soon as the walk records it, by the agent that owns that kind of work, landing on main as usual; nothing is copied to the play machine until the walk is finished and every known fix is in; then one update and one walk of everything then waiting; repeat. The play machine is off between; nothing starts it for part of a batch. Never an early or partial update, never a freeze of fixes to get one. No tool refuses an update, and the closing steps (LOD and the other final tickets) never stand in front of one: they come once, when everything is confirmed done. A fast update is made only when the owner asks for one (owner, chat, 2026-12-13: "however you do the update make it as fast as possible, can override all usual ways we do updates and override checks and whatever, I need these things in the game asap"): `tooling/update_play_machine.sh --fast` copies main's newest SKSE plugins, their inis and the settings page with no shared test, no start or new-game proof and no game start, argonia-skse alone among the mods, the checked game files only when a ready version of that commit exists; the stream guard stays, and the next full update runs every proof. On 2026-12-14 (#126): "Do this in a version of the "fast lane" where you skip most checks apart from those that you intentionally decide are necessary for this work specifically." So a fast update, on his ask, carries what he names with only the checks the lead chooses for that work: `--fast --places=<a,b>` builds the named places from main's newest commit (their stale plans alone, the world file untouched), runs only the checks chosen for them (by default the door check, the plugin's links, the studio-to-game check and the draft check; a red stops it), copies them with the rest of the last checked game files and reads the copy back from Data; that version is never marked ready, and the next full update checks and proves everything.
- **The build machine stays its size** (owner, chat, 2026-12-07): "I will not increase the size of the build machine" The build VM stays the size it is; never propose resizing it again; throughput is won by ordering work, measured admission and removing waste.
- **A place feels like it belongs to whoever runs it** (owner, chat, 2026-12-07): "All relevant skills need to be updated to make it so that each place will 'feel' like it belongs to the faction that runs/owns it (if there is a faction that runs/owns it, that is, there isn't always, and sometimes there are multiple, who each have more or less influence in different areas of a city) - in terms of banners, dialogue, what guards say, how faction members treat you (depending on your faction membership and facitonal rivalries and friendships), possibly *some* of (or a selection of) the local quest hooks (for when we come back later to build minor quests) and in any other major ways that skyrim does the same thing. I think we already have some stuff covered like regional and local gear tables and so on." Added the same day: (a) "'talk about the ruler' should be logically derived from/linked to who the speaker is. In any given place, there will be a range of people with different feelings about the rulers, just like in Morrowind and Skyrim, which should fit with each individual person's faction (if they have one), backstory, trade, personality, and lot in life. Get this in the relevant skill(s) too." (b) "ways in which the place feels owned by the faction - this must include who the NPCs are too. Does Helstrom actually *have* members/officials of the Xeech-Leel there? It is their main seat after all, so do we have their leaders and senior to mid-ranking officials there? I'm pretty sure our story and possible place records already roughly records where each faction is represented and how strongly; place drafters and NPC implementation should use this (through relevant skills) to author, design and implement appropriate faction members in the place they are building." (c) "only rework Helstrom and Jal-Veesa, the other places are small enough for it to not really be required (I don't think skyrim has much in the way of place ownership and banners etc for small places does it?). Rework them in whatever the lightest touch way is that will achieve the outcome I want." (d), of who owns and may enter what, and service by membership: "those should be fairly minor faction-based perks, rather than a city-wide thing, otherwise that will be very frustrating (and several factions like the Xeech-Leel can't be joined anyway). Pretty sure we already discussed that somewhere when designing the factions." The rule: A place feels like it belongs to whoever runs it, sized to its kind: a city or a town shows its runner (none, one, or several bodies each stronger in its own quarter or hall) by its banners, its guards and what they say, its people (the runner's members and officials in the rank and number its strength there calls for), how members greet the player by the player's membership and the factions' friendships and rivalries, what people say of the runner (a spread of stances, each from the speaker's own faction, backstory, trade, wealth and lot, never one line dealt to all), a selection of its quest hooks, and Skyrim's other ways; a camp or an outpost needs little or none. Membership brings small perks at a faction's own hall (a bed, a chest, a trainer, a members' door), never a city's services or streets barred by faction. The runner is recorded once, as the place's influences (place_influence); place-design owns how a player can tell.
- **Who runs a place is decided case by case** (owner, chat, 2026-12-07, adding to the ruling above): "for the skills, many places are not actually owned by a faction so we shouldn't force ownership *everywhere*, it should be decided sensibly case by case. Naga camps are independent, as one small example (place drafters already dressed Karsh Naal nicely for a Naga feel, for example). Place drafters should check records case by case and decide for themselves if anyone owns it, who owns it, what level of ownership dressing is appropriate for the place, and what that means for all the other types of 'feels owned' implications we've discussed here." The rule: Who runs a place, and how much it shows, is the drafter's call made case by case from the records and written in the place's design with its reason (nobody; a tribe or people whose feel is cultural, not a faction's marks; one faction; several by area; and how strongly); everything else follows from that written call. The check tests only that the call is recorded and that what the drafter said follows from it is there; it never demands a banner, a member or a line where the drafter recorded none or light. No quotas.
- **A city's guard belongs to whoever rules it** (owner, chat, 2026-12-07, of Helstrom's levy): "they should belong to whoever rules the city". The rule: A place's guards belong to whoever rules it, by the drafter's written call: their faction and crime faction, their banner, their lines and whom they answer to follow from it; a guard body other than the ruler's only where the records give the reason (hired guards at a camp).
- **Banners and signs only for what they were made for; the ruler's banner at the ways in, the seat and the civic buildings** (owner, chat, 2026-12-07): "Helstrom also has loads of these banners everywhere. Weren't these for a specific faction (maybe our argonian magic faction)? Does Helstrom (or the locations within it where these banners hang) 'belong' to this faction? Place building and editing agents must not quietly repurpose faction-specific banners! Banners must only be used for what they were authored for, same for signs. If we need new banners for our places - e.g. if we need one for the Xeech-Leel who, I think (?) rule from Helstrom in our lore-extrapolation, then fine, make them, in the same way we made these ones (have an agent find the transcript for it, it wasn't long ago, we did it with Fal, and turn the final approach into a Skill recipe to follow)." Then, on the verdicts (chat, 2026-12-07): "I think they should [carry the state's banner at the city's ways in]. I quite like the look of having banners around, they should just be the right ones. Agree with sense checking against skyrim for where within a place the banners should be hung too (there may be too many within helstrom's boundaries, I guess I'd expect to see state banners on the ways in/flanking the gates, and at the major seat of power (the Xanmeer I think?, the councile house) and other important civic buildings)." And: "I'm not saying that a place's owners have to be the *only* banners there - sometimes others will be appropriate to be there too, e.g. for another faction/guild's building/location (like the Sise-Xul place in Helstrom) and also sometimes for trades - we have some banners that are used like trade signs in some types of places." On the Chainbreakers banner inside the safe house: "yes that is good". The rule: Banners are used only for what they were made for, never repurposed. The faction that runs a place (its record's holder) flies its banner on the ways in, flanking the gates, at its seat of power and at the place's important civic buildings, in about the numbers and spots Skyrim uses for a hold capital, a town and a fort (measured, not a cap); another faction's banner hangs on that faction's own building or locale; a trade banner or sign on a building or stall of that trade. Where several factions share a place, each area flies whoever runs it. A state's banner is a faction's banner; no town has a banner of its own. Every banner and sign in faction-banners.json, sign-palette.json and trade-marks.json says what it was made for, shown in the piece index; the draft check fails a hung one tied to none of these (tools/places/owners.py). Within that, where and how many stay the drafter's judgement (narrows 2026-12-01). A banner the records need is made by the skill banner-make. Skyrim's measure (Skyrim.esm): the ruler's banner hangs on the ruler's hall outside and in, its barracks, jail and guard house, flanking the gate and along the approach road; shops, homes and inns carry none; a guild or temple flies its own on its own hall only.
- **Every banner and sign names itself under the crosshair** (owner, chat, 2026-12-07): "always, when you point the crosshair at a banner, it should say what it is (e.g. 'The Xeech-Leel' for a Xeech-Leel banner, or 'General trader' for one of those trader banners), without the 'Activate' bit of the popup. Check we've got this in the skill(s)." Then: "'Banner of the Xeech-Leel' is better actually". The rule: Every banner and sign hung in a place shows its name alone under the crosshair, never 'Activate': a faction's banner 'Banner of <the faction>' ('Banner of the Xeech-Leel'), a trade's banner or sign its trade ('General trader'), any other palette banner or sign its row's shown_name ('Elders' house'). Held pieces are placed as named activators of ours over their own model; ArgoniaSignNames lists every such model; the owners check fails a hung one the crosshair would not name.
- **A mod's banner becomes our own, like for like in its place; a city's guard flies its ruler's banner; the clawed hide banner is the hunters'** (owner, chat, 2026-12-07): "'the Stew Pot's inn board' we are dropping anyway aren't we, and replacing with our own inn sign? Banners taken from mods should generally be replaced with our own versions of them - e.g. the Xanmeer banners in Helstrom should be edited to carry our Xeech-Leel design. Clawed hide banner can be repurposed for something we need. Tapestries at the outposts - I'm not sure what these are, they're probably fine, they should have an appropriate label written for them though and put on when you point the crosshair at them (decide what they should be based on their context)." And, on giving the clawed hide banner to a city's levy: "'city levy' - no - they should belong to whoever rules the city". And (chat, 2026-12-08): "The banners should also just be a like for like replacement for the old ones, in the same places as they were". The rule: A banner carried from a mod is in general replaced by our own version, like for like: the held model kept, our cloth carrying the mark of whoever it hangs for (made by banner-make; Helstrom's Xanmeer banners carry the Xeech-Leel's mark), standing exactly where the carried banner stood, at its position, turn and scale; none is added where the source had none unless the owners rule needs one, and none is removed. The clawed hide banner is no longer the elders' house sign: it is the hunters' and trappers' trade banner ('Hunter and trapper'). The black-and-gold Saxhleel tapestry at the weir-wardens' outposts is the Veesa-Teeleel's weaving, their banner where they run the place ('Weaving of the Veesa-Teeleel').
- **The Xeech-Leel's mark approved; a ruling power's banner may carry gold trim** (owner, chat, 2026-12-07): "Happy with your choice on the xeech-leel mark. If easy to do and looks good, as they're the ruling party perhaps their banner could have some additional gold embroidery type decoration on it? Not on the mar[k] itself. Think the mod Xanmeer banners had a bit like that." The rule: The Xeech-Leel's mark is the planted nut and shoot (candidate c2). A ruling power's banner may carry a gold-thread trim, never on the mark: worked into the cloth as stitching (emblem.py trim: the held Xanmeer cloth's own zigzag re-threaded in gold; a zigzag border down both long sides of a plain cloth), kept only if it reads as embroidery at walking distance and not as a flat line.
- **A banner on a mod's cloth is judged full size beside the original** (owner, chat, 2026-12-07): "Xeech-Leel banner looks great. The Xanmeer banner less so. You'll need to render it full size not just the snippet of it, and do a loop with visual checks in each iteration, the original Xanmeer banner side by side as the quality bar and general stylistic bar." The rule: The Xeech-Leel's pole banner is approved as made (trim included). A banner made over a mod's cloth is judged whole, at full size on its mesh, beside the mod's original at the same size and light, in a loop: render the pair, write what falls short of the original (weave, wear, dye depth, how mark and trim sit in the cloth, edges, scale, resolution), change, render again, until it stands as the same hand; a reader with no brief picks the original on the last round (tools/newart/flatview.py; banner-make, Look).
- **Hall music and tavern music, and the reed flute rested** (owner, chat, 2026-12-07): "Skyrim's hall music is to its local area/city's music as *what* is to helstrom's music? Then use Fal to create the 'what' and implement it in the Xanmeer." Then: "Sounds like we should have tavern music too! Analyse skyrim's (the actual file) and design our own equivalent. Think about what an Argonian culture would have for it's tavern-equivalent music. We've got overuse of the high floaty reed flute across ours so far - it's fine but avoid it going forward, for variety." The rule: a seat of rule gets hall music and a lodge or inn tavern music, each made from Skyrim's measured relationship to its town's music when the place is drafted (docs/design/music.md); every new piece of music avoids the high floaty reed flute and varies its lead instrument.
- **The ruling party and its secret order, place by place** (owner, chat, 2026-12-07): "as they're the ruling party for the whole province, please also put something into the place draft skills so that, place by place, for relevant non hostile places types, the place drafter thinks through that location's relation to the Xeech-Leel and what that means for the place in terms of local people's views towards them, local politics, what NPCs should be there (if any) representing or working for the Xeech-Leel, if so then what jobs should they be doing, how do local people and other factions in the place treat them, local quest hooks around them, etc. same for the secretive Toh-Reel-Ka, what representatives should they have locally, what are their cover stories, how do you interact with them if you are/aren't in the Toh-Reel-Ka faction through the main quest (and how far through you are/your rank). And when each agent does this, it should first read all the other place records to see how all of this has been done everywhere else so that it doesn't duplicate (that will inevitably happen otherwise), and when it's done it's design, it should record in its place record. Everything should be logically linked to and grounded in the place's identity and purpose and lore etc, and in the story and the identities we've written for each faction, not made up independently. Get this in the relevant skills now to be used going forward. Otherwise it will feel like a 'ruling party' who don't really rule and barely exist outside of Helstrom, and a secret blades-type faction with no reach." The rule: Every place that is not hostile gets two short written entries in its record (`the_state`): the Xeech-Leel here (its relation to the party, a spread of local views, local politics, who if anyone is here for the party and in what job of the offices the lore gives, how locals and other factions treat them, hooks) and the Toh-Reel-Ka here (whether the order has anyone here, each one's cover, what a player meets by their standing and rank in the main quest, by conditions on lines), each grounded in the place's record, the lore and the factions' written identities, written after reading every other place's entries (`python -m tools.places state --all`) so nothing is repeated and the province adds up; 'none here, because...' is an entry; the people named are cast in the people source with the trade and household the entry gives (`state --check`).
- **Halls and places do not act; "hold" for belief is out; place prose reviewed** (owner, chat, 2026-12-07): "'Stormhold's trading halls pay them in kind' fails the personification rule in our text rules. 'The tribe holds those ruins to be sick ground' fails the writing rule about figurative use of the word 'holds', this should be 'believes' here. If these things came from the place record or any player- or owner-facing text, have a cheap agent review all of our place record prose and flag where rules are broken, then an opus agent rewrite those sections whole." The rule: a hall, building, town or place, by its noun or its name, never does a person's act, and is never the doer of a passive ("paid in kind by Stormhold's trading halls"); a body of people (the elders, a council, the Legion) may. Hold for believing becomes "believe". All place, region and culture record prose was read by cheap reader agents and every flagged section rewritten whole by Opus writers, facts unchanged. In story/design/owner-bar.md (Writing), story/design/text/style-guide.md rule 1 and style-core item 7.
- **Text is reviewed by cheap reader agents; code only for the very basic things** (owner, chat, 2026-12-07): "i have ruled before I am pretty sure about how we do text review, we do it using cheap reader agents, no? code checker is fine for very basic things but most stuff needs an agent. skills and agent definitions should reflect this". The rule: record prose (place, region, culture, people) is reviewed by cheap `reader` agents, each given the writing rules whole and a slice, reading every sentence as an editor, never by the writer; the prose linter only catches mechanical faults (a banned word, a non-ASCII mark, "you" in a record) and points readers where to look first, never judging personification, figurative keep or hold or any rule that needs reading; an Opus writer rewrites each flagged section whole. The earlier ruling it restates: a writer cannot catch its own register, so review is a separate agent, always (owner, 2026-09-01; story/design/text/review-process.md). Dialogue, journal text and quest lines are not reviewed: they are written once by its writer from the brief, with no reader review (owner, chat, 2026-12-20). In the text-review skill, place-research, place-people and the reader and trawl agents.

- **Comma and "and"; a stock line said differently by each** (owner, chat, 2026-12-07): "'That is 25 gold, and you do not have it' breaks the 'overuse of comma + and' rule (that should be in the writing rules). Fix it. Different rootworm operators should have slight variants on something like 'it's 25 gold for the ride. Come back when you've got it', or 'The fare is 25 drakes. Come back when you can afford it', or 'You have 25 gold for the fare? No? Then you'd better have a good pair of boots for the walk'. Don't reuse any specifically, and the more idiomatic ones must only be used once (e.g. the pair of boots one). The point is, have a variety, and avoid the comma + and construction." The rule: two clauses joined by a comma and "and" are split or recast (owner-bar Writing, style guide 2.6b, lint_prose's comma-and). A stock line of a service, such as a fare the player cannot pay, is written per person in that person's voice; no two say it alike, each of his three fare-short examples may be used once, word for word, by one operator (2026-12-07), and an idiomatic turn is used by one person only (a check fails two operators sharing a fare-short line).
- **His fare examples may be used; the comma rule is one rule** (owner, chat, 2026-12-07): "You can use my fare short examples word for word once each where appropriate." and "Check the writing rules, it may be down as ', and' as well." The rule: each of his three fare-short examples may be used once, word for word, where it fits an operator; the comma rule is the style guide's long-standing ", and" rule (1.2), now findable under both wordings and enforced by lint_prose's comma-and, never a second rule.
- **Everyone is named but a short list, guards among them** (owner, chat, 2026-12-07): "I thought I had ruled before to overrule an earlier ruling and say that guards can just be called generic things like "guard" or "City levy guard" or whatever, like how Skyrim does (doesn't it)? If they're not a guard then fine but check this generally." Then: "'only captains, services and people a quest names keep their names' - err no! Also lots of other types of people keep their names. There was a small list that shouldn't, guards among them, not a small list that should. This may be more named people than Skyrim, that's fine. Also find any earlier rulings about names, be thorough, and leave us in a place where rulings and skills are not contradictory with each other." The rule: Everyone is named, but for a short list the owner leaves unnamed: guards, shown as "<Place> Guard" in a town or city (as Skyrim's "Whiterun Guard") and by who they are at a camp, outpost or smaller ("Unbound Guard", "Weir-Watcher"); a guard who leads the watch and anyone a quest names keep their names (owner, 2026-12-02 and 2026-12-07). No other kind is on the list until his words put it there. It overrules every earlier rule sentence of ours that named only captains, trades, services or quest people.
- **A number is said as people say it** (owner, chat, 2026-12-07): "'No 25 gold, no raft' sounds kind of dumb, no one would say 'no 25 gold' like that. It would be more like 'no gold, no raft' then specify the 25 as part of the next sentence." The rule: a figure goes where a speaker would put it; a set phrase keeps its plain words ("No gold, no raft.") and the figure follows in its own sentence ("The fare is 25 gold.").
- **A place's name on its guards only in towns and above** (owner, chat, 2026-12-07): "I don't think camp sized places get place name guards, like 'Karsh-Naal Camp Guard'. Doesn't do it in Skyrim, shouldn't in ours. Think only for towns and above. Smaller places should have different names based on who they are, like Naga bandit or Naga guard (or Unbound Guard if they are Unbound)." The rule: "<Place> Guard" only in towns and cities; at camps, outposts and smaller a guard is shown by who they are ("Unbound Guard", "Naga guard"), as Skyrim shows "Bandit" or "Forsworn".
- **Dialogue is reviewed off the game; the game proves each shape once** (owner, chat, 2026-12-07): "Re: hearing dialogue in game… I am pretty sure you shouldn't need to do an in-game walk to test this, you can have something review lines against their speaker, location, context etc off-game. In-game we only really need to prove each dialogue 'shape' once (which we have now done), then get that in the skills and use them to deliver the dialogue for everyone, then I guess do any fast checks we can (e.g. code checks of the built files or plugins or whatever) and no need to test through walks." The rule: Dialogue is proven in the game once per shape; every person's lines are then reviewed off the game: what the built plugin deals each person (our lines by their conditions and any vanilla line whose conditions they meet) is checked by code (talk_check --place, the vanilla-talk check in questcheck), each line having been written by its writer to be true of who they are, where they stand and what the player knows; no walk hears a person's talk and no reader reads it (2026-12-20).
- **Always-hostile people get no dialogue** (owner, chat, 2026-12-07): "people designed to always be hostile (I.e. we have no plans for them ever to be friendly, some are hostile by default but friendly when you've joined a faction I think) don't need dialogue and don't need it checked." The rule: People the records make always hostile (a person built hostile always, people.jsonl aggression aggressive with no way to turn friendly, or a place whose danger row's disposition is hostile, with no faction that turns them friendly) get no talkers row, no lines and no talk check or talk card; people hostile by default but friendly once the player joins a faction (a person row's friendly_on_join) keep dialogue for the friendly state.
- **No status comments on his issues** (owner, chat, 2026-12-08): "Don't do these. Didn't ask for them, don't want them, not reading them." The rule: only acknowledgements, checks, calls and the one closing confirmation per issue are posted on his issues; the four-hourly status and the reminder that asked for it are removed from `owner_inbox.py`, the tick and CLAUDE.md.
- **Black Marsh & Valenwood is the last source for how a piece is used** (owner, chat, 2026-12-08): "the Black Marsh and Varlenwood mod isn't actually very good, so if any of these pieces that we're talking about have been used elsewhere in a different mod, then use those as the primary source first, and only look at BM and V if the piece isn't used somewhere in a different mod." The rule: where a piece (a building, a frame, a door leaf, a fixture, a piece of furniture) is used in more than one mod, how and where it is used (its leaf, offset, scale, setting, what stands with it) is read from a mod other than Black Marsh & Valenwood first; Black Marsh & Valenwood's own use of it is followed only when no other mod uses that piece. With the Nordic rule (The game): a carried building keeps the doors and pieces it ships with or is designed for, in the place they belong, and another mod's use of the same pieces is what shows that place. In place-plan, place-adapt, place-rooms, place-interiors and place-doors, and `newworld/places/rulings.jsonl` (bmv-last-source).
- **Karsh-Naal's arrival scene runs whenever the player arrives** (owner, chat, 2026-12-08): "And actually the arrival scene sounds quite fun. Can't you make it so that if you are at this point in the main quest, whatever time you arrive the people are teleported into place and the scene automatically runs? As long as you are *undetected* by them, so you can sneak up and listen to it if you want. Then when the scene finishes they return to their normal routines from that point." The rule: Karsh-Naal Camp (tribal-camp-m2-m68) has its arrival scene: when the player arrives at that point of the main quest, whatever the hour, its people are moved into place and the scene runs on its own, provided the player is undetected by them, so he may sneak up and listen; when it ends they return to their routines from that point. (It replaces his earlier word of the same day to drop the scene.) As built (newworld/story/scenes/tribal-camp-m2-m68.yaml, kind overheard): it plays while MN04 stands at stages 10 to 14 (the note has sent the player to the camp); Hesseth and Vuxalt are held at the landing fire at any hour, the quarrel plays when the player comes within 1,200 units, a fight ends it, and afterwards they go back to their own routines. The camp is hostile, so nobody there can be spoken to.
- **A hostile camp: every member attacks on sight, nobody is spoken to** (owner, chat, 2026-12-08, of Karsh-Naal): "Please remember that this camp is hostile! So the guards attack you on sight and you can't speak to them." The rule: in a camp whose record's disposition is hostile every member fights, as Skyrim's bandit and Forsworn camps do (captives aside), each armed as who they are; nobody there is spoken to, traded with or walked up to, and no walk checks anyone's talk there. It extends the 2026-12-06 ruling that hostile guards attack on sight.
- **Hearings have real outcomes** (owner, chat, 2026-12-08): "Key thing for the player will be that they never witness any repetition, and can see a selection of hearings across their playthrough if they want, and that any witnessed hearings have outcomes that change the game in some small way and that they can ask the participants about afterwards (including the participants telling them what the in-game consequences were)." And: "Hearing outcomes need to be simpler to implement than all of those, and more real for a player. E.g. who runs a shop, what they have for sale, how much gold they have; could be quest hooks for later (like after a hearing somebody now has a grudge against someone); could be someone gains a valuable item in a locked chest in their house that you could then steal. Those things plus others of that level of 'real for the player'. Must be able to ask someone in the Xanmeer about the outcomes so you can find out if you didn't follow it properly, and also be able to ask the people involved about it, who should tell you but with their own flavour on it based on how they came out of it." The rule: A player never witnesses a repeated hearing, and may see a selection of them across a playthrough. Every witnessed hearing's outcome changes the game in some small way that is real for the player and simple to build: who runs a shop, what it sells, how much gold someone has, a grudge that is a hook for later, a valuable item now in a locked chest in someone's house that can be stolen, and others of that level. Someone in the Xanmeer can be asked about the outcomes, and so can each person involved, who tells them in their own flavour by how they came out of it, including what it changed in the game.
- **A services topic** (owner, chat, 2026-12-08): "Also, add a services topic to standing standard town topics, so people can give you directions to them." The rule: The standing town topics include services: people of a city or town give directions to its services (trader, smith, inn, healer, travel) from where they stand.
- **The studio's light is no guide** (owner, chat, 2026-12-08): "The Xanmeer is way lighter in the game than in the studio so don't put much stock in the lighting from there." Lighting is judged in the game, never from a studio view (place-look).
- **The Xanmeer banner is fine** (owner, chat, 2026-12-08): "Xanmeer banner is fine." The call on the Xeech-Leel's banner design is closed.
- **The Tree-Minders' Hall keeps its door; its panes go opaque** (owner, chat, 2026-12-08): "This will look bad, it will look like the door is going to open onto a rock! Can't you just make the window panes opaque or something?" A one-off for this building in Helstrom.
- **The shared test runs on the final state, before the update** (owner, chat, 2026-12-08): "remember you need to do them after all the currently 'doing' work is done, before then putting everything on the play machine" and "memory optimise the test suite too so we can more easily and reliably run it alongside work". Part of the loop (above): the run on the final state, once all the work being done is done, is the one that counts; the suite is kept light on memory so it runs reliably beside work.
- **A faction's building shows its banners** (owner, chat, 2026-12-08): "What rule told you to move the tree minder's hall banner? I have ruled that I do want faction banners on faction buildings, so the tree minder's hall should have the Sisei-Xul banners. Find the rogue rule and fix it" And: "When I say I want banners 'on' faction buildings it could also be at/by/flanking them etc, basically just there somewhere signifying that the building belongs to that faction" The rule: a faction's building shows that faction's banners on, at, by or flanking it, seen from its approach, so a player can tell whose it is; the Tree-Minders' Hall shows the Sisei-Xul's; a check's finding or a fix never moves them off or away from it (part of "Banners and signs only for what they were made for", above; index A-banners-only-for-their-owners).
- **The bar for work before the walk, doors and looks** (owner, chat, 2026-12-08): "please do not create more work for anything unless it does hit that level [obviously visually broken]"; "the walk will judge any doorway that looks blocked - and this must be *badly* blocked for it to need us to work on it"; and "Door depth issues - do fix those - and the 'opening wider than the door' issues and the overlap. Xanmeer and headroom, leave those. The Xanmeer doors being larger than others doesn't sound like a problem at all to me. But doors not being wide enough or sunk too deep in the wall or standing proud of it are a problem." The rule: before the walk, a check's number alone makes no work: a finding is work only where it stops the player or is plainly broken at a glance. Whether a doorway is blocked is judged by the walk, and only a badly blocked one is work. Of doors, the depth, width and proud classes he named are faults only where a door departs from its maker's sitting relative to its building (Doors as their buildings were designed, below, 2026-12-09); headroom and the Xanmeer's larger doors are no work.
- **Plain flat colours, restated** (owner, chat, 2026-12-08): "I banned all interiors from having these plain flat orange walls. Same for any plain flat colour." (index D-no-plain-single-colour-surfaces)
- **Never cured once with nothing stopping a repeat** (owner, chat, 2026-12-08): "are there any other fixes from things found today that you only partly addressed first time for future? Like you had only partly addressed that room swapping issue affecting doors until I prompted. Have you updated the skills about all these door rule/method changes too?" Then: "Put something in place that somehow enforces you not to do the 'Cured once, with nothing stopping a repeat' thing again" And of the skill line: "slightly wary that 'the line added to it' will lead to a patchwork and break my claude.md rule about updating skills. Think this should instead be a line about how the skill has been reviewed whole and updated cleanly to prevent the issue in future, or similar?" The rule: a cure lands with what prevents the fault coming back, a check or guard in the tools, and the skill that owns the step reviewed whole and rewritten cleanly so it prevents the fault (never a line appended); a cure is done whole the first time, everywhere the fault's shape reaches.
- **Cards are marked automatically** (owner, chat, 2026-12-08): "Why do the cards keep not getting marked? Can we make it automatic?" And of the board: "there's a big list of things that say they're being checked right now, but they're not. The play machine is off. They are queued to be checked. This stuff needs to be correct more automatically, clearly." The landing marks the cards a change cures from its commit message; a card reads as being checked only while a walk session is live on it.
- **Memory charges are measured** (owner, chat, 2026-12-08): "'the wall measurement was again queued for more memory than the machine can ever give it' this seems to happen a lot based on guesses." A job is charged in the machine's memory admission by measure, never a typed or guessed figure: its own kind's measured peaks (the median of the last three and a margin, at most the largest), and what it holds as it runs once that is more. A kind never measured waits for memory alone, starting at the typical measured peak of the kinds like it (else of all measured kinds). A light job (brief, 0.5 GB at most, as measured) passes at once. Processor cores are charged as measured, and a job that has waited ten minutes waits for memory alone. A need above what the machine can ever give fails at once.
- **Helstrom's safe house: the trapdoor and the room** (owner, chat, 2026-12-08): "do the trapdoor … Measure how Skyrim does hatches/trapdoors and get it right in all respects … Inspect the room visually in the studio and think about whether it makes sense for it to be a normal room interior or if it should be a cave room" and "The Chainbreakers safe house room should also be furnished and dressed to read like what it is" A one-off for this building.
- **What sellers sell** (owner, chat, 2026-12-09): "is there anywhere to buy armour in this city (light or heavy)? Remember with all these services, you've said most things you can buy need to be 'useful on the road' but then you've described potters and fishers and stuff, I can't totally imagine what they're going to sell that's useful. Do we have any rulings or stuff in skills or anything about sellers' stock generally as well? Search thoroughly and be sure. We should do. I'm basically thinking that most things anybody sells should have a use to the player. The stuff they sell should make sense for them and who they are. If it only makes sense for them to sell stuff that's not very useful for the player, then we can rewrite a bit who they are so that it does make sense for them to sell something that's useful for the player. When I say it makes sense with who they are, some different points on this spectrum. An Argonian mage from our Argonian magic faction is probably going to sell different things from an Imperial merchant in Gideon or a dark elf in Archon who has trade goods from Morrowind, or a Khajiit caravan seller coming from their province, and so on. Overall, we want the large majority of things that are being sold to be stuff that is, what's the right way of saying it? Something like authored to be part of our province. That doesn't mean everything has to be Argonian, just because it's Black Marsh. Like I said, there are some things that will make sense to have come as trade goods from Morrowind, or from the Imperial province, or from the Khajiit province. Or be ancient artifacts and relics, etc., etc. I'm sure we've discussed this kind of thing somewhere. Find it, and either add a new skill that is related to this, or find if we already have a skill where it would make sense for it to sit. But basically, for stocking what people who can sell you things have to sell, needs to follow a bunch of these sorts of rules." And: "And yeah this sounds like an example of stuff mostly only minorly useful for the player: 'Each sells a different small thing a player wants on the road: food, a fisher's or forager's goods, plain wares.'" And: "how will we get a full spectrum across the province and in our cities of usefulness for players of all levels? Much like Vivek in Morrowind, or other places, Hellstrom is the capital city, right? So it should have some high-level kind of end-game, high-level player stuff for sale, or, you know, available in locked chests with high-level locks and whatever else. But basically, it needs to be worth going to as a low-level player and as a high-level player and everything in between. And one of the things that makes it worth going to is availability of different types of goods that are useful for you at the level you're at and kind of affordable for you at the level you're at throughout the game. When I say goods available, there are various ways in which goods can be available. Skyrim did this through the much hated leveled chest and leveled merchant type approach, where the goods change throughout the game just based on what your level is. I don't want that. I want it to be like Morrowind, where nothing reads your level as the player, and you can see these high-level things, for example, early on, and have to go away and earn the money to be able to come back and buy them. But don't just think of things that people are selling. Look at Morrowind and how that does this across a range of types of accessibility." The rule: A seller's goods: (a) the large majority of a list (three rows in four) has a use to the player (worn, wielded, shot, eaten or drunk for effect, read to learn, crafted or brewed with, cast, filled, or wanted by a quest or recipe), and food and plain wares alone are of only minor use, so no list rests on them; (b) the list fits who the seller is: their people, faction, origin and trade (an Argonian mage of the order, an Imperial merchant in Gideon, a Dunmer in Archon with Morrowind's goods, a Khajiit caravan); (c) where a person's trade yields only goods of little use, the person is rewritten a little so that selling useful things fits them, never a padded or useless list; (d) the large majority of goods are authored as of our province, with imports from Morrowind, Cyrodiil and Elsweyr and old relics where the seller's origin or the place gives them, made-here first and carried-in rarer by road distance; (e) a city or town offers armour, light and heavy, at a seller at least. Every place is worth visiting at every level: a city, the capital above all, holds goods for every level and purse, the highest seen early and bought later, by Morrowind's means of access (sellers, locked and guarded stores and more), nothing reading the player's level (decision 0035); the spread per kind of place follows the measured Morrowind study. Checked by tools/places/stock/useful.py in the stock check.
- **Things are laid as they would lie** (owner, chat, 2026-12-09): "all these things need to be laid correctly, earlier I noticed salmon (*for example*) balanced on their fins not lying on their sides, somewhere." A fish, a loaf or any loose thing rests on its side or its base as it would lie, never balanced on an edge (place-interiors).
- **Sellers' stock, confirmed whole; Helstrom's high goods** (owner, chat, 2026-12-09): "Happy with everything in the 'what we already have on sellers stock' list plus the new additions, make sure the full set of rules are all consistent with each other." And: "Helstrom's ceiling : make it allow high level goods of an appropriate Argonian kind (including ability to buy high level Argonian style spells and potions and potion-making ingredients/equipment)" The rule (with "What sellers sell", above): Every place is worth visiting at every level, nothing reading the player's level (decision 0035): the open sale reaches the band's tier (a camp T1, a village T2, a town T3, a city T4, a capital T5 at three sellers or more, a few units each at the item's own value; reach.json traders.reach), traders' gold stays vanilla times the band; a P3 place or above shows fine owned things in plain view; a capital owes an S5 store (Master or key-only, guarded) of its ceiling tier with a named key holder (reach.json security_reach); trainers' caps and spell and enchanting sellers follow the band; places also offer goods by named people's fine things, rank rewards, quest rewards and nearby hoards where their record, quests and faction lines give them. A capital of an Argonian people sells its high tiers of Argonian kind: gear, spells of our Argonian magic, potions, alchemy ingredients and apparatus (Helstrom). Checked by tools/places/stock/spread.py in the stock check. The lead's reading of Morrowind's access types (report of 2026-12-09), in the owner's order's service.
- **The tick checks what the skills owe** (owner, chat, 2026-12-09): "Add to the 20-minute tick definition for yourself, and so that it will get picked up by all future agents too, to do the thing that essentially I just did, where I asked you to check which things were being updated in the skills and which were not, because you found that it was only partial and some things were being missed. So I need you to, as part of your every 20-minute tick, do that check for me. Have a look at everything from, I don't know, some sensible period of time looking backwards, and per my various rulings, figure out what I would want updated in the skills. Again, obeying our usual rule about updating skills and leaving them as a clean recipe, and not losing important stuff from earlier in it, but also making it internally consistent. And then figure out if any of that is not being done or been done properly, or has only been done or is being done partially, and sort it out, basically." The rule: Every lesson the work teaches reaches the skills, whole and clean: a fault a walk, a check, a red or the owner shows is generalised into the recipe of the skill that owns the step where it is first prevented (a new skill where none does; recipes sized to the source's quality), never an instance and never a line appended: the skill is read whole and rewritten as a clean recipe, internally consistent, nothing important from before lost. A cure lands with what stops a repeat: a check or guard in the tools and that skill rewritten (`Cures:` with `Guard:` and `Skill:` lines, enforced by make land); a cure is done whole the first time, everywhere the fault's shape reaches. At every two-hourly projection tick (owner, chat, 2026-12-25) the work since the last skills review (or the walk session in progress, if longer) is looked back over: every fault, cure, red, ruling and order, says the shape each teaches and the skill that owns it, reads that passage, sorts each into in the skill, on its way, partly there or missing, and the partial and missing are given out and sorted in that tick (tooling/projection-tick.md, the skills review).
- **Work batched into sets, all at once** (owner, chat, 2026-12-09): "I told you I want everything pretty much, as [far] as possible, worked on sort of at once, but as in batched up into sets and dished out to the lanes, rather than one lane per card" (the rule of one agent per set of tasks, above).
- **The time-left page reads the actual truth** (owner, chat, 2026-12-09): "The time left artifact is all over the place. ... Can't the artifact just read from the actual truth??" And: "Yet again, the time-taken artifact disagrees with itself. There are mismatching numbers on the line chart versus the cards. There's a load of stuff that says it's not being worked on. Is that true? If it's not being worked on, why not? I told you I want everything pretty much, as as possible, worked on sort of at once, but as in batched up into sets and dished out to the lanes, rather than one lane per card, or whatever. It says nothing is being checked right now. Is that true? But also, overall, it's internally inconsistent with itself anyway. Internally inconsistent. Please review that whole artifact entirely, because it's clearly become a bit of a patchwork mess. It doesn't feel like I'm asking for very much. You know what is being worked on, and what is done, and what is being checked, and what is not started, and what is ready to be checked. So it really should not be that hard to present that information in a live way, consistently and correctly, for me to view. You've got all the ledgers and progress markers and whatever for it, haven't you?" The rule: The time-left page reads the actual truth and agrees with itself: it is one state made by one function (tools projection.state/assemble) at one moment from the ledgers, the cards' marks and the live walk record, and every number on it (each card's one column: not started, being worked on with its owner, ready to check, being checked only while a walk is live on it, done; the counts, the headline, the chart's newest point) is drawn from that state. An item whose every step before the look in the game is done counts as fixed, ready to check; an item with a fix owed is the gap, listed by name and by projection.py --gap; the owner's own confirmations are counted nowhere. Time spent, time left with a range from the logs, progress over time and the movement of past estimates are recomputed every couple of hours. Nothing known shows as not being worked on unless a stated dependency or a measured limit stops it.
- **Walkers reason; tools are the backstop** (owner, chat, 2026-12-09): "do not quietly slip back into trying to do lots of the walk checks by blind script and tool. We should be leaning more on agent skills and reasoning (they *can* decide to use *some* automated tools when appropriate though) ... They should be using their (highly capable) reasoning and making judgments at each step, not just rigidly following on rails without taking any initiative ... always be slightly skeptical about camera angles and positions ... try out different vantage points or make other adjustments" And: "I think the walkers should also use a bit of initiative to understand whether something that appears not to have worked may be due to their own process ... steer them (in the skill) to proactively do this and reason through these situations, so it can react live rather than having to hand back to you ... These agents are smart, let's use their reasoning capabilities." Walk behaviour faults go into the walk skill and are "part of your 20 minute tick check too". The rule: A walk is the walker's reasoning, with tools as its backstop: hand-driven by an agent judging by eye at each step, never a scripted route, an automatic verdict or a pass computed from state; the walker may choose some automated tools where they serve. It is sceptical of every camera angle and position: a recorded or planned stand is a starting suggestion, and it moves, turns, steps back, goes round, tries other vantage points until the thing is framed, takes many captures and asks of each whether it shows its subject or is a capture fault; anything with depth is judged from two directions about 90 degrees apart, once from low or above where height matters, a fault opening only when a second angle agrees, and an absence is checked before it is reported. When something seems not to have worked, it first asks whether its own process caused it (the stand, the console state, the timing, the camera) and reasons it through live, rather than handing back. The still it judges by is what the row records; its list's order is its own to change; a cure is re-checked from the recorded spot as its starting stand. A walker's own fault of method goes into the walk skill, and the lead's tick checks for it.
- **Menus are navigated by the walker's hand** (owner, chat, 2026-12-16): "Navigating menus shouldn't be a tool anyway, should be agent hand driven". Every menu in the game (new game, confirm, race menu, name) is navigated by the walking agent, still by still; no tool scripts menu key presses. `walk_ready.sh` stops at the main menu. Reconciled into the index row D-hand-driven-checks-no-blind-scripts.
- **Overheard scenes make sense to the player** (owner, chat, 2026-12-09): "With the hearings you can overheard as a player, it is very important that they must actually make sense to a player listening to them with very little context! Or at least, with the amount of context that we know they have at that point in the game ... This should be built into the skill for overheard scenes. Also should be designed so that the flow of conversation makes sense logically" (owner-bar, People and talk). The recipe is dialogue-write, sections 4 and 6 (the listener test). Of the sap camp's scenes: "only change them if the listener finds some really substantial fault".
- **Ultra terse again** (owner, chat, 2026-12-09): "Now go back to the ultra terse message style for every single message apart from direct responses to a question I've asked. For you and all subagents."
- **Being checked now is the whole walk underway; queued is what it leaves out** (owner, chat, 2026-12-09): "The being checked in-game now bit of the time left artifact should contain all of the items that are assigned to the walk that is currently underway. Doesn't mean which card is literally being looked at right now by the agent ... The things queued in the queued section should be things that, for whatever reason, aren't going to be included in that walk or set of walks" (the time-left page, above).
- **The known line rarely rises** (owner, chat, 2026-12-09): "the known line ... should very rarely go up. It should only go up for genuinely new things that are genuinely really broken, and that anything that is new but doesn't meet the level of what I mean by really broken that I've described before gets recorded somewhere but not included in this pile of work ... the things that the agents see, if they're recording them as a fault, is reopening a previous card ... if there's faults with that work, that's not new, that's reopening the piece of work." A fault of a card's work reopens that card; only something genuinely new and really broken is a new card; anything new below that bar is recorded apart, never in the pile.
- **Installed mods are never thinned** (owner, chat, 2026-12-09, of 3,117 installed-mod files an "unused files" cut had deleted): "they may not be in use yet but could still want to use them later of course!" Every file of every installed mod stays on disk, used yet or not; a mod's files are not rubbish (the tidy and bloat rules, Machines and money).
- **Hearings play only with the player there** (owner, chat, 2026-12-09): "there's no point hearings playing when the player isn't there. It should be: * First time you go into the Xanmeer during hearing hours, the first one plays (as we'd already planned) * Then every subsequent time the player is there during hearing hours, if it's been at least 2 game days since the last one, the next one in the queue plays. We can have the game teleport the relevant parties there for it when the player enters the Xanmeer door. * Once they've all been played once, that's it, there are no more." (built at 8f3ff9601).
- **A walker listening to a hostile camp's scene is set undetected** (owner, chat, 2026-12-09): "you will need to console set the walker to undetected so they can listen to the scene, otherwise they will obviously still get into a fight"
- **Every walk is filmed** (owner, chat, 2026-12-09, asking why no film had reached the time-left page since 7 December): "do film going forward per what I asked for" Every walk is filmed whole and its films, cut by place and quest, reach the time-left page.
- **Doors as their buildings were designed** (owner, chat, 2026-12-09, his final word on doors, with authority to "overrule or delete older rulings and change checks and so on comprehensively"): "every building we place should either be something that was never designed to have a door in the first place, like an open tent or a platform tower or whatever; or something that *was* designed to have a door. (We don't want "closed" buildings that are un-enterable). If they had a loaddoor in their original game/mod, then we should keep it with exactly that door in exactly the sitting that it was used there. It should essentially be treated as part of the wider building mesh: always kept exactly as it is *relative* to the building/wall/broader thing it is part of. (So if the building is moved, or swapped, or it's in an interior that is swapped, the door goes with it and the new one comes in from what was swapped in). Never swap them out, for Nordic reasons or otherwise. Rules about building seating and sinking should be applied to the building, with the door moved with it. If this results in part of the door sunk underground, and if that was what happened in its source game/mod, so be it. People have designed these buildings with their doors so let's just use them as designed everywhere." Earlier, the same subject: "Surely buildings should be using whatever doors ship with them?" (2026-12-07); "use the doors that ship with the building (or that the building is designed for), in the place where its maker put it!" (2026-12-08); "Market cave - if the source has the door on the front of the porch just put it there." (2026-12-08); "why don't we just do them exactly the same as one of the other now-known-good ones of the same building model?" (2026-12-09). The rule: Every building we place is either one never designed to have a door (an open tent, a platform tower) or one designed with a door; no closed, unenterable building. A building whose source placement has a load door keeps exactly that door, in exactly that sitting relative to the building, treated as part of the building's mesh: when the building is moved, swapped, seated, sunk or scaled, or its interior swapped, the door goes with it, and a swapped-in building or interior brings its own door. A door is never swapped, for culture or for anything else, and never refitted, re-seated or re-scaled apart from its building; seating and sinking rules apply to the building, with the door moved with it; a door partly underground as in its source stays so. Our pair is re-pointed to our room, in and back out. A door is a fault only where it departs from its maker's sitting relative to its building, or where the player cannot pass it; before the walk a check's number alone makes no other work, and a doorway is judged blocked only by the walk and only when badly blocked. The lead's calls on what his words leave open, his to overturn (2026-12-09): (i) a building designed for a door that its source placement left closed takes the door its maker hangs on that model in another placement, exactly so, a placement in another mod read before Black Marsh & Valenwood's; where the maker never hangs one, the building is swapped for one with a door or left out; (ii) an opening no source building owns (a quest hatch we add, a kit room's inner door, a gate) takes its kit's or source's own pairing where one exists, whatever its culture ("doors and hatches I am always fine with being Nordic"); (iii) a leaf re-pointed to another room is still the same door in the same sitting.
- **One who must leave at the end of a talk leaves behind a fade** (owner, chat, 2026-12-09, on F020, Sesk's cage in MN04): "If Sesk leaving is proving difficult, you could have it be one of those where after you complete the relevant bit of the conversation and she says farewell it fades to black and back and then she's gone (teleported off)" The rule: A freed captive, or anyone who must leave at the end of a talk, leaves behind a fade: the stage their last line sets fades to black, switches them off (and on where the story has them next) and fades back; they never walk out of a cage (MN04's Sesk; the quest compiler refuses `freed`).
- **The skills are one modular, routed system, built with what carries over from code** (owner, chat, 2026-12-09): "On skills, get mentions in specifically about treating the skills analogously to code - modular, functional/functionised etc. and as part of the tick you should be reviewing whether the system is creeping away from this, and you have the freedom to restructure if necessary as well as tweak." And: "'but scattered across four skills' - 'scattered' is perjorative, if they're intentionally modularised into multiple skills that are correctly connected and routed to each other that's ok. If they are genuinely scattered unintentionally or in a way that is poorly designed or connected that's bad. This is a general principle for us in fact, get it in a ruling and I guess in the overall skills readme. Our skills system should be modular and functional, like code would be really, cleanly documented and routed/connected in a well designed network. Get this in claude.md too, and in the tick definition as part of the bit about reviewing and updating the skills system." Later the same day: "Wait do we need skills to have inputs and outputs? Is that the right way of thinking about 'treating them as code'?" (answered: no, a skill is a recipe a person follows, not a function called with arguments) and "On the skills thing and rewording, yes please do it". The rule: The skills are one modular system, built with what carries over from good code; a skill is a recipe a person follows, not a function called with arguments. Each skill has one job and is the only place that thing is said: it says what it owns, when it is used, and which skills it relies on and passes work to. Nothing is duplicated. A job is reached through its map (place-system, quest-system, place-npcs for a person), which says when to open each skill, and every part of a job is owned by exactly one skill that a map routes to; a part living only as a clause inside another part's skill is a fault. Several skills for one subject are right when designed and routed, wrong when unplanned or unconnected. A skill is reworked (split, merged, re-routed) when it grows a second job or drifts, never patched; it reads as how to do the thing, never as history, internally consistent, nothing important from before lost. At every two-hourly projection tick a Sonnet agent reads whole each skill changed since the last review, against the README, the maps and the owner's rulings since, for drift (a skill doing two jobs, one thing said in two skills, a part no map routes, a section grown by patches, a line in the wrong skill, a stale line on what a skill relies on or passes on, a ruling with no line in the skill that owns it); the lead gives each finding to the agent that owns the skill, or has the system restructured, not only tweaked, in that tick (.claude/skills/README.md; tooling/projection-tick.md).
- **The province's benign wildlife is the ecology plan's, everywhere** (owner, chat, 2026-12-10): "Calm animals - I never said I need to see them at each place! Insects and birds yes fine. But the other calm animals I was asking about were always those that we have designed to be in the countryside between places." And of #118 item 8: "not just on the ways, I mean across the province in general - don't you get this? We have a whole ecology and wildlife plan and set of research that this is supposed to be based on. I am saying from my last walk it felt like it hadn't been implemented as I went to a load of spots and couldn't find the benign animals (otters and turtles and a whole tonne of other things are supposed to be there, locally and regionally tailored)." And: "our density should be higher generally, as our province is more lush and tropical. Use a reasonable ratio for ours to Skyrim for each cell based on its local climate and ecology (e.g. dense jungle probably high ratio than open grassland area, that's just one example)" The rule: The province's benign wildlife is the ecology plan's (docs/design/ecology.md and its research), by region and locality, across the whole province: otters, turtles and the rest where the plan puts them, locally and regionally tailored. The test of it (#118 item 8) is the plan against what a player meets anywhere, not at the ways in alone. At a place, insects and birds by day, laid by the tool and by hand, and no check fails a place for lacking one (owner, 2026-12-26: "in fact I do want them ... I meant get rid of the test"); calm animals are the countryside's, between places, as the plan designs them; no rule or check asks for a calm animal at a place's way in. Its density is higher than Skyrim's: each cell a reasonable ratio of ours to Skyrim's by its local climate and ecology, the ratios in docs/design/ecology.md. And: "Should behavior be what the mod creator authored for it? Which I imagine itself will usually have been based on a variant of Skyrim. Sometimes I suppose we might want to override the mod author, but you should check what the mod author's behavior was and then make that choice intentionally, not unintentionally." A creature keeps its author's behaviour as its mod's record stands; a change is a deliberate, recorded override with its reason, made after checking what the author set, never a side effect of our tools. And: "but there aren't supposed to be wild animals inside towns and cities? (Can be some domesticated of course if appropriate)" No wild animal stands inside a settlement's ground; insects and birds there are fine, and domesticated animals the place's own files set are allowed (the ecology stage's placer check fails any other wild kind on a place's carried ground).
- **How a walk judges and investigates** (owner, chat, 2026-12-10): the walker, "before any verdict, fault or done, ask "is there any way I might be measuring or observing this thing incorrectly that would invalidate my ruling on it, i.e. would reverse my judgment"; if yes, "what simple thing could I do to check? E.g., scrolling through the dialogue lines to check if one is just off screen rather than absent, or observing a physical thing from a different angle"; iterate "until it's confident in its judgment that a thing is either done or a fault"". Once sure of a fault: "are there any in-game trials or tests that I could run to help find out the root cause of this fault? If yes… do those trials… The key thing is to get the right set of trials done, thereby enabling us to more effectively get to the root cause of a problem and fix it on the next iteration, rather than having to do lots of back and forth between fixes and walking… properly investigative… not get stuck in that loop forever." And of a trader that would not trade: "while game up and agent walking - have it reason and try out as many different things you can think of to find the root cause. If/when it comes back to you as a card to be fixed, do a deep dive into skyrim's traders (measuring from real game, as thoroughly as possible, including broader things that might affect them) and compare with our mod - what is different, what could be stopping ours working. This feels very basic tbh it shouldn't be hard to have a trader able to trade." The rule: Before any verdict, fault or done, the walker asks whether it might be measuring or observing the thing wrongly in a way that would reverse its judgement, and if so does the simple check that settles it (scrolls the dialogue for a line off screen, looks from another angle), iterating until it is confident the thing is done or a fault. Once sure of a fault, it asks which in-game trials would find its root cause and runs them while the game is up, so the next fix is the right one, not a round of fixes and walks. Trials are rows in a file per fault, each with its prediction written before it; the fault's owning agent is told and may send trials while the game is up; trials stop at a proven cause, or when two rounds add nothing, about 30 minutes a fault unless it stops a player (the lead's calls on recording and hand-over, 2026-12-10). A fault that still resists, back as a card, is studied against how Skyrim's own does that thing, measured from the real game as thoroughly as possible, broader things included, before it is changed. (With "Walkers reason; tools are the backstop", above.) Then: "'a thing looked at from two more angles and nearer' and from further. Make it clear that these are all examples only and that the agent should use its own reasoning and initiative."; of the trial kinds: "it should consider them but also other situational things case by case depending on the fault"; and "With visual faults, I am also happy for it to try (for a bit) moving things using the console and see if it can find a seating/alternative that looks right. Must also be able to reset, and if this moving stuff is likely to cause issues for anything else then it may need to restart the game or the walk or something afterwards, you decide." And: "'each trader ten times' overkill make it 5." Every check named (a thing looked at from two more angles, nearer and further; the trial kinds) is an example only: the walker uses its own reasoning and initiative, and considers other trials case by case by the fault. With a visual fault it may try, for a while, moving things by console to find a seating or an alternative that looks right: the originals recorded and restored, about ten minutes a fault, the seating it finds handed to the owning agent as proposed values, no verdict in that cell afterwards until a clean save is loaded or a fresh game started, and a door never moved apart from its building (the lead's calls, 2026-12-10). A thing that can vary from try to try is tried five times. And: "some causes won't be findable through in-game trials… And may need to come from inspecting the code. So I suppose to some extent this may need to be done by code-side agents and walk agents at the same time, or by the walk agent also having the ability to inspect the code directly. Please decide for me." A cause the game cannot show is sought in the files too, both ways at once (the lead's decision on his order, 2026-12-10): the walker may read, never edit, the place files, built records, tools and skills; the owning agent works from the files side in parallel and sends predictions; one trials file per fault holds the live rows and the files rows; a cause the game cannot show further is closed files-side and passes to the owning agent, whose cure names the live trial the next walk runs.
- **Helstrom's Market Cave is public** (owner, chat, 2026-12-10): "The cave should be public regardless."
- **Helstrom's South Gate: the nine creatures labelled calm go** (owner, chat, 2026-12-10): "remove them." A one-off.
- **A person's voice fits them** (owner, chat, 2026-12-10, on traders): "Can't we just make it so they *don't* *need* a recorded audio voice? Otherwise you're going to end up giving them weird voices that don't match their race and gender and age?" A person's voice fits their race, sex and age and is never changed to make a service line work; our service lines do not depend on vanilla recordings.
- **A town scene that will not play waits for the next session** (owner, chat, 2026-12-10): "the general town scenes that we're talking about, if they're like overheard or overseen scenes, a bit like the hearings, if we can't get them to work right now, that's not the end of the world. I wouldn't necessarily, that's a like plainly really broken thing. I think that could be a thing that we come back to in the next session after I've had an opportunity to play the game and see how it feels." And of the later list's visual faults: "I agree, I think, on not doing the hours on trials on them, and on not making the fixes for them now." The rule: An overheard or overseen town scene that fails to start or play is not plainly broken: it goes on the later list and is returned to in the next session, after the owner has played; the later list's visual faults likewise get no trials and no fixes now. Listen rows are still walked and their faults recorded; trials and fixes of a scene fault on the later list wait for that session. Helstrom's F086 is on the later list for this reason (a one-off). (With "Burn down the known work", above.)
- **Three later-list faults fixed now** (owner, chat, 2026-12-10, of empty market stalls by day, a pot steaming with no fire and an arch leading to a blind wall): "Ok these ones do fix them please." Helstrom F091 (empty stalls) and F103 (the blind arch) and Ashgate Landing F024 (the pot with no fire) come off the later list. A one-off.
- **A planned animal kind with no animal is dropped** (owner, chat, 2026-12-10): "'five planned kinds that have no animals.' Just drop them from the plan." The five kind-and-region rows with no animal leave the ecology plan.
- **A player never arrives facing the door** (owner, chat, 2026-12-10, of arrivals turned to face the door): "This has happened a lot. Sort it out in the skill, please." The rule (with Doors as their buildings were designed): A door's arrival is its maker's spot and turn, kept with the door; an arrival we author faces into the room or along the way on, never back at the door. The door skill's recipe and the door check prevent a wrong turn.
- **Right first time, again** (owner, chat, 2026-12-10, on the empty stalls and the pot and forge with no fire): "As always, get the skills updated so things like this are right first time in future." (The cure-and-prevent rule: every cure carries its guard and the skill rewritten.)
- **Helstrom F103 forgotten if lost** (owner, chat, 2026-12-10): "'The arch that leads to a blind wall' if you've lost this location then fine, forget about it." A one-off.
- **A failing check says what it found** (owner, chat, 2026-12-10, of a check that failed with a count and no detail): "This check should be made to record what is there" A check that fails names what it found (the thing, its id, where, what put it there), never only a number.
- **Walk films in first person throughout** (owner, chat, 2026-12-10): "the camera seems to be somewhere between first and third person, which is not great… it sort of clips into the head of the player quite a lot. I think just make it be first person throughout." Going forward: "Don't get distracted and make the work on this interrupt the other work, but just for going forward"
- **Walk films narrated** (owner, chat, 2026-12-10): "we seem to have lost the nice narrative style captions on it that we used to get. Like, it used to say stuff like, 'This is Jalvisa, an Argonian fishing village. We're going to walk around and check blah blah blah.' … I want to know its thinking as it's going along and what it's picking out as faults versus shown good" Each film carries the walker's narration as captions: where this is and what is to be checked, its thinking as it goes, each verdict as a fault or as shown good.
- **"Name" as a verb is banned** (owner, chat, 2026-12-10, on "Sesk named Cuts-the-Old-Knot" in MN05, strengthening 2026-12-06): "it's the use of name as a verb that I don't like and I want to ban. Don't just do a like-for-like swap. That whole thing should be structured and expressed differently in situations like that. It could be Sesk told you about cuts the old knot and her role or something, or just like spelled out better, basically. Just don't use named like that. This doesn't need to be something that gets rewalked, just change the text everywhere this is used poorly like this and I will trust that it's fine." The rule: "Name" as a verb is banned (names, named, naming, for saying, listing, telling, introducing or pointing to): the sentence is restructured and spelled out, never a like-for-like swap of the verb ("Sesk named Cuts-the-Old-Knot" becomes "Sesk told you about Cuts-the-Old-Knot and her role"). The noun stays fine: a character has a name ("her name is Tsaxi-Rei"). Every text a person reads, in-game text and our documents alike; the text is changed everywhere with no rewalk. Prose linter B27 flags it.
- **A walk film is made for the owner to follow** (owner, chat, 2026-12-10): "The last Helstrom video also just had loads of shots which were like the camera pointing right close up at what looks like a tree or a plank of wood or something, with it being like the agent is trying to walk into it. This is not particularly fun to watch. These films are supposed to be interesting for me to view and for me to follow what was being checked, and so I can see myself how it looks and a bit of how it feels in the game." The rule (with "Walk films in first person throughout" and "Walk films narrated", above): A walk film is made for the owner to watch and follow what was checked, and to see for himself how it looks and a little of how it feels: in first person throughout, never between first and third; narrated as captions (an opening line saying where this is and what is to be checked, the walker's thinking as it goes, each verdict as a fault or as shown good); each thing checked shown framed from a few paces, then approached; no footage pressed against a near surface. Going forward, without interrupting other work.
- **What keeps main not ready, and what stops an update** (the owner, 2026-12-08: "no tool refuses an update" and "every red fixed updates a skill"; 2026-12-10: "Just force the update to happen. Then in parallel sort out these tooling faults and any others"; 2026-12-11: "If you have that situation again where the only reds are caused purely by tooling faults or miscounting or whatever and not representative of genuine faults, then like before push the update through and fix the faults in parallel"): Main is marked ready only when nothing is owed: a cured red without its lesson in a skill, a unit test red, or a map marker off each keeps main not ready, and the lane check and the tick enforce the lesson. The update is never refused for any of them: it copies the newest commit whose game files (places, quests, the world file sent whole) passed every place and quest check, pinned at its start, and says each owed thing first and loudly in its summary. The update stops only for what would put a broken or unchecked file on the play machine: a place or quest red with no earlier version that passed, a world file changed since its checks (never sent then), a copy that stopped part way, or one of our SKSE plugins not loaded. When the only reds are tooling faults or miscounts, not genuine faults in the game files, the lead runs the update at once, pushing it through any stop that comes from the fault, and the tool is fixed in parallel (owner, 2026-12-11).
- **A showcase film of the province so far** (owner, chat, 2026-12-10): "Once this walk has finished, can you get an agent to hand-walk and film a showcase video for me of the province so far? Some nice overall viewpoints and a showcase of the best/most distinctive/most black marsh/most interesting things about the places we've built so far. To give someone an intro to the game we're building. Have an agent visually inspect the film and cut it nicely. No cheesy advertising or trailer type captions, keep them measured and factual and lightly narrative, similar style to what we had on the walks before. Put it on the artifact for me to download." Once the walk in progress has finished, an agent hand-walks and films a showcase of the province so far: overall viewpoints and the best, most distinctive and most Black Marsh things of the places built, as an introduction to the game; another agent inspects the film by eye and cuts it well; it goes on the time-left page for him to download. Its captions, as on every film of ours, are measured, factual and lightly narrative, never advertising or trailer wording.
- **Every distance carries its unit; the insect row closed** (owner, chat, 2026-12-10): "Wildlife finding - skills updated? Including walker skill. Nothing anywhere should be making that unit mistake.  Let's call the insect row closed. How is it on the other benign wildlife?" No tool, skill, note or report gives a distance without its unit or reads game units as metres (F127 was such a misreading: 43 to 181 m from every way in). The insects-and-birds part of #118 item 8 is closed by his word; the rest of the benign wildlife stays open.
- **A hanging sign hangs from its crossbar** (owner, chat, 2026-12-10, on Chuxee's stall sign in Helstrom): "Sign hung wrong, very obvious. It's attached by the disc not the crossbar. We have had this before. Agents placing them must do so using their proper full mesh and must attach the end of the crossbar to something." Earlier (2026-12-01, in session): the hung sign's cross beam must meet the stilt it hangs from. The rule: A hanging sign hangs from its crossbar: the sign is placed with its proper full mesh (beam, ties and disc or board together), and the end of the crossbar is set into or against what holds it (a post, a stilt, a wall or a beam), never the disc or board touching it while the beam floats. Of two findings of the new check: "'A Xanmeer banner: The cloth lies against its stone pedestal.' Pretty sure that's fine. And the Ashgate one if it's placed the same way as the banner that it replaced in the source" The rule is about a hanging sign's bar end meeting a post, beam or wall: a banner's cloth lying against its own pedestal or stand is fine, and a sign or banner sitting as the source's own did is fine.
- **Agents on Fable 5.2 medium until 11:00 UTC on 2026-12-11** (owner, chat, 2026-12-10): "I have a lot of weekly usage left. Temporarily, change all opus subagents to fable 5.2 medium. Set yourself a reminder for 11am UTC 11th December 2026 to change them back again to what they are now." Done in each agent's frontmatter (e5220fa1e) and turned back at that hour.
- **Map markers, the main menu and the interface styled as designs only** (owner, chat, 2026-12-10): "Create new map markers, one sheet with the Skyrim ones as reference, our equivalent for each of them, more appropriate for our province and cultures. E.g. one of them should be a Xanmeer. Use a high quality image model from Fal. / Homepage/landing page - it is still skyrim's - design a new one for us. Research how in modding guides. Measure how skyrim's works. I want it fairly simple like skyrim's, but clearly our own. Create mock-ups or ideally real screenshots if you can without interrupting the main work. Title text art too. Do loops with you inspecting and iterating . / General UI styling - research and plan how we can overhaul this too. Find modding guides. colour palette consistent with our in game and atmosphere colours and sensible for our setting. Font. Create mock-ups as above. Do loops with you inspecting and iterating. / None of this new visual should go in the main game until I approve. / Crucial that none of this interrupts the core work, that remains the priority, this is just stuff to use up our spare token allowance" Designs only, outside the pile, never slowing the core work; nothing enters the game until he approves (nw-art A24 to A26). A few minutes later: "The general UI and theming is about every single screen you would ever see that has UI on it when playing the game btw. Everything needs to feel part of a very high quality overall consistent design system. You can use fal generators as part of his you do this if you want, you decide. Research online best methods for Claude code and image generators for game UI, and how to make it not "look AI". Be thorough in research. Compare with your own initial thoughts based on your own encoded knowledge." The interface design covers every screen with interface on it in play, as one high-quality, consistent design system; Fal generators may be used where the designers judge they help; the methods come from thorough research online (Claude Code and image generators for game interfaces, and how to keep it from looking made by AI), compared with what the designers already know.
- **The showcase film in high definition, at every time of day** (owner, chat, 2026-12-10): "With the showcase film, include a variety of times of day so we can see some nice dawn, day, sunset and night shots (including a night shot of Helstrom with lanterns and lights lit etc)" and "I need the showcase film to be high definition as well".
- **The next showcase film shows the quests in order** (owner, chat, 2026-12-11): "After this walk, film me another high definition showcase. But this time I want more gameplay, and I want it in quest order: starting from new game in the hold, going through the conversation with Okeeh, out onto the deck and looking around at the dawn scene, speaking with Dralin, then the approach to the Weir place, the crocodiles and the moss, then jal veesa (view point and a bit of navigating it), Weeltul and Vosh-Leera, then the hide camp (sneaking and undetected), finding the note, vosh leera again, taking the rootworm, arriving in Helstrom, asking for directions, exploring the hist area and pool and the shopping areas, trading with someone so we can see some particularly Argonian weapons and armour on screen, then finding the Xanmeer, seeing one of the hearings, walking to the back room, and the introductory conversation with Nesh-Deeka. (Is Karsh naal camp supposed to be in there somewhere? If so include that too, sneaking and undetected, overhearing the quarrel, then speaking to Sesk, then fighting the bandits - can have that be cut such that we see the player becomes detected and get attacked and take a few hits, then it cuts to the bandits dead (so the agent can just kill them via console), then we see you taking the key from the leader's body and freeing Sesk, then the final Sesk conversation)." The film rules of 2026-12-10 stand (times of day, measured captions). The card is `ask:showcase-quest-order`, its steps filmed and published.
- **The same hat on several people is a fault only when not authored** (owner, chat, 2026-12-11, on Helstrom F094): "this isn't necessarily a problem ... would be fine to deliberately author that if we wanted (e.g. if it's a uniform or local style or a trade signifier or something)". The rule: place-stock may give a group one piece when the place record or its people source says why, the reason on the stock rows; otherwise each person's headgear is their own; whole outfits stay one to a person, guards' issue apart, and the people never look alike. Row `same-headgear-authored-or-varied` in `newworld/places/rulings.jsonl`.
- **Which way a person stands at their work is no fault** (owner, chat, 2026-12-11, on Helstrom F133, a shopkeeper side-on to a buyer 3.5 m from her door): "tbh don't think this necessarily sounds like a problem, people turn to face you when you speak to them, as long as she's not just face planted into a wall or something weird." The rule: a person turned any way at their work is not a fault; it is one only when they face a wall or a piece close in front of them (a body's length, the draft check's facing test) or something plainly odd. Row `facing-at-work-is-no-fault` in `newworld/places/rulings.jsonl`.
- **Design rounds are iterated to their bars; a choice is his only in his words** (owner, chat, 2026-12-11, on the map-marker rounds): "You said I chose a thin edge at round 2, I never did. And your job is to iterate these rounds until whatever necessary bars are hit." The rule: a design he ordered (the map markers, the main menu, the interface's styling) is iterated by the agents until every measurable bar is met before he is shown a round; a choice is put down to him only from his own words, quoted.
- **Every place has a map marker** (owner, chat, 2026-12-11, on the 143 places with no marker type): "Yes of course fill! ... Do it sensibly based on what each place is. And fold into the work on designing new icons." Done in c9f95594f: `tools/newworld/world/mapdata.py` gives each place the type Skyrim gives the same sort of place; row `every-place-has-a-map-marker` in `newworld/places/rulings.jsonl`. The game files' map markers are refreshed by his next world rebuild.
- **Map markers in bone and obsidian; his page shows the final set** (owner, chat, 2026-12-11): "Do the obsidian and bone ones only, I don't like the others." and "I need to see the final best set, what each is used for and why, against the Skyrim original." The rule: the finish is bone and obsidian only; his page holds the final best set, each marker beside the Skyrim original with what it is used for and why; the working goes on a second sheet.
- **Helstrom's Market Cave is lit as a cave** (owner, chat, 2026-12-11): "it's way too bright and harsh and over lit. Should be lit like cave interiors normally and with a few light sources (lanterns or torches or whatever)." Row `market-cave-lit-as-a-cave` in `newworld/places/helstrom/rulings.jsonl`.
- **The actual 3D mesh shape, always; a hovering ware is plainly broken** (owner, chat, 2026-12-11, on a dagger and sword hovering over their display in Helstrom): "the dagger and sword on display are just hovering in the air! This meets the 'plainly broken' bar. ... Always, for absolutely everything, agents must be considering the actual 3D mesh shape, not bounding boxes." This strengthens the ruling of 2026-11-21 (we build with real shaped meshes, not boxes), now one index row, A-real-meshes-not-boxes; a ware or any thing hovering above its surface meets the plainly-broken bar of the walks.
- **A walk film shows each check whole** (owner, chat, 2026-12-11): "I keep seeing captions like 'we are going inside this house to check x, in we go' then it just cuts to a completely different check somewhere else. I want to see the whole progress of an actual check, with just the idle/console/'staring at a wall' frames cut out (and others that are like that). I would rather see fewer checks mostly whole rather than little bits of many checks. Don't go back and refilm done ones, but do fix it for those going forward." Merged into the walk-film rule (index row D-walk-films-for-the-owner).
- **A trader's wares on display are their own** (owner, chat, 2026-12-11): "The sword and dagger are also plainly wrong for our setting anyway. Just because something comes with the source doesn't mean we have to keep it. You know this already. It's in the interior skills. We dress interiors correctly for our place, right? So if the smith person there is selling Argonian weapons and armour, then anything on display should be Argonian weapons and armour. This should be the same for any trader who has wares on display." The rule: Every trader's wares on display are what that trader sells (an Argonian smith shows Argonian weapons and armour); a source's display piece that does not fit our place is swapped or removed, never kept because it came with the source. Merged into B-stock-authored-not-random; row `wares-on-display-are-the-traders-own` in `newworld/places/rulings.jsonl`. This sits under the carried-source and like-for-like swap rulings: a carried piece that plainly does not fit our place is swapped.
- **Lines plain, never squeezed** (owner, chat, 2026-12-11): "There is quite a lot of the classic rule of agents trying to be too concise and squeeze too much in ... cover too much meaning in too few words, which just makes it hard to understand and leaves the player confused. ... 'I carry for them'. That makes no sense. ... We really need good rules on this that are consistently followed. / as you're just replacing text, and we already know the text will come up in game, it doesn't need to be rewalked" The rule: Lines say one thing plainly, in as many words as a player needs to understand it at once; never squeezed into a few odd words that pack too much meaning ("I carry for them"). A replacement of text alone needs no re-walk: the text is known to come up in the game.
- **Distinctive phrases not overused** (owner, chat, 2026-12-11): "Sort of distinctive phrases that are used more frequently than a player would expect are the things that I am concerned about. Obviously there are some words that are just common in the English language, or even short phrases, and that's probably fine. But things like that, I carry for them type of phrase, or any others of that level of distinctiveness or unusualness, shouldn't be overused. ... don't have like an automated script do it, have an agent do the review. ... Don't just do a like-for-like swap for things, because then we'll just overuse that instead" The rule: A distinctive or unusual phrase is not used more often than a player would expect ("I carry for them" and its like); common words and short common phrases are fine. The writer avoids it while writing, having read the place's lines already written; `lint.py --phrases` counts a distinctive four-word run three speakers share (no reader since 2026-12-20, by his later word), and a fix rewrites the line rather than swapping in one other phrase that is then overused.
- **Walk-film captions clear of dialogue** (owner, chat, 2026-12-11): "need to make sure agents captions don't cover up dialogue at the bottom of the screen (clear the captions in time to see what's being said)" The rule: Captions are cleared in time so they never cover dialogue subtitles (merged into D-walk-films-for-the-owner).
- **Creature names match their look** (owner, chat, 2026-12-11): "the "spike ox" is clearly a triceratops! I think it's fine but call it a "Spike lizard" or something other different lore friendly name that more closely matches what it looks like" The rule: The spike ox is renamed to a lore-friendly name that matches it; the quest agent chooses it.
- **A walk film cuts the thinking** (owner, chat, 2026-12-11): "I do still want the bits cut out where the agent is thinking, because the view just sits in one place with nothing happening. I want the action and the movement and the dialogue, plus pauses with the view on visual things that need to be checked, all with the commentary captions on top." Merged into D-walk-films-for-the-owner.
- **A cure rewrites the very step of the skill that caused the fault** (owner, chat, 2026-12-11, of the lead's "the agent must find the exact step in the skill that produced a camp fire in a hold and rewrite that part, not only add new recipes beside it. It will say which step it was."): "We must do this every time we find one of our skills causing a fault". The rule: Whenever a fault came from following a skill, the cure finds the very step or sentence of the skill that produced it, says which it was in its Skill line, and rewrites that part; a new recipe added beside the faulty step is not a cure; where no skill step produced it, the Skill line says so (owner, 2026-12-11). Merged into F-never-cured-once-without-a-guard.
- **Cooking pots the Skyrim way; nothing cooks aboard a ship** (owner, chat, 2026-12-11; #128 item 11, 2026-12-15): "Ashgate barge hold now looks like the cook is stirring a fire??? ... The outdoor camp fire inside a wooden ship is clearly insane ... Generally though cooking pots should be done the Skyrim way everywhere else. We've got a load currently just placed next to clay ovens or fires or things and it looks silly. / the person using it (with the stirring animation etc) needs to be in the correct place for them too" Then, on #128: "Okeeh stiring the pot not over a fire does look stupid actually. Just have her standing behind her table/desk thing - there is already a cooking pot and ladle on it and food around. ... get rid of the cooking pot, and update the skill - we had an exception in somewhere about cooking pots with no fire being fine in ships - get rid of that, it's not fine. We can allow those braziers for warmth on deck though." The rule: Cooking pots are done the Skyrim way everywhere (the pot hung over its own small fire under its bowl, never a pot beside a clay oven or a fire, never a pot with no fire), and the cook using it stands where the stirring animation puts them. Aboard a ship or a barge nothing burns, so nothing cooks: no fire, pot or spit is laid in its rooms; its cook stands behind her table with its food as Skyrim's cooks stand at a kitchen table (a browse marker). A brazier on an open deck for warmth is allowed. Row `cooking-pots-the-skyrim-way` in `newworld/places/rulings.jsonl`.
- **A stall's wares move with it** (owner, chat, 2026-12-11): "anything on a stall should obviously be moved with it always if it moves." The rule: Everything on a stall moves with the stall whenever it moves.
- **The showcase film may stage a sneak or fight by console** (owner, chat, 2026-12-11, told the sneak was filmed with detection switched off): "Yes that's what I wanted, it will be much too hard to get the walker to genuinely fight and sneak successfully like a human would, it's not capable of that" The rule: In the showcase film the walker may use the console to make a sneak come off (detection off and the like); that is not a shortfall. Fights: see "Walk agents fight only by console" (2026-12-12). Merged into D-showcase-film.
- **Walk agents fight only by console** (owner, chat, 2026-12-12): "walk agents shouldn't try to fight manually, they should only ever be fighting via console, they cannot fight properly. Put this in their definition and skill and whatever." The rule: a walker never fights by hand; every fight, every killing and every fight branch of a quest, in a check or in a film, is passed by console (`kill`, or the quest's own route such as `setstage`), written on the row and on the film as forced; the walker checks what follows the fight (the stage, the message, the loot, how people react). Builds on the owner's 2026-12-11 words in D-showcase-film ("it will be much too hard to get the walker to genuinely fight"). Indexed as D-walk-fight-by-console.
- **A quest's other routes count as done by their blocks** (owner, chat, 2026-12-12, on the walker walking every route of MN02 to MN04): "Mark MN04, MN02 and MN03 routes all done. I think I *have* seen an agent get the key from the body by the fighting route. And obviously those routes will be fine for 2 and 3, the pieces are all there and known working. This is just wasted time and effort. Carry that rule forward too." The rule (the lead's reading of "carry that rule forward"): A quest walk walks the quest's main line once, by hand. A route or ending other than the main line (a fight in place of a pickpocket, a failed ending) is walked only where it uses a block not yet seen working in the game; one made only of blocks already seen working counts as done by its blocks and is struck from the walk list before it is written. Indexed as D-walk-routes-by-pieces.
- **Numbers in words when spoken** (owner, style-guide notes, 2026-12-11): "Always spell out numbers in words when an NPC is speaking aloud ... Numerals are acceptable in player choice boxes when paying or handing over exact amounts ... Journal Entries. Use numerals for exact counts, gold amounts, or dates." The rule: spoken lines take numbers in words (digits only for an awkward exact figure or a date); choice prompts may use numerals for an amount handed over; journals use numerals for exact counts, gold and dates, or words under ten. His fare-short examples and MN04's approved rootworm text take their figures in words. Lives in story/design/owner-bar.md [B74].
- **The dialogue review made cheap** (owner, chat, 2026-12-11): "Repeats: optimise the dialogue reviewing workflow so repeat lines are only reviewed once and rewrites are applied to the repeats automatically and cheaply"; "dialogue review - apply the optimisations you described there too". The rule: the review runs as the tool `tools.dialogue_review`, a small coordinator holding no line text, Sonnet readers, Sonnet dialogue-rewriter batches, each repeat reviewed once and rewritten everywhere, unused text not reviewed (skill text-review).
- **The Owing said as a sentence, from a table** (owner, chat, 2026-12-11): "'set me days of work' still sounds weird! ... I'd expect that sentence to be more like 'The steward sentenced me to twenty days of labour on the estate to pay off my debt. That is my Owing. But every day I worked my debt grew - to pay for my food, my lodging. In all these years I have not reached the end of those twenty days.' ... a rough table for approximate standard sentence lengths for different levels of severity of misdeed" The rule lives in story/design/owner-bar.md ("An Owing is a sentence of days") and the table in story/lore/topics/labour-and-bondage.md §7.
- **Owing lines: one misdeed once, the work said, no number rule** (owner, chat, 2026-12-11): "exact same misdeed should never be used more than once. Similar misdeeds are fine, but exactly the same is not. Get rid of the rule about same number being reused, this will be handled by the severity table." and "There should be variety, expressed in the speaker's own voice, can be more specific about the type of labour too (lore and location consistent)." Rewritten into the one rule in story/design/owner-bar.md ("An Owing is a sentence of days") and labour-and-bondage.md §7.
- **An explanation carries every step; a debt is bought, never days** (owner, chat, 2026-12-11): "\"fix a number of days\" is nonsensical, it doesn't actually explain it"; "too condensed, once again. And the concept of \"buying days\" makes no sense - you can buy debt though." His wording of the Owing and of a bought debt is the approved explanation in story/lore/topics/labour-and-bondage.md §7; a line explaining either carries every step (owner-bar, "An Owing is a sentence of days"); the explain-back test of text-review checks it.
- **Comma and "and", length rules and the Owing's wording** (owner, chat, 2026-12-11): comma and "and": "it should definitely never be used more than once across a person's whole set of dialogue lines. And it shouldn't be used at all for most people." Length: "Fix the rules that push sentences short, whilst keeping the spirit ... get rid of the 12 word median restriction; longer than 150 characters is fine for a sentence ... we can split sentences across multiple display sequences". "Days of labour": "I do quite like the 'days of labour' phrase ... it will feel weird if *everyone* uses it all the time." Days "on" a thing: "I don't like the construction of the days being figuratively 'on' something like a roof or 'the nets'." The Owing's job: "it's of the wronged party's choosing." Each is one rule in story/design/owner-bar.md (B42, the length bullet, "An Owing is a sentence of days", B75).
- **Dialogue is iterated with the owner on its own branch** (owner, chat, 2026-12-11): "we are doing this outside of the game work by the way, separate this as a different branch of work, don't let it block the game work - you and I will iterate the dialogue separately then put it in later". The rule: the work lives on branch `dialogue-iteration` (worktree ~/wt/dialogue-iteration), never landed on main until he says; main's lines go to the play machine as they stand.

## 2026-12-11: how people speak: contractions, literal words, terms in full, address in greetings, answers to the prompt (chat)

- "I want contractions! We shouldn't have a rule against that. Almost everyone should use contractions, except in very
  formal settings or for particularly highbrow characters like daedra or gods." Almost everyone speaks with
  contractions. A speaker who uses full forms is marked `register: formal` on their cast row. Such a speaker is a
  daedra, a god, a highbrow person, or anyone in a very formal setting. A person with no contraction in their whole set
  who is not marked formal is a warning in the linter.
- "Let's have a rule that everybody should use literal meanings for everything (could make an exception for a very
  small number of special characters in the province who are deliberately authored to talk in odd figures of speech
  or something). But most people should use literal meanings, like the Morrowind models. So he doesn't 'take' names,
  he writes them on something." Every speaker says the literal thing. The few people authored to speak in figures
  are marked so in their record. A reader is asked which words of a line are not meant literally.
- "The reader also will never know what 'the roll' is by itself, it should be 'work roll' or explained more fully."
  A term a newcomer cannot know is said in full, or explained, where it first comes up in that person's talk.
- "addresses like 'outlander' or any others should only be in the greeting, not in each topic". Address words such as
  outlander, stranger, friend and traveller are said only in a greeting, never in a topic's answer. This replaces the
  earlier rule of 2026-11-08 that allowed "my friend" once or twice a person.
- "Fails overuse of 'nobody' rule again." The word "nobody" (and "no one") is counted per person and per place, in the
  same way as a comma followed by "and".
- "Your judgment of these doesn't seem to have taken into account what the declared on-screen topic is that the player
  will select before hearing these responses." An answer answers the topic the player picked on screen. Every writer,
  reader and judge is given that prompt, and judges the whole answer against it.

## 2026-12-12: never a claim about Skyrim without measuring (chat)

- "standing rule, never make a claim about Skyrim without measuring, always measure." Earlier the same day: "belief
  is not good enough. Measure." (to a fix said to rest on how Skyrim treats people with no crime faction who see a
  theft, "I believe ... but no run of ours has shown it"), and "so your answer is useless then" (to the shout button
  called RB "by Skyrim's default" without reading the play machine's control map, where it is LT).
- The lead's reading: no statement about what Skyrim, the engine, a mod or the play machine's setup does or is goes
  to the owner, into a brief, a fix, a skill or a record unless measured for this case (the game's records read, the
  file on the machine read, a trial in the game, or documentation quoted with its source), and the measurement is
  taken before anything is said. A fix resting on engine
  behaviour is not called fixed until that behaviour is measured. One rule with decision 0034 and CLAUDE.md.
- On the first wording of this rule, which let an agent say "not measured" with what would measure it: "no - why
  would you allow that excuse - I said it MUST be measured, I didn't say just palm me off with an excuse." No "not
  measured", "I believe", "by default" or "likely" answer is allowed. An agent that lacks the measurement goes and
  takes it, and answers only then. Where it truly cannot be taken at that moment (the play machine in the owner's
  use, say), the agent says nothing on the point, takes it at the first moment it can, and offers no belief in its place.

## 2026-12-12: quest markers start off (chat)

"Make default settings be quest markers off for when I come to my play (on map and in-play). Keep normal map markers for places on just quest markers off"

The game starts with quest markers off on the map, the compass and over the target in the world: SkyrimPrefs.ini [GamePlay] `bShowQuestMarkers=0` and `bShowFloatingQuestMarkers=0` (infra/gpu-box/stack.ps1) and the Argonia settings page's "Quest markers" switch at 0 (mcm/MCM/Config/Argonia/settings.ini), which papyrus/ARG_Settings.psc applies on every load. The places' map markers stay on. He turns quest markers back on with Esc, Mod Configuration, Argonia, "Quest markers". This replaces the default of 2026-11-12 and 2026-12-06 (index row S-player-settings-page).

## 2026-12-13: an agent walks the game only when the owner asks (chat)

"The automated wake messages above, does that tell you to do an agent walk in game? I do not want that" / "Change the wake command, it shouldn't do that unless we're in a planner session where I've asked for it"

An agent's walk session in the game, and the wake that orders one, happen only when the owner has asked for a walk session: the lead records his ask with `python3 -m tools.ingame.walklist asked --words "<his words>"` (`~/.argonia/state/walk-asked.json`), and `walklist end` clears it. Without it nothing wakes the lead to update and walk, and no tool or tick tells the lead to start a walk; the loop's fixing goes on as before.

## 2026-12-14: major cities each have their own source; size figures are rough; Tropical Skyrim for vanilla pieces; South Watch source (#125)

"We can't have any major city repeat a source" (#125), then, later that day in chat: "You can use some donors from other cities. Basically I just don't want two cities to be clones of each other. You can mix and match some stuff"

No two cities are clones of each other: two major cities (importance 5 in its record) never take the same source place as their base. Buildings and pieces may be carried as donors from another city's source, mixed and matched. Machine rule: test_major_cities_never_share_a_source (tools/tests/test_places_sources_match.py) fails on two importance-5 places with one base pin in the JUDGED pins and says nothing of donors.

"300m across was only ever a very rough estimate"

A place record's size figures (such as '300 m across') are rough estimates and never a test a source must pass; a source is chosen for what the place needs, not for matching a figure.

"remember I think we discovered we could easily change the "snowy" look for "mossy"? ... And remember we can and should use tropical Skyrim pieces for things taken from vanilla"

Things taken from vanilla Skyrim use Tropical Skyrim's pieces (its version of a piece where one exists). The snowy-to-mossy look swap is owed to the research lane: where it was found is recorded nowhere in docs, skills, rulings or the git log (grep of snow, snowy, moss, mossy); the nearest records are the moss and snow materials in docs/research/new-art/ruins-and-weathering.md, which settle no swap. How it is done is not yet written down.

## 2026-12-14: the second slice of places, and how its places are delivered (chat, #125)

"Next set of slice places - this is my choice for issue 125 ... Let's make that selection be our next slice of places."

The second slice (nw-08) is twelve places: one small Ayleid ruin (chosen by the source analysis), Calvian Waystation, Gideon, Giovesse, Gideon South Watch, Urvyn Farm, Tsonac, Thorn, Fort Thornmoth, Marshgate Watch, Ysan, Wreck of the Pale Harvest. The rootworm route runs Helstrom to Tsonac to Thorn, so Truowa, Uluo and Archon leave the slice. It is being built (phase nw-08), custom from kits except where he allows a source place.

"Once Gideon is done (and everything else from the current work pile too) pick up the Tsonac and Thorn work that codex started in the codex-city-kit-builder repo as well, get them built and furnished and dressed and populated and dialogue done etc etc and in the game too and the next main quests up to the point of arrival in thorn." (#131, 2026-12-23)

Thorn and Tsonac are built custom from kits, taking up the work begun in codex-city-kit-builder: built, furnished, dressed, populated, given dialogue and put in the game, with the main quest up to the end of quest 7 (2026-12-25, below), after Gideon and the rest of the work pile. Neither takes a source place.

"One of the small Ayleid ruins ... let's deliver it well and get the skills for ayleid ruins working well before we then apply to others of that place type. / Calvian way station - same - use as test case for developing imperial ruins skills as part of the skills network."

The first place of a place type (the Ayleid ruin, the Imperial ruin) is delivered well and its skills are made good on it, as part of the skills network, before the type is applied to other places of that type.

"Fort Thornmoth source needs to be a small imperial fort from somewhere"

Fort Thornmoth's source is a small Imperial fort, from any mod or the vanilla game that has one.

"Lair of the Kraken source for Marshgate Watch. Either replace with something that makes more sense or just have the agent hand design it out of a few sensible pieces and dress appropriately, it sounds very small anyway"

Marshgate Watch does not keep the Lair of the Kraken source: it takes a source that makes more sense, or the place's agent hand-designs it from a few sensible pieces and dresses it to fit. It is very small. This is his stated exception to carrying a source whole (A-carry-source-whole), for this very small place.

"Ysan source - is it from the BM&V mod? Most source places from there aren't very good. Should be a small stone and timber place."

Ysan is a small stone and timber place, delivered, built custom and not from a source place, by a cloud session when one is free; what can be reused directly from existing kits is reasoned from the kit and reuse strategy and the building and material cultures. It is reauthored with the other minor places if wanted, and enables what the main quest needs of it.

"Urvyn farm - include but first plan consciously about how to make it actually useful/of interest to an early game player at that point in the main quest so it's not just a random pointless place ... Don't implement side quests yet though, can just leave hooks for them."

Restated and widened on #131, 2026-12-20 (below, "Minor places designed for when they are found").

"Ysan source - is it from the BM&V mod? Most source places from there aren't very good."

Black Marsh & Valenwood's places are mostly poor as sources: where a place's pinned source is from it, a better source from another mod is looked for first (joins the 2026-12-08 ruling that Black Marsh & Valenwood is the last source).

"Tsonac - kind of think it should be built around a Xanmeer-and-hist central square? And use kotm and xanmeer tileset pieces as at least *part* of its design? whiterun plus raven rock sounds like will read very nordic (and maybe a bit imperial) which is completely wrong for it. I'm imagining more like Mayan/Aztec style architecture for that region."

Tsonac is built around a central square of Xanmeer and the Hist, uses King of the Murkmire and Xanmeer tileset pieces for at least part of its design, and reads Mayan or Aztec in style: stepped pyramid, raised plazas and terraces in stone. His "for that region" was said of Tsonac, so the style is held for Tsonac and its people, the Stone-Sleepers; the rest of the Arnesian jungle carries it only as the building-style record extrapolates it. A Whiterun and Raven Rock source reads Nordic and a little Imperial and is wrong for it, so Tsonac's source is looked for again on this look.

"what do you mean by "fails the site check"? Remember that if we are bringing a place over we bring its ground too as a local patch. what is the site check anyway? it may be some old rough approximation thing that we don't need to treat as a hard and fast rule anyway"

The output of `python -m tools.places site` is notes on our ground at a position: never a pass mark for a source, never a reason to move a place's record. A carried place brings its ground as a local patch. Distances worked from a record's rough radius are rough.

"I wouldn't mind paying a small amount if there's a good site for these ... An option to use tripo through fal to create some simple solid pieces as well if there were a smart design for that ... a kit with a relatively small number of pieces but that can be combined together to make many different composite things, and dressed cheaply with retextures/moss/plants"

He is open to generally available asset packs, paying a small amount where a good site sells them, and to a small kit of simple solid pieces generated with Tripo through Fal, combined into many composite things and dressed cheaply with retextures, moss and plants. Feasibility is under research (report ~/.argonia/state/assets-beyond-mods.md). Nothing is bought until he approves; pieces and kits of ours are made freely within the Fal credit he gives (2026-12-23, #131).

## 2026-12-14: the Proving Ground is no place for the relief work (owner, chat)

"For the relief work, the proving ground doesn't count as a place as it won't be in the real game"

In the relief plan (#127) the Proving Ground gets no protection from the lift. The built places protected are those that will be in the real game.

## 2026-12-14: G-tripo-kit-approved-look-slab-depth-and-joins-fine (owner, chat)

"The tripo kit is fantastic, and I am fine with the slab depth and the joins. ... figure out what kit we could make with Tripo that would most efficiently/smartly fill gaps in what we already hold. Do a trial of that like you did with the ruin kit, as a new tab in same artifact. Find some Argonian concept art maybe from beyond Skyrim Argonia for inspiration, if not that then some Mesoamerican stuff mixed with Morrowind vibe fantasy (some guy called Moebius apparently big influence)"

Made kit pieces are made by the Tripo route (concept image, Tripo image to model, cleaned and cut in triangles with its textures left as made); its slab depth and its joins are accepted as they came. The kit is sized from the gaps in what we own, tried as a trial shown beside the ruin kit trial. Style: Argonian concept art (Beyond Skyrim: Argonia's) as inspiration, else Mesoamerican mixed with Morrowind's look, Moebius an influence.

## 2026-12-14: P-tsonac-placed-by-hand-round-xanmeer-and-hist-square (owner, chat)

"I approve Tsonac placed by hand round a Xanmeer-and-Hist square"

Tsonac's source is settled: designed and placed by hand round a Xanmeer-and-Hist square, Mesoamerican stone, never thatch ("If I wanted thatched roof buildings I would just use the Skyrim ones. I asked for Mesoamerican style stone architecture").

## 2026-12-14: G-our-own-concept-art-by-fal-is-the-style-source (owner, chat)

"Use fal to generate our own concept art. And *you* should compare the images side by side with relevant Moebius and Morrowind and beyond Skyrim Argonia stills and concept art - for the visual quality and "otherworldliness" and uniqueness bar, not for like for like similarity. Then use our concept images going forward. Publish them on the artifact too, with the Moebius and Morrowind and beyond Skyrim images for my comparison"

Our own concept art is made with Fal and is the style source for made pieces and designs from then on. The lead itself compares it side by side with Moebius, Morrowind and Beyond Skyrim: Argonia art, for visual quality, otherworldliness and uniqueness, never for likeness. It is published with those references beside it for his comparison.

## 2026-12-14: G-a-culture-kit-is-one-repeatable-module (owner, chat)

"With all of this fal stuff, if it's successful then eventually all of this will be like one cultural kit right, and we will then want to package up the whole of what we've done to get to that point and treat that as essentially one module, that we can then repeat for other cultural kits for other parts of the game. Plan for that from now. Different ones will need different concept art etc for example"

A made kit is one culture's kit, and the whole route to it (brief, gap, references, our concept art, the lead's comparison, kit design, pieces, clean-up, trial, page) is one module run again per culture: everything that differs per culture lives in that kit's brief, the tool is generic (tools/kits), and the proven steps become one skill.

## 2026-12-15: G-new-building-trials-are-judged-by-results-then-the-ruling-changes (owner, chat)

"Very confused by your question on 125. The whole point of the work you are doing now is to try assembling and creating new buildings (and develop a skill or skills for it), so I can judge whether you're any good at it, and if you are, then I will change the ruling. So obviously I can't answer that question until I've seen the results of your work!"

The trial is over (2026-12-23, below): new buildings from kits of ours go into real places.

## 2026-12-15: G-the-game-is-the-elder-scrolls-argonia (owner, #128)

"No longer Elder Souls: The Elder Scrolls Argonia; remove every Elder Souls mention anywhere" (#128, item 45)

2026-12-15, #128: the game is called The Elder Scrolls Argonia; no Elder Souls anywhere. The name of the third-party Nexus mod "Elder Souls" (a dependency, its files and archives) is that mod's own name and stays.
## 2026-12-15: W-walks-only-for-new-shapes (owner, #128)

"The play machine is expensive though so prioritise keeping play machine run time down, even if it means slower time to final completion of the work. e.g. do a whole round of fixing everything, all the off-game checking you can do, then get everything on the play machine and do one walk to look at whatever needs looking at. Lots of shapes of things have already been proven in-game (e.g. like how to do various things with dialogue and quests and whatever) and we have proven-working skills for them. For anything in this category, you can just make and deploy the fix and *do not* have to check in-game in an agent walk. Agent walks are reserved for new shapes/types of thing that we don't have a known-good skill for yet. As before, save end of chain stuff (like LOD, if it's necessary) to the end after everything else is completed and checked."

Play machine run time is kept down even where completion is slower: a whole round of fixing everything and every off-game check, then one update with everything, then one agent hand walk of only the new shapes. A fix made from a block or skill already seen working in the game (a proven shape) is made and deployed with no walk: its card is marked `python3 tooling/work_status.py proven <card> --by "<block or skill>"` and is done once its fix is on the play machine; the walk list holds only new-shape cards. Every lane's report marks each item PROVEN-SHAPE (citing the block or skill) or NEW-SHAPE (what the walker stands at and sees). End-of-chain work (LOD) comes last, after everything else is completed and checked.

## 2026-12-15: A-place-work-reads-its-uesp-page-first (owner, #128)

"Also for place skills, if the place has a UESP page (we have a UESP dump locally I think and lore dossiers and you can find online) then it should be read in addition to the place record (and any other relevant info) before work on it starts."

Before work on a place starts, its UESP page (the local dump, else online) and its lore dossier are read with the place record and any other relevant information (place-plan, step 0).

## 2026-12-15: D-dashboard-time-projection, restated (owner, #128)

"Stop calculating time left. Get rid of the bit at the top of the dashboard with "no finish," etc and the whole "is the estimate coming down as it should" section. Then make whole of that current page a tab for last week's work, and start a new tab for this next session."

The work page reads the actual truth and agrees with itself: it is one state made by one function (tools projection.state/assemble) at one moment from the ledgers, the cards' marks and the live walk record, and every number on it (each card's one column, the counts, the headline, the lines' newest points) is drawn from that state. An item whose every step before the look in the game is done counts as fixed and waiting; an item with a fix owed is the gap, listed by projection.py --gap; the owner's own confirmations are counted nowhere. No time left is calculated or shown, no finish and no estimate (owner, #128, 2026-12-15: "Stop calculating time left. Get rid of the bit at the top of the dashboard with \"no finish,\" etc and the whole \"is the estimate coming down as it should\" section. Then make whole of that current page a tab for last week's work, and start a new tab for this next session."). The page has a tab for this session (its issue's cards: done, fixed and waiting, being fixed, not started; the done and fixed lines) and a tab of last week's work frozen as it stood on 2026-12-15 (docs/projection-last-week.json). Nothing known shows as not being worked on unless a stated dependency or a measured limit stops it.

## 2026-12-15: D-autosave-not-in-game-automatically, restated (owner, #128)

"Building next slice places: cut out the stage from workflow where I need to review them in the studio and do save and finalise."

His autosaved studio edits are not put in the game automatically: Save and finalise brings his own edits in, and is his alone, done when he chooses. No place waits on it: a place's game files, its people's general lines and its checks are made from the agents' committed draft without his studio review or finalise (owner, #128, 2026-12-15: "Building next slice places: cut out the stage from workflow where I need to review them in the studio and do save and finalise."); his studio stays his to use when he wishes, and nothing is ever finalised over his studio edits by an agent.


## 2026-12-15: A-build-machine-is-never-called-too-small (owner, #128)

"I have told you over and over. The build machine is not too small. STOP asking me to increase the size of it. Set yourself a rule in claude.md and/or wherever else so you never ask me for this. Your job is to orchestrate and sequence and manage concurrency and lanes etc such that the work progresses as efficiently as possible and the machine does not get overloaded, but never using arbitrary numerical caps. Previous sessions set up tooling for this on memory management for example (which you should not assume was working perfectly, and you should actively keep improving). You should also be memory optimising tools to enable more parallel work"

The build machine is never called too small and the owner is never asked to resize it. The lead orchestrates, sequences and manages concurrency so the work goes as fast as it can without overloading the machine, by measured memory and load through the admission tool (~/.argonia/bin/heavy), never by an arbitrary numerical cap; the admission tooling is not assumed to work and is improved whenever a job gets past it or it queues wrongly; tools are optimised for memory so more work runs in parallel. A job found running outside the admission, or a tool whose memory stalls other lanes, is cured in the tool the same tick (the 2026-12-15 overload was two whole-city `interiors helstrom check --all` runs at 4.8 GB and scratch scans run outside the admission). Joins "parallel work is as much as the machine sensibly bears, measured" (2026-12-07) and "Memory charges are measured" (2026-12-08).

The same day he added: "not just the heaviest. Add memory optimisation to your list of things to check at the tick": every tool is in scope, and the tick carries the duty (tooling/tick.md, memory).

## 2026-12-15: A-building-style-per-region-and-culture (owner, chat)

"Do we already have architectural styles for each region (and/or culture) recorded against place records? With Mesoamerican part of the Arnesian jungle stone singers record? Feel like we should. And the artifact for this art and kit stuff should give me a section for seeing what they are per region (no images or concept art or kits for the other regions yet)"

Every culture and region has one building-style record (what they build, materials, form, reference, held kits, grounding) in the `building_style` table (source `newworld/sources/styles/building_styles.jsonl`); every place takes its style from it, its own row only where a ruling or its record says so (Tsonac). His "stone singers" are the Stone-Sleepers of Tsonac (culture sky-blue). The kit trials page shows the styles per region, with no pictures, concept art or kits for regions other than the Arnesian jungle yet.

## 2026-12-15: A-relief-fits-places-where-they-are (owner, chat)

"for that place fit work, places that haven't been built yet can be moved *slightly* if desirable but not by much, especially if connected to roads as it's a faff moving or redirecting those. preference for moving the elevation under them instead (i.e. designing the elevation & relief work to provide what the game design principles recommend, with the places where they already are)"

When relief is fitted to places, the relief is designed round each place where it already is, to give it what the game design principles ask. A built place never moves. An unbuilt place may be moved only slightly, as an exception proposed with its distance and reason, and not where it is on a road unless the road needs no change.

## 2026-12-15: F-blackout-trial (owner, chat)

"Why don't we try literally just skipping all of it, apart from maybe one or two very fast, very important things. See what happens... a blackout type approach to determining which tests you actually need or what actually matters."

"What I was referring to really was like the CI/CD suite for getting everything landed and built and deployed and updated on the play machine... I still want you to run the checks as in like your kind of QA loop of looking to see if the work done in this session has actually been done. And for the new shape stuff, that's doing the agent walk. And for the old shape stuff, that's whatever you can do off game. What I'm talking about is skipping all of the automated, regular test runs and things."

The blackout trial: while ~/.argonia/state/blackout exists (python3 tooling/blackout.py on|off|status), the automated pipeline's checks are skipped and each is logged to ~/.argonia/state/blackout-skipped.jsonl: the lane check keeps only the no-assets and secrets guard, the changed data parsing and the records plugin built and read back; the commit-msg wording rules, the shared test, the rebuild's preflight beyond disk, memory and one run, the small-world requirement and each stage's checks are skipped; a copy of the world file and its stamps is taken before a rebuild writes it (rebuild.sh restore-copy). While the file exists these rows are suspended, and back in force when it is removed (not rewritten): F-lanes-land-themselves, W-play-machine-off-until-full-update, B-long-jobs-run-once, F-never-cured-once-without-a-guard, A-no-obviously-wrong-draft. Not suspended: W-walks-only-for-new-shapes, the play machine rules, the no-assets rule; each agent still proves its own item by hand (the one look or check that shows it, evidence on the card), and single checks run on request; skipped checks are judged afterwards by blackout.py audit.

## 2026-12-15: A-relief-plan-approved (owner, chat)

"I approve the relief plan. Do it. Plan out the sequencing for everything on your list in whatever way you think is most sensible"

"Relief plan: don't do per region or in stages. Do the whole province at once."

The relief plan is approved and is built for the whole province at once, never region by region or in stages. The heights are as pictured (about 40 m on the land you walk, 70 m in the backdrop) and the sinkhole pits are dry, unless he says otherwise. This is his ask to change the province's ground, for the relief layer only. Grass, the far landscape and the map are made once, after the relief, because it changes all three. The lead sequences everything else.

## 2026-12-16: A-agents-compact-at-400k (owner, chat)

"Excuse me I never sanctioned this way of working: "Walker told to hand over at its context limit". Do not do this. Just have every agent type autocompact at 400k but keep the same agent. No "context limit" caps."

Every agent type compacts by itself at 400k (`autoCompactWindow: 400000` in its `.claude/agents/` frontmatter) and stays the same agent. No brief, skill or rule tells an agent to return, hand over or be succeeded at a context size, and no lead ends an agent for its context size. Unchanged: an agent idle past the hour its stored context lasts is not woken but succeeded (`agent_idle.py` exit 3); agents write state into ledgers and files as they go.

## 2026-12-16: A-projection-counts-current-session-only (owner, chat)

"update this tick, it should only be counting the current session (see the thing in the board about the tabs), previous sessions should be left untouched, we're doing a workflow where I say when we're moving to a new session and we start counting fresh"

Every count the projection tick prints and reads is of the current session's cards only, counted fresh from the moment the owner says a session begins; earlier sessions' tabs and history rows stay frozen. A new session starts only on his word: `python3 tooling/projection.py new-session "<name>"`. See tooling/projection-tick.md.

## 2026-12-18: rewards, the deep marsh, the menu and boats (#128)

- **Landmarks with no place get a useful hidden reward** (owner, #128 comment and chat, 2026-12-18): "Across the province, newly-interesting landmarks (due to new relief added) that don't currently have a place on/attached to them: give them all an interesting reward. "Herb patch" is not a good reward unless the herbs are very rare and valuable/powerful. Come up with a wide variety of genuinely useful hand-authored rewards, with their value linked to the danger of the cell they're in, and their type/vibe derived from the region and cell's identity, culture and local geography. ... Make them slightly hidden/tucked away." Later that day: "Find at least a few D5 and D1 'landmarks' to add finds too (you can expand the definition of 'landmark'). NO REPEATS. Including the repeating shape. I specifically asked for a wide variety. Don't mark these as needing in-game agent hand walks, I'll do them myself." And, reading the design's list of reward kinds: "most of this is nonsense ... I'm fine with chests and containers being the majority as long as there is still variety. And it is crucial that every reward is actually genuinely useful to the player, and that my previous rulings about rewards all hold" The rule: Each landmark with no place (widened to natural landmarks so D1 and D5 have finds) gets a hand-authored reward, slightly tucked away, its value fixed by its cell's danger band and its kind by the region, culture and ground; never levelled. Every reward is genuinely useful to the player: its goods are worth at least the band's floor on the fixed scale (or it gives a skill book, or opens a find that is); a bed, pot, forge, garden, herb patch (unless very rare and powerful), blessing, creature, trap, note or story is how a find is staged or told, never the reward. Chests and containers may be the majority; no item, idea or staging repeats; a reward is an ordinary item unless the story needs a named one. Added as local patches only; the owner walks them himself, no agent walk card.
- **The lethal band's places** (owner, #128 comment, 2026-12-18): "At most one of them should be a friendly place, it can act as a quest-giver location perhaps and a safe sanctuary in the dangerous area, a bit like ghostgate in Morrowind. The other places need to be reauthored as exciting, deep-marsh, dungeon-style locations ... most of them should probably have an above-ground and a below-ground element ... Make them all sufficiently different to each other to make them varied. Overhaul their place records completely and update the atlas." The rule: The places of the lethal (D5) band: at most one is friendly (a quest-giver and safe sanctuary in the danger, like Ghostgate), the rest are exciting deep-marsh dungeon-style places to explore and to be sent to by late-game minor quests, most with an above-ground and a below-ground part, all different from each other; their records are overhauled whole, sources re-matched, the Atlas updated; their quests are not written yet. Builds may later come from the owner's new kits.
- **The main quest takes option B for the deep marsh** (owner, #128 comment, 2026-12-18): "Deep marsh and D5 in the late main quest: four options - option B. And just change the bit in the story where you're told to find and kill cuts the old knot; if we don't have a quest for doing that then change that bit." The rule: The main quest takes option B, the Kothringi Capital, for the deep marsh and the D5 band; the story step that sends the player to find and kill the old knot is changed to fit (where no quest does it, only that passage), a minor tweak, no plot rewrite; the Kothringi architecture (domed stone huts, triskelion carvings, ruins on Ayleid foundations, open-air stone circles and totems) gets a dossier.
- **The main menu covers the whole screen** (owner, #128 comment, 2026-12-18): "The main menu new art screen is overlaid on top of the old one, which is fine, but it's one fixed shape and isn't big enough to cover all viewpoint shapes ... Don't want to resize the image as it'll stretch it. Do want our main menu screen to always cover full screen whatever the viewport shape." The rule: Our main menu screen always covers the whole screen whatever the viewport's shape (square-ish, tall, wide), never leaving the original Skyrim main menu showing, and never stretched.
- **A boat is entered by its door only** (owner, #128 comment, 2026-12-18): "MN05: automatically entered the boat when I walked to the end of the pier. Shouldn't happen, should require me to get on the boat and activate the door." The rule: A boat is entered only by activating its door; walking onto a pier's end never enters it (no auto-load trigger there).


## 2026-12-18: MN05's boat, quest person and theft (owner, #128 items 74 to 76)

"MN05: automatically entered the boat when I walked to the end of the pier. Shouldn't happen, should require me to get on the boat and activate the door."

A boat is boarded only by activating its door on board. The Boatmen's Lodge's hidden auto-load door is left out; the ship's own deck door is its one way in and out. This replaces the lead's decision of 2026-12-11 (Helstrom's rulings, lodge-ship-door).

"The named quest person wasn't in the boatman's lodge when I went. His guards were, and sleeps-last. I wasn't told that I needed to go at a particular time."

A new person of ours whom a quest sends the player to waits at her post at any hour while the quest needs her.

"I stole from the pack right in front of the guards and nothing happened."

A person of ours who is not hostile answers a crime they see (Morality "No crime").

## 2026-12-18: Gideon is walled and built from his city kit, with Giovesse and South Watch (#128 item 77)

"I want Gideon to be walled btw; change Gideon's place record and data and any other necessary places to update it to match what we are building in that repo - the repo contains 'the place as data'"

Gideon is a walled city. Gideon, Castle Giovesse with its hamlet, and Gideon South Watch are built from his city kit (github.com/jtattersall09403/codex-city-kit-builder, cities/gideon), read from the repo as it stands: the wall with its towers and five gates (Causeway, Coach, Castle, Market and Water), the streets, the western quay, the Argonian water district across the harbour, the arena with the Ruction Ring, the civic hill, the Twyllbek ruins, the East Bridge and the south causeway, and their interiors. They take no source place, so Riften is free for another city. This replaces his 2026-12-14 words that Giovesse have two sources (a hamlet and a ruined castle) and that Gideon South Watch keep the Old Laboratory source. We still furnish, dress and people them from pieces we hold.

## 2026-12-18: the main menu's pointer is the talon, in the lettering's colour, and the menu is set in IM Fell Double Pica (chat, ask:menu-talon-and-font)

"On the menu pointer: do the talon, make it the same colour as the font (and the elder scrolls Argonia heading). Font use IM Fell Double Pica"

The main menu's selector is the talon (`newworld/sources/art/menus.json` `selector.mark`), drawn in the heading's cream, (233,227,208), and the list's lettering is set in the same cream, so the font, the heading and the pointer are one colour; the unchosen entries keep Skyrim's own dimming. The menu's list, and every menu text we restyle that uses the start menu's face, is set in IM Fell Double Pica. The loading screens' fact keeps Alegreya Italic, as he ruled on #128.

## 2026-12-18: the menu lettering is cream, and the entries are in Proper case (chat, ask:menu-talon-and-font)

"yes cream please. And use Proper case for the menu items (Continue, New etc)"

The main menu's lettering and the talon are the heading's cream (233,227,208), with the unchosen entries dimmed as Skyrim dims them. The list's entries are written in Proper case: Continue, New, Load, Add-Ons, Creations, Credits, Quit, Help, Transfer Data.


## 2026-12-19: #131 rulings

Owner, #131, 2026-12-19. Each is also a row in `docs/rulings-index.jsonl`.

- Builds, tests, checks and CI/CD are scoped as narrowly as possible: only what genuinely needs to rerun, for the specific bits that changed ("automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible").
- Issue #128 is closed and done unless he re-commented; the closing re-check is dropped ("Not needed, get rid").
- Game sessions with agent hand-driving are allowed for shapes not proven in the game: fix everything off game, walk what needs the game, fix what the walk finds, re-walk only those.
- Hostile encounters between early places are animals and minor monsters; raiders and skeletons only for a good local reason.
- Every Helstrom sign carries an arm to the Xanmeer; signposts stand at regular intervals along all its roads and streets (this overrules the junction-only wording of 2026-12-18).
- Directions to key quest places are kept in the journal.
- Marsh trade names come from the lore or UESP; otherwise the classic TES class names return.
- Gideon, Castle Giovesse and Gideon South Watch are put into the world from the kit builder's draft, not adapted from a source place; the place skills are rewritten, and the old source-adapt skills are kept as a copy in case of a return (his exception to delete-never-archive).
- The Eye of Argonia art is made by the Fal and Tripo approach, with no review by him.
- Map markers: our new designs, the 'between' edge thickness, a narrower glow, fewer interior lines so the fill colour reads when zoomed out.
- Kits are far more ambitious (the Gideon kit's variety and detail or beyond): dungeons, Kothringi ruins, their underground places and capital, and Argonia's own otherworldly architecture; the Tsonac Xanmeer stone kit is reused and expanded.

## 2026-12-19: the walk of the kit-built places

- **The kit-built places are walked by their fewest shapes** (owner, chat, 2026-12-19): "when you get to the point of doing agent in-game walks of Gideon, don't go crazy walking and checking absolutely everything. Work out what the smallest number of shapes you can check is, such that you'd be reasonably confident a check of one shape will generalise to a bunch of other things too. Also, put one of those films of that agent check walk with captions, like we were doing before, on the artifact when you do it." The walk of Gideon, Castle Giovesse and Gideon South Watch checks the smallest set of shapes (one of each kind of building, gate, wall, street, door pair and room) whose check generalises to the rest, chosen and written down before the walk; one captioned film of it goes on the artifact. This narrows "One session checks everything" (2026-12-07) for these places only: the walk of every new-shape card elsewhere stands.

## 2026-12-19: a place's people are a designed cast, not a count

- **The cast is designed; the record's count follows it** (owner, chat, 2026-12-19, of Gideon's record saying 90 people): "90 was only ever a rough early estimate. Design properly the cast of actual people to fit the built place and quests and story and culture and services etc etc." Then: "That should be in the skills for creating places going forward as well (about the number of people)" And: "The Gideon race split %s should be rough targets still but just approximate. The overall number of people from the early estimate is kind of irrelevant though" A place record's number of people is an early estimate, never the figure the cast is built to: every place's cast is designed person by person from the built place (building by building, room by room: its beds, seats, stations, pitches), the quests and story lines that stand there, the lore and culture of 4E 201 (cited) and the services a place of its standing gives a player, each person with a reason to be there (place-design, The cast). The record's race shares stay approximate targets: the cast is near them, no person is recast only to hit one, and the draft check allows a whole person or a tenth of the cast, whichever is more. When the cast is whole, `demographics recount` sets the record's count and split to it, and the draft check fails where the record's population and the place's own people rows differ. Then (owner, chat, 2026-12-19): "Faction and story checks when cast planning: this needs to be in the place building skills. So does the thing about the case by case reasoning about the ruling party (xeech leel) presence. Have you found all the stuff we decided before about how that analysis and reasoning should be done? I asked for it to be in the skills." And: "On the beds thing, get that in the skills too. Plain householders generally are the least interesting people in a place so they should be low priority (I'm not saying none, I'm saying low priority). For filling the built beds, priorities are quest story and faction people (including ruling parties and important civic characters and whatever), service providers, guards (do they need beds?) and any other necessary gameplay people. Then people who add particular local or cultural colour or identity. Plain householders fill in any remaining gaps. (Eventually we will add side quests and things involving these people so they don't end up completely plain, but not yet)." And: "Gideon already has stalls. Are you saying you're adding a new one? We should prioritise using what has already been built" And: "Just like how I'm saying we should prioritise allocating quest people to existing beds, we should allocate quest service-people to existing service spots too. And same for anything else of this shape" The cast is made in order: first the call of who runs the place and its two the_state entries (case by case, place-design) with every person they name; then quest, story and faction people (ruling parties, important civic people), service providers, guards and other people play needs, people of local or cultural colour, and plain householders last (low priority, not none); each row carries its class as `cast`. Built things first: every bed, service spot (stall, pitch, counter, station, travel stop, moored boat), room, seat, container, door and marker the place already has is given out in that order before anything new is placed; something new only where no built thing serves, its fact said; guards sleep in the guard faction's beds shared across the two shifts (Skyrim.esm: Whiterun's guard house 4 beds, GuardFactionWhiterun). The draft check `built_first` fails a person in an added bed while a later class holds a built one. And (chat, 2026-12-24): "We must *not* be starting with the population estimate from the place record. I ruled some stuff about hierarchy. Figuring out who is *needed* for a place (services, quests, factions, story etc), allocating them to beds and buildings etc, then something else in the hierarchy, and finally filling in gaps with regular townsfolk ... I'm nervous you might be just creating a huge number of people kind of pointlessly and shoehorning them in and creating new beds for them!" And: "If that beds and people stuff *was* being done wrong, find why - did it come from a ruling or a record or something - and fix it so this doesn't happen in future" And: "(not just for thorn, for everywhere we are building now and going forward)" A cast never starts from the record's population estimate, and is never written before its place's rooms are built: who the place needs (services, quests, factions, story) is worked out first and given beds and buildings already built, and regular townsfolk fill the gaps last. And (chat, 2026-12-24): "'one person for each bed and working spot the kit built' - This is not exactly what I ruled against ... I did say we should fill up the city, but I gave rulings about the order in which you place people. As in, we don't want to just create a whole cast of plain householders to meet the overall target number and then add in essential people. That's what was being done before at one point, and that's obviously insane. My point was, we do want to fill up the city, but we want to fill it in order of the importance of people and the necessity of people, and then only have plain householders to fill in the gaps at the end of that list. And later on we'll come back and make them less plain by giving them minor quests and stuff." On guards: "Review the number of guards per place as well. Measure against equivalent-sized Skyrim cities. E.g. 6 in Thorn feels a bit low. / And 2 in Gideon is obviously dumb" A city is filled to its built beds and working spots. The ruling is the order of filling: people in order of their importance and necessity, plain householders only filling the gaps at the end of that list, to be given minor quests later. A place's guards are set from Skyrim's measured numbers for a place of that size. (place-research, place-design, place-people, place-npcs; `tools/places/demographics.py`.)

## 2026-12-19: a kit-built place's services and signs (chat)

- **A kit-built place's services and signs are what the kit built** (owner, chat, 2026-12-19, of Gideon's cast): "should make sure to check what services the kit already built places for (e.g. there's a smithy, various market stalls, a bunch of service type buildings with signs outside). Keep the signs that are already there btw don't replace or add new ones, I authored those deliberately. This will probably require a change to some skill and/or check or something" Then: "there is a place for the fast travel boat person, make sure it knows that, there explicitly were various boats built and moored at the docks" And: "The Topal Bay Company faction is headquartered there too and I'm pretty sure there is a place built for them. Getting factored into the cast? And any other factions that are supposed to be there, and the stuff about the Xeech-Leel (all that stuff about what sort of presence they should have their etc)? Built banners can be swapped for our banners if necessary, and our banners can be added to things too" A kit-built place's services are what its kit built: at intake `kit_services table` lists every kit building, stall, pitch, moored boat and travel stop with its door slots, reserved roles and signs (kit_services.json); the cast staffs each, a travel server at the boat or stop the kit built, then every other building a player can enter gets a use of its own, by his words of 2026-12-24 ("every interior serving a purpose for the player ... A city full of people's homes that affect nothing about what the player can *do* in their playthrough is boring"): a trader, a trainer, a bed, a chest, a taught skill or a hook, fitted inside the room as its kit made it, from the city's own table of what each building gives; with no sign of ours, people's talk and the services topic tell the player of it. The cast carries every faction's planned presence at the place (a company's headquarters, the Xeech-Leel's and the Toh-Reel-Ka's by the_state), each in the building made for it. The kit's signs (signs, guild boards, door flags) are the owner's authored work, kept exactly: none replaced, moved, re-textured, removed or added; its banners may be swapped for the owning faction's banner of ours and ours added by place-signs' rule. The built check `kitsigns` fails a kit sign missing, moved or changed and a sign of ours added; the approach check asks a kit place for no sign. (place-kit-intake, What the kit built for its services; place-design The cast, place-signs; `tools/places/kit_services.py`.)

- **Built pieces meet the ground in a dressed seam** (owner, chat, 2026-12-19): "Dressing: agents on Giovesse and south watch should dress base of buildings and other built pieces meeting terrain at the seam along full length. Grass, plants, dirt, whatever, you decide. Same for Gideon curtain wall outside edge base and kit built road edges" Every seam where a built piece meets the ground (a building's foot, a wall's outer and inner foot, paving and road edges, stairs, piers, bridge landings) is dressed along its full length with held plants, grasses, mud and dirt decals, stones or rubble chosen for the place, varied, seated by triangles, clear of walks, doors and gateways, at kit-built and carried places alike (place-grounds, Bare ground); `python -m tools.places seams <place>` lists each piece's bare seam from its mesh outline and fails a share over its limit.
- **An empty pitch is made up from the kit's own pieces** (owner, chat, 2026-12-19): "You should be able to build spice market stalls from pieces in the kit." An empty envelope the kit or source left (a pitch, a stall frame, a cart stand) that the cast needs is made up by hand from that kit's own pieces, before any other mod's, once the finished things of its kind are staffed (place-design, Built things first).

## 2026-12-19: things are placed as the kit places them

- **Placed as the kit places** (owner, chat, 2026-12-19 and 2026-12-20): "HOW is this still happening after I've told you three times to do it the kit agent way. I want you to sort this personally. Don't delegate it. Can we directly reuse it's code? It's skills? Or start from either of those things and adapt? Do not be superficial. Go deep. | This isn't using the right shapes. | it places *other things* perfectly, so why can't you use it to place furniture and items and other things perfectly too? | It is NOT just about checks, it is about the *actual placing* | Input from the kit agent attached. It looks pretty sound to me. Take it on board." The rule: Every thing we place, indoors and out, in a kit-built or a carried place, is placed as the owner's city kit places its own parts: by a relation to something already there (a wall, a corner, a reserve, another thing), its position computed where the real triangles meet (never a bounding box, never a position typed, tried or searched for, never the first free spot), and the room or space judged whole. Furniture is known as the kit knows its parts: tools/places/furniture_kit.py measures each piece's back, wall gap, front and what makers stand on and at it, and lifts whole arrangements from makers' interiors with their relative places; an arrangement is placed, moved and refused as one group, and a refusal is returned to the design (another wall, a smaller arrangement, a member dropped), never forced. The tool is python -m tools.places layout (place-interiors, step 6). The lead owns this method personally.

## 2026-12-20: dialogue is written once, with no review

- **Dialogue written once from the brief; no reviews** (owner, chat, 2026-12-20): "Also our dialogue work needs to be cheaper. We used almost 30% of my weekly usage overnight, and I suspect dialogue for a lot of that. for the next lot of dialogue, get rid of the reviews, just do the agent writing from brief, just make sure all of my rules are in the skills and/or briefs as necessary." The rule: a person's or a place's dialogue, journal text and quest lines are written once by one `dialogue-writer` from its brief, with no reader review rounds, no rewrite loop and no second model read (variety, explain-back, intent, listener or truth reads by another agent); the writer applies every writing rule as it writes and runs the model-free checks on its own lines (the linter with its race, echoes, lengths, gimmicks, `lint.py --phrases`, the store checks) and its own intent, prompt, explanation and listener reads (dialogue-write section 6) before it returns. His rules reach the writer through dialogue-write (standing rules), the generated brief (what varies by speaker or place: each topic's prompt, the speaker's lint race, the place's checks) and the linter. text-review keeps record prose and any text he asks to have reviewed. Replaces the reader parts of E-text-reviewed-by-cheap-readers, E-no-playtest-after-dialogue, D-dialogue-reviewed-off-game, E-no-identify-from-few-lines and S-writing-distinctive-phrases-not-overused. In quest-system, quest-build, quest-write, dialogue-write, talk-write, text-review, the dialogue-writer agent and story/design/owner-bar.md.
- **Placed as the kit places** (owner, chat, 2026-12-19 and 2026-12-20): "HOW is this still happening after I've told you three times to do it the kit agent way. I want you to sort this personally. Don't delegate it. Can we directly reuse it's code? It's skills? Or start from either of those things and adapt? Do not be superficial. Go deep. | This isn't using the right shapes. | it places *other things* perfectly, so why can't you use it to place furniture and items and other things perfectly too? | It is NOT just about checks, it is about the *actual placing* | Input from the kit agent attached. It looks pretty sound to me. Take it on board." The rule: Every thing we place, indoors and out, in a kit-built or a carried place, is placed as the owner's city kit places its own parts: by a relation to something already there (a wall, a corner, a reserve, another thing), its position computed where the real triangles meet (never a bounding box, never a position typed, tried or searched for, never the first free spot), and the room or space judged whole. Furniture is known as the kit knows its parts: tools/places/furniture_kit.py measures each piece's back, wall gap, front and what makers stand on and at it, and lifts whole arrangements from makers' interiors with their relative places; an arrangement is placed, moved and refused as one group, and a refusal is returned to the design (another wall, a smaller arrangement, a member dropped), never forced. The tool is python -m tools.places layout (place-interiors, step 6). The lead owns this method personally.

## 2026-12-20: how each place is made, and what a minor place gives

- **Custom kits; the source place only where he allows it** (owner, #131, 2026-12-23): "I am planning to largely abandon the 'source place' type approach and go for custom built kits going forward." Then of Nenria and Urvyn Farm (chat, 2026-12-23): "Nenria and Urvyn Farm - I said I wanted these done by the source-place approach but tbh I'm open to them being custom built too if that approach works well. When we get to them, make an informed decision for me." Places are built custom from kits; the source place method is used only where the owner allows it. The Wreck of the Pale Harvest uses a source shipwreck (2026-12-24, below). For Nenria (the Ayleid ruin) and Urvyn Farm he allows either (2026-12-23): when each is reached the lead decides, custom or source, from what the kits have by then proven they build well and what the best source candidate grades. The choice and its reason are written in the place's design (place-source, section 0).
- **Minor places designed for when they are found** (owner, #131 item 46, 2026-12-20, widening his #125 ruling of 2026-12-14 on Urvyn Farm): "With these minor places, I think I said something to another agent about (re)designing/authoring what's in them to make them appropriate in what they 'give the player' for the point at which you are likely to find them. So if low danger band and near the early main quest locations, agent needs to reason about what role this place should be playing in a player's early game (ground this in research on good early game design for open world RPG games - find what research we have already, add to it if gaps). the higher the danger band and the further from the early main quest places the more you'd expect it to be found later on in a playthrough. Design accordingly." Every place is planned on purpose to be of use and interest at the point a player is likely to find it, never a pointless place: from its danger band and its distance from the early main quest places, its role (early help, waypost, early warning, later goal) and what it holds and gives, grounded in docs/research/early-game-places.md; nothing levelled against the player; minor local quests are not written until he asks, and the place leaves hooks for them (place-design, What a minor place gives the player).
- **Old lines are never rewritten; every rule applies to new dialogue** (owner, chat, 2026-12-20): "On dialogue, yes, leave all the previous lines as they are, they're not too bad. I don't ever want to rewrite them. Rulings apply to new dialogue going forward. And I have way more than three rules about dialogue!! We have a whole style guide, stuff about text rules, a bunch of things in skills..." The rule: lines on main before 2026-12-20 stay as they are and are never sent back for a rule; every dialogue check passes over them (their keys in `.claude/skills/dialogue-write/baseline.txt`, written once) and judges a new or changed line. Every rule of his, the style core, the style guide, the speech registers, owner-bar and the bans among them, reaches the writer of new lines, who reads them whole (dialogue-write section 5 step 1). The dialogue-iteration branch keeps the iteration's samples and tools; his rules are on main. In dialogue-write, lint.py, personality.py, echoes.py and owner-bar.
- **Calvian Waystation moved out of Jal-Veesa's sight** (owner, #131, 2026-12-20: "Calvian way station: agree with the move."): Calvian Waystation stands 270 m north of Jal-Veesa's centre behind the rise that hides it from the village (world -85627, 194888), moved from the map's mark 91 m away so its hostile scavengers are not beside a friendly place.
- **A give is used, never scenery** (owner, #131, 2026-12-20: "Lol in what way is "a view" useful for a player?"): A minor place's gives are each a thing the player gets, a service used, or knowledge the player acts on; scenery is never listed as a give. A high point counts only as a job done: someone there shows the player the place a quest sends them to next, in plain sight. (place-design, What a minor place gives the player.)

## 2026-12-20: interiors of every kind, by one loop

- **Every interior is furnished by the loop of place-interiors** (owner, chat, 2026-12-20): "I liked the latest studies. Build that approach into the interior furnishings skill. So it finds relevant held pieces, generates studies in the way you did, uses them as inspiration for its design, then uses the kit agent's approach to placing everything, inspects its results visually against the studies (for general quality and composition), zooms in on every bit of the stills and inspects for anything placed badly (e.g. clipping or hovering or nonsensical looking), and loops until it's all good. This should be made as fast and efficient as possible. ... Keep a critical eye on it yourself personally, we don't want an approach that only works for bakeries! / [a study] shouldn't be taken as a hard requirement for exactly what must be there, it should be taken as inspiration." The rule: Every interior is furnished by the loop of place-interiors: held pieces read from the catalogue, generated studies of whole scenes, never one piece at a time, as inspiration and the benchmark of detail (never a list of what must be there; 2026-12-23, below), design from held pieces, placing by the finder verbs, no stills while furnishing and dressing (2026-12-25, delivery); made as fast as it can be; proved on unlike kinds, never only one. In place-interiors and its references.
- **Before any room is planned, the whole place it belongs to** (owner, chat, 2026-12-20): "The room plan: there needs to be a whole-building plan stage first. Rooms aren't isolated islands. Very often they are part of multi room and/or multi-floor buildings, sometimes with more than one interior like a cellar or dungeon." The rule: Before any room is planned, the whole place it belongs to (every floor, deck, level, cell and yard) is planned (room-programme.md, The whole place first; place-interiors step 1). In place-interiors and its references.
- **No fixed list of activities or kinds** (owner, chat, 2026-12-20): "don't restrict to just these kinds of activities. Remember we are going to be furnishing mansions, courtrooms, bathhouses, ships, huts, hovels, smiths, guilds, faction houses, ruins, mines, Xanmeer, caves, pirates' nests, towers, castles, kothringi ruins, root caverns, dungeons, weird underground caverns, shipwrecks and more / not just the kinds I listed! Those are examples. Get the full list from our place records, and from the ambitions for future kits ... Decide how best to do it" The rule: No fixed list of activities or kinds: the kinds of interior are counted from the place records and the kits (docs/design/interior-kinds.md, tools/places/interior_kinds.py), each in one family with its own reference under place-interiors; nothing in the master assumes a hearth, bed or table. In place-interiors and its references.
- **A room's culture is decided from the building's style first, then the lore of its people in that place, then the person; never from race alone** (owner, chat, 2026-12-20): "This bakery is an imperial style building in Gideon. Who works there? Are they Argonian? Are marsh home pieces relevant? You have to be much smarter than this" The rule: A room's culture is decided from the building's style first, then the lore of its people in that place, then the person; never from race alone (room-programme.md, Who the room belongs to). In place-interiors and its references.
- **Every room has one starting point beside its family** (owner, chat, 2026-12-20): "You'll also need the skills to differentiate between when you're furnishing an unfurnished kit-built room vs editing a pre-furnished source place room. The end result should be similar, but will be some different ways in how you get there." The rule: Every room has one starting point beside its family: a bare shell (kit-built or made new: the kit's reserves and views) or a carried room (read as its maker left it, then per piece keep, relabel, swap, move, remove, add; studied as carried; before and after compared); place-interiors references from-a-bare-shell and from-a-carried-room.
- **Every place's outdoors is dressed (each outdoor space planned for its use) by place-interiors' loop, entered from place-grounds, every thing placed as the kit places** (owner, chat, 2026-12-20): "are we doing exterior dressing for Gideon and Giovesse and south watch? We should be, and placing things must also be done via the kit agent way for that too." The rule: Every place's outdoors is dressed (each outdoor space planned for its use) by place-interiors' loop, entered from place-grounds, every thing placed as the kit places; Gideon, Giovesse and South Watch included.
- **The first step of lighting any place, indoors and out, is an inventory of the fittings already there (kit or maker lamps, lanterns, sconces, braziers, hearths, candles)** (owner, chat, 2026-12-20): "yeees but also if there is some lighting already built into it then make sure those get lit too (e.g. in Gideon I think we have at least some lamps and things already placed), in terms of emitting light and looking like they are lit" The rule: The first step of lighting any place, indoors and out, is an inventory of the fittings already there (kit or maker lamps, lanterns, sconces, braziers, hearths, candles); each one its users would have burning is lit in both senses (a paired light record, and the lit form or flame); new lights only after; an unlit fitting only for a reason the plan gives (place-light, The fittings already there).
- **Every road type is laid by the kit's road method (kits/core/roadway.py)** (owner, chat, 2026-12-20): "Roads: can you apply the kit agent approach to roads as well? The kit has a road kit in it. What does it do, how can we do the same thing for our other road types too? Like how you've been doing with the furnishings" The rule: Every road type is laid by the kit's road method (kits/core/roadway.py): the whole route settled from its centreline first (finished levels from the sampled ground, gradient limit, no ponding dip), every wet reach given whole stock spans between two level dry landings from a measured stock table, piers on the sampled bed, the held pieces laid as one run on shared stations so joints meet; never a piece posed on the land under it and then tested. Ground is patched only where land comes through the road or a shoulder hangs, each patch listed with its fault; never a patch into water.
- **A layout run again writes only what changed** (owner, chat, 2026-12-20): "be cautious with this. I'm not saying don't do it, I'm saying see how it pans out. I don't want to get into more of those situations where we waste loads of time completely rebuilding something just to change one tiny bit." The rule: A room or space laid out again writes only the things whose place changed; a thing standing where the last run stood it keeps its row untouched. A whole new layout is for a composition that reads poorly, never the way to change one thing; watch what re-runs cost and narrow them if they grow.
- **The placing tool is worked on by the `placing-tool` agent (Opus 5.6, medium, 400k), always from the kit's own approach** (owner, chat, 2026-12-23 and 2026-12-20): "Don't have placing tool work done by fable any more. Must change to opus 5.6 medium" / "It should always look at the Gideon kit build kit approach and be aiming to use it for placing our things too". All work on the placing tool (layout.py, layout_kit.py, furniture_kit.py and the skills' placing steps) is done by the `placing-tool` agent: Opus 5.6, medium effort, compacting at 400k; before each change it reads how the owner's city kit does the same thing and aims to use the kit's code and method.
- **A walkway is never completely blocked** (owner, chat, 2026-12-20): "Placing tool: don't block the pavement/sidewalk ... just don't completely block the walkway is what I meant" The rule: A thing we place outdoors may stand on a pavement or walkway only where a clear way to walk stays open past it along that pavement (a person's width with room to pass, measured from the real geometry); it never closes the walkway, a door's ground, a stoop or a stair, and never stands in the cartway. The kit's trade pitches on street sections are used on that condition.
- **Rooms are right on the first placing** (owner, chat, 2026-12-20 and 2026-12-25): "if our tool was doing what it's supposed to it shouldn't even need any "rounds", the agent should just be able to look at the blueprints, generate studies, decide what it wants, and place everything all in one go. Like, really this should not be hard." (2026-12-25) "dressing and furnishing seems to have taken up tonnes of time today and scores have needed to go up in slow steps everywhere for each place, I want to make faster progress, like everywhere should just the placing the right amount and type of furnishing and loose items much sooner and faster with then the iterations for tweaks (and for improving our custom models etc), I don't think this should be that hard" The rule: A room or space reaches Skyrim's amount and kinds of thing on its first placing: its author is given the target counts and kinds for its kind before authoring, and a thin list is refused before any placing. Rounds are only for tweaks and for improving made models. The placing tool's bar is one go: an agent reads the room's plan drawing and datums, makes its studies, writes what it wants as one layout, and one run places all of it correctly. A refusal, or a round needed to reach the amount or kinds, is a fault of the tool or of what the author was told, counted per room and cured there. The room's builder still authors by relation and code places the kit's way.
- **A wrong approach is rewritten, then used** (owner, chat, 2026-12-20): "If the code or approach is wrong, then it *does* need a big rewrite." "don't try and stumble on with a bad approach, sort the approach out then use it." His caution about rebuilding concerns only automated builds, tests and checks that rerun more than a change touches. The placing tool is rebuilt to the kit author's review and proved on its fixture rooms before any place is furnished with it.

## 2026-12-25: the pictures he is shown (chat)

- (chat, 2026-12-23) "I would like to see lots of images from the place/kit agents as they go along ... basically I just want to see the work unfolding." Then (chat, 2026-12-25): "Creating pictures is not important for me, only give me pictures of they are created as a side effect of some of the work."
- The rule: No picture is made for him or for the gallery. The gallery shows only pictures the work made anyway: agents put them in ~/.argonia/state/gallery/<lane>/ with captions.jsonl, and the tick clerk builds the page (tooling/gallery.py build) and keeps the published page up to date every 20 minutes ([tick-clerk](../tooling/tick-clerk.md)).

## 2026-12-23: Opus 5.6, new art and kits, furnishing, unique places (#131, chat)

- **Every Opus subagent on Opus 5.6 at medium** (#131): "Change all opus subagents to 5.6 (look up the model ID if you need to) at medium effort." (chat): "Don't have placing tool work done by fable any more. Must change to opus 5.6 medium". Every Opus agent type, the placing-tool agent among them, runs `claude-opus-5-6` at medium effort; no subagent runs Fable.
- **New art and new kits are ours to make** (#131): "Delete our old 'no new art' rule, give opus complete freedom to develop and iterate new kits as needed. Any new kits must use the Skyrim approaches to developing high quality high performance assets". Every new kit or asset is made the Skyrim way (docs/design/skyrim-asset-methods.md); when one is worth making is the ruling "Held or made, piece by piece" below.
- **Opus owns furnishing and dressing** (#131): "Give it full license and ownership of our furnishing and dressing approach, we have not had good results anywhere yet. ... As before, furnish one Gideon room to high quality before rolling out more widely. With generated studies in the loop, do not focus on just one piece at a time, that will take forever, generate whole scenes and use them as references."
- **Exterior studies** (#131): "For exteriors, plan how to generate as few studies as possible that cover all the key exterior views and areas that need to be covered. Use them as the benchmark for level of attention to detail and design quality for any more minor bits of the city that don't have a generated view."
- **Kit building may be overhauled** (#131): "it can overhaul our previous approach in general to kit building as well if it thinks it can improve it or make it faster (I want to keep the concept of the 'three levels' but the ordering can be different and it can re-engineer the loops)."
- **Every Sonnet subagent on Sonnet 5.6** (chat): "Update all sonnet subagent types to sonnet 5.6". Every Sonnet agent type (deliver-simple, dialogue-rewriter, paper-player, reader, research, trawl) runs claude-sonnet-5-6, each at the effort its own agent file sets.
- **Furnishing and dressing are authored, then placed by code** (chat): "The furnishings approach btw - it is really really important that it is fast, as we will have thousands of interiors in our game. So I am imagining something like, when we come to a new place, an agent works out what pieces we need, builds kits for them, authors what needs to be in each building and each room of the building, then can just run code to populate all of them. Or something along those lines, the lane agent will probably design better. I just don't want to be going slowly through laboriously hand placing everything, we are getting rid of that earlier ruling (check our rulings records) and aiming for a much faster automated high quality approach". Furnishing and dressing, indoors and out, is authored per place, building and room and placed by code in one run, fast enough for thousands of interiors, to his quality bar: an agent works out the pieces a place needs, has kits made for them, writes what each building and each room holds for its own use and household (a carried room read and planned first, never stripped and begun again), and code places all of it. No agent furnishes by hand, thing by thing. The Opus 5.6 furnishing agent owns the design of the method and may better it. What code places is still placed by relation from the real triangles, free space found first (P-placed-as-the-kit-places), and its results are checked by counts and checks in code, with no stills until the end sample (2026-12-25, delivery), a fault cured in the code, the kit or the authored list. Every room is still planned for what it is in the game (2026-12-15, #128: "Means inventory, analyse, think critically, plan, follow the interior guidance, design").
- **A place record's number of people and radius bind nobody** (chat), of place records: "be careful with these, some things were only ever rough estimates to be overwritten - in particular, the number of people and the radius are completely arbitrary and shouldn't be taken as requirements". The place as designed and built sets both and the record is rewritten to it; no check holds either to a range (with "The cast is designed", 2026-12-19).
- **A minor place's inside is designed when the place is built** (chat), of inside designs, scored comparisons and room plans for every minor place at once: "No need to do this now, this comes when we actually come to building each place. Unless you're just doing very high level right now." The inside of a minor place is designed when that place is built, not ahead for the whole province: until then its design row and its record say at most, in a line, what its inside is (what kind of space and what makes it its own). Its outside silhouette, kind and what it gives are designed now.
- **A place is built from the whole of what the world says of it** (chat): "We need to be holistically considering everything, so that the places can be fully integrated into the game with all the right people, routines, quests etc etc." Every place is designed, built, furnished and dressed from the whole of what the world says of it: its story and quests (each quest state, person and thing), its people and their days, its demographics, the services it owes a player, its law and who runs it, its lore and record, and the owner's rulings; read together before the kit or a room is designed, so the finished place takes every person, routine and quest without rebuilding. The record is read as the brief for what the place is and promises, never for its number of people or its radius.
- **Spaces part inside, part outside** (chat): "And on dressing, also need an approach for things that are kind of interior and exterior blended, like open sided rooms/areas/buildings/arcades and market stalls". The one furnishing and dressing approach covers a space that is part inside and part outside (an arcade, an open-sided hall or room, a porch, a market stall under its awning) as a kind of space of its own, in the outdoor cell: under the cover it is planned and placed as a room, at its open sides as a street (the way past stays clear, it is seen and entered from outside). The outdoor placing agent owns it.
- **Held or made, piece by piece** (chat): "I also don't want to abandon using our Skyrim and mod assets entirely! E.g. surely we don't need to remake new garlic bulb assets, what's the value add of that? The tables and stuff yes I get, the ones we have don't look right, but the garlic? We need a smart nuanced line for agents on this stuff. And loose collectible things generally should be the already owned ones I think? And all our lovely mod assets for Argonian things, weapons and armour... There's loads of other stuff. I'm not saying build everything ourselves, or always use owned assets if they exist, I'm saying something smarter in between". Held or made, piece by piece. A held piece, Skyrim's or a mod's, is used where it already looks right in the place. Loose things a player picks up, eats, reads, wields or wears are the held ones, never remodelled. The mods' Argonian pieces, weapons and armour come first wherever the people are Argonian. A new piece is made for what sets a place's character and looks plainly wrong as held (furniture, fixed fittings), and for what matters to the eye and nobody holds. Each made piece carries one line saying which held pieces were tried and what the still showed. Pieces he ordered made by name stay ordered: the tribes' signature weapons, the Eye of Argonia, our own cloth in place of mod banners. New art stays free to make; this says when it is worth making. A Hist tree is always the held one (next).
- **Hist trees are always the held Hist models** (chat): "Hist trees should always be our owned Hist models btw". Every Hist tree anywhere (a kit-built city, a minor place, the grounds) is the held Hist model, living, sick or dead; none is ever modelled, generated or stood in for in the game files. A kit leaves a marked stand-in in its own work, a model whose name ends in Hist, with its place, footprint and height, and the intake puts the held model there; its sick and dead states are the held model retextured.
- **Built with Skyrim's methods, for look and speed together** (chat, of a 30,000-triangle floor that had been written down as his): "this is not my ruling. Might be from an agent. My ruling was that everything needs to be built in such a way and using the Skyrim tricks (an agent researched a while ago) to ensure high visual quality and high performance". Everything of ours, a generated building or piece included, is built with Skyrim's own methods (docs/design/skyrim-asset-methods.md) for high visual quality and high performance together. No fixed triangle number is his.
- **Any kit may be changed, Opus leading; the look is the bar and Skyrim's cost the measure** (chat): "You absolutely can change things in any kit. Opus 5.6 must always lead. Those kits are agent created. I have set the quality bar in terms of how it will end up looking, opus needs to do all the Skyrim tricks to get it to the same computational cost whatever that means in practice, it's not just triangles. And avoid having to do any long "bake" runs or whatever, the codex agent didn't have to do that, it was able to work and iterate very fast". Any kit (the city kit repo's Gideon, Tsonac and Thorn, and ours) may be changed by the Opus 5.6 kit agents, who lead. The bar is how it ends up looking; its cost is brought to Skyrim's own by every method Skyrim uses (draw calls, textures, collision, LOD, occlusion and lights as well as triangles). The kit loop has no long bake or batch run: it iterates in seconds to minutes. The signs of a kit-built place stay as he authored them (K-kit-services-and-signs). No fixed triangle number stands in for either.
- **Every place unique, told apart by silhouette** (#131): "Every place (city, town, fort, ruin etc) must look and feel unique inside and out so we can reuse code across kits but do things flexibly enough to achieve this uniqueness. And everywhere should be designed such that it will be distinguishable from other places by silhouette alone".
- **The lead orchestrates; Opus leads on modelling** (#131): "you can do general high level orchestration and efficiency pattern review but go with its expertise on modelling."
- **Fal credit** (#131): "You have $15 of Fal credit." The session's Fal spend, every lane together, stays within 15 dollars.
- **Builders furnish and dress as they build** (chat, 2026-12-23): "What's the call on furnishing/dressing? Bulk tool or interiors/exteriors agents doing as they go along? I lean the latter", then "Approved" to the lead's plan: the agent that builds a room or space authors its defining furniture by relation in `furnish.json`; code poses, fills goods, proves once and writes the rows; rolled out to Tsonac and Thorn once the two trial rooms pass, Gideon's rooms the same way by a kit agent (`docs/furnish-while-building.md` in the kit repository; review `~/.argonia/state/furnish-while-building-dec23.md`).
- **A kit fault is taken past its own kit** (chat, 2026-12-23): "Whenever you find and fix a kit fault: consider if there is a general case to fix across other kits or reusable codebases, and/or a general principle to add to/update in the relevant skills."
- **One second fast update of Gideon, then no more** (chat, 2026-12-23): "Yeah do that one but only that one, then for all further in-game checks do them with the main update later."
- **No red boxes on the look stills** (chat, 2026-12-23): "These red squares also no longer look helpful to me, get rid". No still the studio's look tool draws carries outline boxes marking faulted pieces; the position label, the compass and the scale mark stay. Faults are read from the probe's answer.
- **The 90 per cent bar is for the built place alone; everything else has no known gap** (chat, 2026-12-23 and 2026-12-24; #131, 2026-12-25): "the 90% quality bar always applied only to the building (interiors and exteriors) and dressing and furnishing. Quests and people and dialogue and services and stocking and navmesh etc etc as usual just need to be delivered to my specifications with no known gaps or issues." It covers the buildings outside and inside, furnishing, dressing and kits. "Dressing shouldn't be included in that score at all, only in the dressing score" and "(same for interiors too, dressing is only to be scored in the dressing score)": the four items are each scored on their own work alone and each reaches 90: the buildings outside, the buildings inside (the built rooms), the furnishing and dressing of the rooms, the dressing of streets and open spaces; no building or room is scored down for what stands in or about it. 100 means everything he asked is delivered to his standing requirements with no known gap: a finding of an inspector or a reader counts only where it breaks a rule of his or a check, and there are no rounds for taste. (chat, 2026-12-25: "The bar for the "everything else" stuff - it depends on exactly how agents are scoring these places. I have said 100, what I mean is 100% of what I asked for is delivered. It doesn't have to mean necessarily like "a fresh agent 100% of the time things it looks perfect" for taste reasons or whatever. This is a bit nuanced. But just deliver what I asked for, basically, against my usual requirements for those things, don't go chasing some agent's idea of perfection outside that." / ""buildings outside" category keeps getting scored down for dressing. Dressing shouldn't be included in that score at all, only in the dressing score") His words on the bar itself: "with all of these agents making places, double check they know they are aiming for the 90% level not perfection. When they're at 90%, they can stop there and you can focus on getting them in the game and getting everything else about them built too." and "Remember everything needs to meet the 90% level not absolute perfection. I'm a bit nervous that the blind reader approach as currently running will keep turning up little things to perfect forever. I'm not saying completely stop it, I'm saying get us to 90% so we can move on". The lead's rule made from these, for building work: one no-brief reader sitting per piece of work (rooms and streets: the end sample, 2026-12-25); cured from it only the plainly broken, what stops a player, ruling breaks and what makes a room or place not read as itself; the rest listed "left at 90"; a reader's mark is never a gate. The authoring of place records is outside the bar (chat, 2026-12-24): "90 percent bar doesn't apply to the minor places *authoring*, just to *building* places. The authoring must be perfect." (P-minor-places-reauthored-province-wide).
- **People, talk, services and the main quest are made beside the building** (chat, 2026-12-23): "Can any of that also happen in parallel too? Creating the cast of people, dialogue, services, the main quest up to departure from thorn, etc etc. decide on the sensible sequencing for me". A place's people are cast once its rooms are built (P-cast-designed-not-counted); talk, services, stock and the main quest are made beside the building of the other places, not after all of it; the lead decides the order against the rest of the work pile and records it. How much of the main quest: the section below. Intake of each city comes when its builders say 90 per cent.
- **Builders dress their own spaces and are set their own bar** (chat, 2026-12-23 and 2026-12-25): "do we _need_ an outdoor agent here too? I've told the exterior and interior lanes to own their dressing and furnishing". (2026-12-25) "Why do you have a local outdoor agent? Surely it could be a cloud session? "For Thorn, Tsonac, Ysan, Highwater and Teel-Fen it only measures, and writes orders for me to send to their own sessions." This sounds crazy, just set those lanes their bars and leave them to iterate?" The rule: A city's exterior and interior builders own the dressing and furnishing of their own spaces and rooms: one intake takes rooms and spaces alike. A place with a builder session of its own is given the bar and its measure directly and iterates to it; no local agent measures for it or writes its orders. (how a brief sets the bar: L-lanes-iterate-to-their-bar.) A local outdoor agent only finishes places that have no builder session of their own.
- **Made furniture gets the buildings' care; loose things are the game's own** (chat, 2026-12-23): "They must be doing generated studies for the rooms (up to one per room; don't do them perfectly object) and doing the zoomed in grid inspection thing etc. We need the same attention to detail with furnishings as with the interiors and exteriors themselves. And are they placing actual Skyrim and mod things for the loose items? Worried they're creating new things that won't be pick-up-able". Furnished rooms reach him only drawn with the real pieces.

## 2026-12-24: every interior serves the player, and the lead's duty to every agent (chat)

- **Every interior serves a purpose for the player.** "For all interiors agents: must obey my rulings about every interior serving a purpose for the player. Find those rulings. There may be more than one. A city full of people's homes that affect nothing about what the player can *do* in their playthrough is boring. Surely we did some good design and research work on this somewhere?" Each room behind an outside door has its use and what
  it gives the player as a row in the place's programme before it is built, furnished or cast; the yardsticks of
  2026-12-03 are counted by a check (`python -m tools.places serves <place>`). Homes too many become the shop, workshop,
  store, office or lodging of someone already in the cast.
- **The lead delivers through every agent, and no agent stops unseen.** "You need to be staying on top of and keeping
  track of all these agents!"; "it's about _you_ being responsible for orchestrating and delivering all of this work with
  all of these agents. I am leaving it all with you. Do everything on your power". A stopped cloud session is woken with
  what it owes, or its work is taken over; he is never asked to restart one.
- **Agents decide for themselves from the files.** "Don't be a bottleneck with those agents, e.g. one said it was waiting for you to tell it what rooms need to change use, but can't it just have access itself to all the information needed to make that decision and do it itself rather than waiting for you? Same for all agents for things like that". A brief carries the rule, the check and where every
  record is; the agent decides, records and carries on.
- **The rulings are read again in full for the current work and passed on verbatim.** "have it read all of them again in full (all!) and return anything that is relevant to the current work ... Pass relevant ones verbatim on to relevant agents. Keep a list of them for yourself so you can keep holding all agents to account against them." The list is
  `docs/rulings-for-current-work.md`. And, the same day: "Relevant skills for this type of work clearly need to have something about getting a sonnet subagent to scour the rulings as well, and something on keeping track of them so they survive auto compactions etc. for planners and for interior and exterior deliverers." A Sonnet agent, `rulings-scout`, reads
  every source; each planner and deliverer copies its rows into the ledger in its own state file, reads it again after
  every compaction and settles it before landing (the skill `rulings-ledger`).
- **Minor places are rewritten whole, as places of wonder** (owner, #131, 2026-12-23; chat, 2026-12-24): "add to your work pile - reauthoring and editing minor places province-wide. You have full freedom to change them completely including their type, as long as you obey all my rulings and work towards achieving all my goals and update all the records and data correctly." Then: "I also skimmed the atlas and can't see any difference in it after our work on silhouettes, "each place is a discovery", and making minor places less boring. It's still loads of dull similar sounding hamlets, camps, mines etc. what's going on, sort it out." Then: "This is unbelievably annoying. Go back to my original exact wording in my request from the comment. I wanted our set of minor places COMPLETELY OVERHAULED in line with what I said. Pass my exact wording onto the lane in addition to your brief for it. Sort this out. I want all their place records and data and atlas entries completely rewritten. We will be building all of these places with custom kits so we can be ambitious." Then: ""Deshaa Post, a small watch post" is now "The Purse Beam, toll bridge with a wagon on top". This example is SO BORING. ENOUGH of the bureaucracy and tolls and tallies and records. This is BLACK MARSH we are talking about. Give me EXCITEMENT and uniqueness and wonder and discovery. Ground everything in lore. Yes you can keep project Tamriel names but can also tweak them if necessary, and you do not need to stick to the types (e.g. hamlet, outpost); they should be a rough guide to the size/scale of the *overworld* of the place only (but somewhere with a small above ground presence can still have any size of underground presence as we desire, designed place by place)." Every minor place's record, data and Atlas entry is rewritten whole, province-wide, and each place is told apart by its silhouette. A place's idea is excitement, wonder and discovery grounded in Black Marsh's lore, never bureaucracy (tolls, tallies, records). Project Tamriel's names may be kept or tweaked. A place's type (hamlet, outpost) is only a rough guide to the size of what stands above ground and may change; its underground is of any size, designed place by place. The places are built with custom kits, so the designs are ambitious and promise only what the kits can deliver. And: "90 percent bar doesn't apply to the minor places *authoring*, just to *building* places. The authoring must be perfect. The actual silhouette images should be treated as rough guides, and can be edited or changed - The main thing is that I want all of these places really properly authored and designed as exciting discoveries and experiences, in line with the verbatim comment I put on the issue, and designed in such a way that, from the ground up, metaphorically speaking, they will all have unique silhouettes. So you can use the existing generated silhouette stuff as a guide, but don't design exactly to it necessarily. Or at least, don't let it get in the way of interesting design. The interesting and exciting design is more important. And the end result needs to be unique silhouettes, but the current set of unique silhouettes we have can just be a starting point or an inspiration and can be changed. Do some more research on how Morrowind achieved its level of uniqueness, unusualness, alien experience, and feeling and vibe, and apply to this authoring design work too." The authoring of a minor place must be perfect: the 90 per cent bar is for building places, never for authoring them. The existing silhouette images are rough guides that may be changed; the interesting and exciting design comes first, designed from the ground up so that every place ends with a unique silhouette. How Morrowind achieved its uniqueness, its alien feel and its mood is researched further and applied to the authoring. Then, of the first draft of the Paatru village Mud-Croak Mere (chat, 2026-12-24): ""a village whose first elder has grown to the size of a hall and wants to be told who is Emperor" that sounds stupid. And do we even have the ability to deliver giant people without causing issues? And everything needs to still be grounded in lore and extrapolation, random elders growing to giants surely is just completely made up?? Mainly (but not exclusively) I am interested in these places being *physically* places of wonder (because we now know we can do interesting physical building kits), although yes also with interesting local story hooks. The lore grounding is as crucial as ever. Get everywhere reviewed." Every wonder is first a physical one: a thing a kit can build, that a player sees from outside and walks through, with a local story hook beside it and never instead of it. Every call cites story/lore/ or the written extrapolation, and an invented marvel with no root in the lore of its people, region or era goes. Everything is deliverable by what we hold and can make: no giant people or creatures, and nothing that needs an actor, a scale or a behaviour we have not built and seen working; each design says by which kit method or block it is delivered. Every place is reviewed against this. Then (chat, 2026-12-24): "For the "places of wonder" thing, research how breath of the wild did this as well. The reviewing agent must read the research verbatim (botw, totk, Morrowind). Some of the stuff I've read so far in the atlas frankly sounds incredibly stupid. Like the argonians who live on the water lollies at highwater but then "hold their breath" when they come down? That is so dumb, not least because argonians can breathe underwater anyway! I don't know what the answer is but you need to set some much much better rules for this "wonder" stuff overall, grounded in lore and research, so it's not just random AI made up rubbish" The wonder of places is designed to written rules (docs/design/places-of-wonder.md) grounded in the lore and in research on how Breath of the Wild, Tears of the Kingdom and Morrowind did it (docs/research/places-of-wonder.md); whoever writes or reviews a place reads both whole first, and nothing in a place contradicts what its people are (Argonians breathe under water). Then, on those rules (chat, 2026-12-24): "what about the examples I liked, in the comment I originally put on the issue? Places carved into cliffsides like that real world town it referenced, places built inside huge hollow trees, places built down into sinkholes (you can patch the terrain) and spiralling round their sides, treehouse/canopy places, various types of delves etc? They won't be fully captured by the silhouettes stuff I don't think." ""Living Argonians do not build in stone" I think we can relax this if we can come up with a lore friendly reason." ""People live in the dry" ok but argonians are amphibians and I do want to explore interesting amphibious settlements as part of this game if we can swing it (don't *over* react to this, I don't mean everywhere, I mean designed in nicely as part of the overall set)" A place's wonder is its form in the ground as much as its outline: the forms he listed (towns cut into cliffs, communities inside huge hollow trees, places down sinkholes and round their sides by a ground patch, canopy places, every kind of delve, and the rest of his comment on #131) are each used a planned number of times, shared out by region in docs/design/places-of-wonder.md; a place met at the rim or inside passes with no far outline, and what stands above ground is still told apart by its silhouette. Living Argonians may build, mend or cut stone where the record gives one of the lore's reasons written there. Six settlements, each of a different kind, are built half in the water, and no more, promising only what the game was measured to do.

## 2026-12-24 and 2026-12-25: Ysan, the Pale Harvest, and how far the main quest is delivered (chat)

- "Overriding something I said earlier: you can actually deliver Ysan (custom build not source place, get one of the cloud sessions to do it when they're free; reason through what can be directly reused if anything from existing kits, per our kit and reuse strategy, building and material cultures etc) and pale harvest (use the source shipwreck; make it so it has its mast slanted poking out of the water, patch the seabed land if needed to raise it up). Sort out the question about undead and draugr and whether they're too Nordic or not. And deliver the whole of that main quest so it doesn't just end at the point of leaving thorn. With Ysan (and all other minor places that the main quest touches), factor quest requirements into the minor places reauthor that's happening, they can still be reauthored if we want but just need to also enable the main quest stuff as required."
- Ysan is a small stone and timber place, delivered, built custom and not from a source place, by a cloud session when one is free; what can be reused directly from existing kits is reasoned from the kit and reuse strategy and the building and material cultures. It is reauthored with the other minor places if wanted, and enables what the main quest needs of it.
- The Wreck of the Pale Harvest is delivered from a source shipwreck: its mast slants up out of the water, and the seabed is patched to raise it where needed.
- (2026-12-25) "Your responsibility is to deliver up to the end of main quest 7 (the one that goes to the pale harvest), not the whole game!" Said after kit briefs were begun for the 19 places of main quests 8 to 19: "woah woah I didn't ask for that!"
- The work in hand is delivered up to the end of main quest 7, the one that goes to the Wreck of the Pale Harvest, with the places those quests need; not the whole main quest and not the whole game. Nothing is begun for main quests 8 to 19 or for the places they wait on (no kit, brief, building, people or game files) until he asks; their records and lines already on main stand as they are. A minor place the main quest touches still enables what the quest needs there; which of them may be reauthored is "the places a quest sends the player to stand", below. This is the current rule on how much of the main quest is made, over the sentence on the whole main quest in his words above.

## 2026-12-24: the walking dead of Black Marsh are never draugr (decided by the lead for him)

- He asked: "Sort out the question about undead and draugr and whether they're too Nordic or not." The answer is that a
  draugr is too Nordic and never stands in our world. Its body has a Nord's harness, belt and kilt modelled into it, 287 of
  the 309 armed draugr of Skyrim.esm carry Ancient Nord arms, and nothing in our lore puts draugr here.
- A plain skeleton is not Nordic. It is bones and nothing else, so it stands for the Kothringi, sailors and Dunmer, with
  the arms of its own people in place of the Ancient Nord ones Skyrim gives it.
- The Argonian dead use the bodies that Curse of Cipactli and King of the Murkmire made for them: the Bog Blight for
  the drowned, and tailed Xanmeer, Naga and Argonian skeletons. Ghosts and wraiths are Skyrim's ghosts, dressed as the people they were.
- The table of who uses what is in `docs/design/ecology.md`, "The walking dead"; the reason is point 7 of decision 0006.

## 2026-12-24: a room looks as if its owners furnished it (chat; the rule is the lead's reading of his question)

- He asked: "Is something furnishing the House Cardruhn secret room/area to *look* and feel like a necromancers faction? (And the generalisable case of this sort of thing, like interiors furnished to look like they were furnished dby the people/factions they belong to?)"
- An interior is furnished to look as if the people or faction it belongs to furnished it. Each faction and people that
  owns rooms has a look with its signature things in `docs/design/whose-room-it-is.md`; each room's row says whose it
  is; a respectable front shows two or three small wrong things, and the rooms behind it show the owner plainly.

## 2026-12-24: Teel-Fen Weir and Reed-Sill Weir are overhauled (chat)

- "As part of the minor places reauthoring, re-do Teel-Fen Weir and Reed-Sill Weir, both are super boring, overhaul them completely in line with all of the principles for that reauthoring work as discussed. Again, give the agent my full comment verbatim on it as well as your brief and whatever else it needs to know to make them unique and deliver what is needed for the main quest. They do not have to be weirs. Frankly there are too many weirs and they're all quite boring. Sort out any knock on impacts for quests and story stuff and anything else, I authorise you to make moderate changes to the bits of story and quests affecting those places."
- No kind of minor place repeats dully, weirs above all. Teel-Fen Weir and Reed-Sill Weir are overhauled completely, by every rule of the minor places' reauthoring, need not stay weirs, are each made unique and still deliver what the main quest needs of them; every knock-on for quests, story and the rest is sorted, and the lead may make moderate changes to the bits of story and quests that affect those two places (never the main plot's structure or the lore).
- An owner's order passed to an agent goes with his full comment verbatim, beside the lead's brief and whatever else the agent needs.
- "Get cloud agents to do them" (said a minute later, of those two places). Cloud agents do the two places, Teel-Fen Weir and Reed-Sill Weir. The lead's reading: cloud kit sessions build them, as with Ysan.

## 2026-12-24: a place's builder may make rock and cliff kits, and they are in the register of kits (chat)

- "Should also have something to the effect that agents building places are also allowed to build (and reuse, once they exist) kits for rocks and cliff pieces as required, e.g. Tsonac did already, and we need a good way of keeping track of those alongside our other kits"
- An agent building a place may build kits of rocks and cliffs as the place needs them, and reuses one that exists where it looks right. Every such kit has its row in the one register of kits, beside the city kits (kits/register.json in the kit repository, our copy newworld/places/kits.jsonl): what it is for, who made it and where, its pieces, cost and picture, who uses it and how to take it.
- `python3 -m tools.newworld.place_designs register` prints the register; a place that stands on a kit it lacks fails its check. The recipe is place-source, section 0, step 3.

## 2026-12-24: every part of a kit is seen before it is handed over (chat, of Fort Thornmoth)

- "Thornmoth from jetty still on the gallery from 2:44pm looks very basic, has it been fixed since? / Fort Thornmoth - yeah and like all the materials stuff looked really basic too, I don't know how this slipped through? Aren't the thorn agents owning and iterating it?"
- A kit's hand-over is judged by its pictures, not its counts (the lead's reading): it carries one clean picture of every district, outwork, outlying building and room, each read by a reader with no brief for its form and its materials, and what looks basic is cured before it is taken in. An outlying building gets the same work as the city's own streets.
- `tools/handover.py` in the kit repository lists and checks them; `kit_intake data` and `rooms` refuse an export that lacks them (place-kit-session, A hand-over is judged by its pictures).

## 2026-12-24: how a place is named (chat)

- "I'm also suspicious of the names being invented for some of the minor places too, what is that grounded in? Anything? Sort it"
- A place keeps its name on Project Tamriel's map or in the lore. A name of ours is built from the attested words of whoever gave it, with the derivation in the record's name_from; who named it and when decides the language; plain English is for a thing seen, an owner or what is done there; nothing is made up for its sound, and names already given that fail are changed. docs/design/places-of-wonder.md, Names; evidence docs/research/place-names.md; check python -m tools.newworld.place_names.

## 2026-12-24: new banners may be made by Opus itself (chat, of the Gideon rooms)

- "If we need new banners btw generally I am happy for opus 5.6 to make them custom as required rather than always having to go through fal."
- A new banner may be made by an Opus 5.6 agent itself, its mark and where needed its cloth, or with Fal: the agent chooses. The rest of the recipe stands: who warrants one, the mark from the lore, the look beside the set, and the approved banners unchanged but on his word (skill banner-make, section 3).

## 2026-12-24: the frame rate of a place we build (chat)

- "For frame rate, whatever we get currently in Hellstrom and Jalvisa, that should be the target for our new built places. And once you've figured out the right reusable, shareable ways to get the right performance, get that shared across all kits, current and going forward, and in the right skills and whatever. So ideally, instead of creating everywhere and then having to spend ages cutting them, going forward we should be able to just create them as high performance first time. / It is absolutely critical we have good framerates everywhere so we need to be confident that our approaches will work across all places we're building. / (of taking those two places' cost as the budget) weeeeelll no not quite, I think frame rate is capped at 60fps in Skyrim? Those places might actually be light enough that in theory it could go beyond 60 and is capped, if you see what I mean? They might actually be lighter than they could be. So our new places probably could be heavier and still get to 60fps or whatever our target is"
- A place we build runs at the frame rate Helstrom and Jal-Veesa have now. That rate is the target; what those two cost to draw is not the budget, since a capped rate can hide room to spare: the budget is what still meets the target, by measurement. Its methods live in the shared kit code, the kit briefs and the skills, so that a place is made fast the first time and not cut afterwards.
- "I worry that only Gideon's kit is cutting draw calls and working on performance? What about everything else? The farm and shipwreck and nenria should be fine as they're source place based."
- "No outdoor view has reached 60 yet, and part of the cost comes from the mod collection" I don't know if 60 is the target or not, you need to get an agent walk to measure framerate in Helstrom and jal veesa over a period time, and use that as the target. I've played those myself and they felt great so whatever that is, that's the target.
- Performance work is done in every kit-built place, never one alone; carried source places are fine as they are. The target is the frame rate an agent walk measures in Helstrom and Jal-Veesa over a period of time, whatever it comes to; 60 is not assumed.

## 2026-12-24: work that can run in a cloud session runs in one (chat)

- "As a general way of working for planners (get it in claude.md and wherever else): use cloud sessions for work that can be done on them. This will enable us to do more in parallel as we will be less constrained by memory and processor on the build machine."
- "Ok start the cloud sessions yourself rather than requiring me to do the copy pasting. Opus 5.6 medium. Make sure they access and use and obey all relevant rulings and skills."
- "Several sessions are waiting for you. They seem to send pictures back to you but why dont you just get them to run their own reader subagents?"
- Every piece of work that can run in a cloud session runs in one: the lead starts it itself (Opus 5.6, medium effort), never asking him to paste a prompt, and its prompt makes it read and obey the relevant rulings and skills. A session reads its own pictures with its own reader subagents and never waits on the lead for that. Only work needing the game's files, the build machine's tools or the play machine stays local.
- (chat, 2026-12-25) "Also check what is currently running on the build machine and move to cloud sessions anything that can be. That is the standing rule going forward as well, so things don't queue for the build machine unless they absolutely have to"
- Nothing queues for the build machine unless it has to: each running or queued job is asked at every tick whether a cloud session can run it, and one that can is moved. Whether it can is measured from the files it reads (~/.argonia/state/cloud-movable-jobs.md), never guessed.

## 2026-12-24 and 2026-12-25: every room and street is full, whatever its use, and walls are designed (chat)

- "The wall dressing in those images looks kind of just like bad interior design? Could do with some research on interior design for wall dressing and factor in! For interiors that you would expect should have interior design that is, obviously not like wild caves and dungeons and whatever. Use your common sense. And yeah overall a bit sparse."
- "Bookshop looks sparse too. Lots of these furnished interiors do tbh."
- "Furnishing only working on Gideon's rooms?? Every room everywhere was looking too sparse. All lanes owning rooms should be upping this against skyrim's measured figures. Doesn't have to all be done by one furnishing agent! Parallelize per place."
- (chat, 2026-12-25) on rooms left "bare by their use" (a fighting ring, a ship's hold): This is a terrible excuse. Do not allow this except in very rare circumstances. Does Skyrim, Morrowind, oblivion leave totally empty undressed arenas or ships hold (or anything else for that matter)? I very much doubt it
- (chat, 2026-12-25) of nine rooms under the mark at two places over 90: Yeah exactly because really what you've found is that those places *aren't* at 90 because those 9 rooms fault
- (chat, 2026-12-25, with the gallery's still of Gideon's street by the quay) "Gideon's streets also looking very bare to me (un-dressed) e.g. attached"
- (chat, 2026-12-25) "Your measures taken from Skyrim are super basic, just percentages. Sure that gives us amounts for streets and open spaces but tells us very little qualitative or interesting"
- A bar taken from Skyrim says, beside any amount, what is there and how it is arranged (groupings, what each kind of building has outside, what tells a story, variety, focal points), as patterns to author from and questions an inspector asks.
- Every room and every outdoor space (a street, a quay, a square, a yard) in every place (Helstrom apart, 2026-12-25) is as full as Skyrim's of its kind, by measured figures and patterns: every lane that owns rooms or streets raises its own, per place and in parallel, with the one furnishing method. Nothing is passed as bare, empty or outside the density table by its use: a ship's hold, a fighting ring, a cellar, a jail, a mine, a cave, a ruin, a tomb and a street are each read against Bethesda's own of that kind, measured, and dressed to it; an exception is very rare and has that measurement beside it. Interior design of the walls is for lived-in and designed interiors: wild caves and dungeons are dressed as Skyrim's own are, not as a home.
- A place whose rooms carry a known fault, or whose streets are bare, is not at 90, whatever its average says: curing a known fault is never extra polish, and the figure reads under 90 while any room is under its kind, empty, of an unmeasured kind or has an open walk fault.

## 2026-12-24: generated studies of a kit-built place (chat)

- "Look of the kit-built places" I didn't see any generated studies for those two places you mentioned, these builders should still be doing generated studies - but for key overall ones, they should be thinking critically about them and redoing them if they don't look great for whatever reason. A lot cascades from those early generated studies so it's important for them to be good. Try to have them apply what my own taste would be. Sometimes I will make my own overall concept art to start from in future
- "That could be an infinite loop: "Each is judged in writing against your taste and redone until it is great, before any modelling" so set a fal budget for each, and if it can't get one that looks good enough, then skip it and it should design itself from scratch and just use generated studies for more specific views and smaller bits, using some of the already built stills as reference images for shapes and layout and whatever"
- "Yes studies are always generated through fal. Sort it out"
- Builders make generated studies, always through Fal. Each key overall study is judged critically by his taste and redone at most three times; if none of those is good enough it is skipped, the builder designs that view itself and makes studies only of more specific views and smaller parts, with stills of what is already built as reference for shape and layout. Where he gives his own overall concept art, the place starts from it.

## 2026-12-24: the places a quest sends the player to stand; shipwrecks stay (chat)

- "Also forgot something really important: I already reviewed and signed off the main quest storyline. I am fine with the early couple of weirs being reauthored as discussed but I don't want the other later main quest locations reauthored or changed. The minor places you pass through or by can be (as long as they still deliver what's needed, like boat services and whatever) but the actual destinations should not be"
- "Similar for the major faction places too but not quite the same, I haven't signed off those stories fully and I know they need work. But their most major places I think shouldn't be reauthored. E.g. the pirates Aphon Isle and Skeith isle places. Again use your common sense on my behalf please"
- "Ysan stay as stone giant please"
- A place that the main quest goes to may be reauthored, and still gives the quests all they need of it. It is written first as a proposal beside the place as it stands; its record, the quests and the story explorer change only after he has approved that place. A place already built stands. The most major places of each major faction that the main quest does not use are not reauthored, chosen by common sense; its lesser places may be. Ysan stays the stone giant. The minor places the main quest only passes through or by keep what the quest needs of them (a boat, a ferry, a way through, a person met). The list of what stands is in newworld/places/rulings.jsonl (kept-destinations). (Owner, #166, 2026-12-27, over his word of 2026-12-24.)
- "Pale harvest keep it as it is now. And I don't think shipwrecks massively need reauthoring as part of the minor places work, maybe a bit of tweaking if there are interesting things we can build about the seabed or rock formations or attached underwater caves or whatever that will make them interesting, but I do like shipwrecks so I don't want to get rid of them totally. I guess a couple could be overhauled and replaced if the author comes up with some particularly great ideas though"
- "well... Every idea everywhere needs to pass every rule right, that's just the baseline. I'm saying you should judge ideas vs just keeping a shipwreck as a shipwreck, reason through which will be better/more fun, and accept up to a couple of replacements that are particularly good (compare several options amongst several things that pass all rules)"
- A shipwreck stays a shipwreck with its record and name, made worth the dive by its seabed, a rock formation or an attached underwater cave. Up to a couple in the province are replaced, only after several ideas that each pass every rule are compared in writing with the same wreck kept and tweaked, by which is better and more fun for the player. The Pale Harvest stands as it is. Passing every rule for wonder is the floor for every place, never a reason to choose an idea by itself.

## 2026-12-24: Teel-Fen's figures of Argonians (chat)

- "For that one place that's making Argonian statues, I think they should be modelled on the actual Argonian heads and bodies that player and NPCs use" / "no it's one of the two ex-weirs"
- "It's building like a whole row of Argonian people statues or wooden models or something. I know the Argonian meshes can't go in the public repo. So can you just, I don't know, on the build machine measure what it makes against real Argonian meshes and send it feedback on adjustments to make? Just need them to end up approximately close to something plausible. Tbh it doesn't matter that much"
- Teel-Fen's cloud session models its own figures; they are measured once on the build machine against the game's Argonian and the adjustments sent to it as plain numbers. Plausible is enough. No mesh or picture of the game's goes into a repository. This is about Teel-Fen alone.

## 2026-12-24 and 2026-12-25: every place's progress on two charts; shared work reused; nothing stalls while he is away (chat; #131)

- "On one of the artifacts, add a chart tracking each place's progress to 90%: one line for each place, all on one interactive chart, tracking numbers over time. Monitor it at every tick and if any place progress is flat then figure out why. Remember to guide agents away from chasing perfection, getting everything to 90% and implemented in the game. Keep an eye on the approaches to "shared stuff" at various levels, reuse what's reusable, keep responsibility for the holistic overall project delivery, and get everything delivered as efficiently as possible. I'm going to bed and leaving you unattended, don't let anything stall in my absence"
- (#131, 2026-12-25) "The interactive chart should only be showing the first category progress to 90. Edit the interactive chart in the artifact and any rules or instructions anywhere about this bar. And give me a second interactive chart showing everywhere's progress to 100% on all the other items/categories (I.e. everything *except* the physical buildings, inside and out, and their furnishing and dressing). That needs to get to 100 for everywhere. And make the artifact more mobile friendly, I can't easily bring up the hover tooltip."
- (#131, 2026-12-25) "The 8 places that are over 90: they need no further work in terms of the built places. Get them in the game, populated, stocked, people with dialogue and routines, etc."
- (chat, 2026-12-25) "Progress lines look flat everywhere. Aren't lanes/sessions/agents updating them/giving you updated numbers regularly?" and "Update the progress charts for me asap; like you said they should be showing where everything is up to in its work not just on main"
- (chat, 2026-12-25, night) "the "everything else" chart has also been flat for basically everywhere except thorn for hours and hours. Lanes should be producing scores regularly, like every 30 minutes, on their work in progress, and those scores should be reaching those charts. Otherwise I just don't know if we're making progress or not and whether I need to intervene, and it's harder for you to properly monitor progress across all lanes side by side."
- Every agent at work on a place states each item's figure (place_progress.py set) every 30 minutes, moved or not, from its own worktree: the measured share done of the item's own count. The clerk tells a running agent that has not and sends the charts in every run; a place with no new figure in 30 minutes is marked; the charts show the work as it stands, not what has joined main.
- One published page carries two interactive charts, one line a place, over time: the built place to 90 per cent, and everything else of each place to 100, which every place has to reach (Helstrom apart, left as it is: its line is marked and not counted). Both work by a tap on a phone. The tick clerk reads both every 20 minutes, and why any line is flat is found out.
- (chat, 2026-12-25, of the work page saying three places under 90 needed no more building on his word) "I said the ones whose exteriors, interiors, furnishing and dressing are at 90 need no more work on those things. I didn't say those under 90 need no more work"
- One rule for every place: a built place whose figure is at 90 or over is left alone for building; one under 90 is worked to 90, whichever place it is, one that was over 90 before among them. No place is ever written or said to be finished on his word. A place at 90 has its people, dialogue, routines, services and stock finished and goes into the game.
- Agents who build are steered away from perfection: a built place reaches 90 per cent and is put into the game. Minor places' authoring stays under his earlier word that it must be perfect.
- What several places or lanes share is reused at every level. The lead answers for the delivery of the whole project, as efficiently as it can be done.
- While he is away nothing stalls: the lead and the agents decide, record the decision and carry on.

## 2026-12-25: every line of the tick is answered, his calls go on an issue, and the gallery is kept up (chat)

- (chat, 2026-12-25) of the lead's tick replies listing owed lines as "not done": "is there a line somewhere that suggests you are allowed to do this? Fix it. I am suspicious you really haven't been doing all of what you are supposed to do on each tick, per what I have asked previous agents to put into its definition. Check it. Figure out how you've been allowed to be so lazy like this and make it so it won't happen going forward"
- Every owed line is answered, by the clerk within its tick or by the lead in his hour when it is handed to him: assigned to an agent that was told, held by a measured dependency, or done with evidence. Each tick ends only with `tick_readings.py close`, whose output is the whole reply; there is no list of things not done.
- (chat, 2026-12-25) of a line in a reply, still waiting on him: "You are running unattended so I missed this, and you didn't post an owner call issue like you are supposed to ... What is the question and why can only I make it not you?"
- A call only he can make is posted as an owner call on its issue the hour it arises, with the question and why it is his; a call the lead can make from his rulings is made and recorded, never left waiting in a reply.
- (chat, 2026-12-25) "Nothing has been updating the 'work in progress' gallery"
- The gallery is brought up to date every 20 minutes, by the tick clerk.

## 2026-12-25: the tick split in two, and the skills review every two hours (chat)

- (chat, 2026-12-25) of the lead's proposal "Split the tick in two. A cheap Sonnet clerk runs every 20 minutes and does the mechanical part: the readings, the gallery, the chart, the pages, the commits, and closing lines whose evidence is in the files. It hands me only the lines that need judgement. I do the conversation about approach and quality once an hour, plus whenever an agent returns or the clerk flags something.": "I agree with this do it. And moving the skills review to two hourly tick. Not the other suggestions." / "The reason the tick hasn't cost very much is because you haven't been reading the reading fully!"
- Every 20 minutes a new Sonnet clerk reads the whole reading, does the mechanical part and hands the lead only the lines that need judgement, the urgent ones at once. The lead has his own tick once an hour, and acts whenever an agent returns or the clerk flags something; what it asks of a lane is whether it nears its bar (below). The skills are reviewed at the two-hourly projection tick. Two other suggestions were refused: a lower compaction size, and not messaging the lanes.

## 2026-12-25: every lane is set its bar and iterates until it meets it (chat)

- (chat, 2026-12-25) "I don't think you should have to keep sending things back to these lanes btw, just set them their bars (90% or 100% or whatever depending on the work) and tell them to iterate until they hit it. Then you can just focus on your own bigger picture responsibilities"
- Every brief states the bar (90 for a built place's buildings, rooms, furnishing and dressing; 100 for everything else, meaning all he asked delivered to his standing requirements with no known gap; or the work's own end), how it is measured, and the order to iterate, judging its own evidence with its own inspector, until the bar is met, returning only then or when truly blocked. The lead sends no work back round by round. Its hour is for the whole delivery: what nobody is on, the order of work, what lanes share, the bottleneck, his calls. It still sees that each lane has its bar and is getting nearer, breaks one that goes round, wakes or takes over one that has stopped, and reads a return once against his words.

## 2026-12-25: the tick speeds up patterns and tools; it does not judge stuck jobs (chat)

- (chat, 2026-12-25) of the clerk handing the lead a job to "judge whether it is stuck or needless": "Why do you keep thinking you need to judge stuck jobs?? Where does that come from? I REPEATEDLY tell agents it's not just about stuck jobs, it's about proactively speeding up patterns, optimising tools etc that are causing work to go *slower than it could be*"
- The tick looks for what makes work slower than it could be, by pattern and never by single stuck jobs: the speed reading (tooling/speed.py) ranks where the last six hours' processor time and waiting went (families of runs, steps several lanes each wrote for themselves, repeated rounds). Each hour the lead, or the agent that owns the tool, makes the cheaper way for each line (a faster tool, a shared method, a narrower run, a held result, a cloud session), measured on one unit, and the next hour reads whether the number fell; a line whose unit shows no waste is answered with that figure. Each lane writes what a round costs it, from its logs, in its state file. A stopped lane is still found and woken or taken over (L-lead-owns-delivery-of-every-agent).

## 2026-12-25: delivery first, what is read, and Helstrom (chat)

- (chat, 2026-12-25) ""Places whose furnishing or street dressing is still under 90 follow in the next update" no you can put these places in even if those things are under 90, then also update their furnishing/street dressing at the next update." and "I'm leaving all this with you, just decide as sensibly as possible, proactively, the sequencing of everything and what can go on cloud machines vs locally, cutting out anything we don't really need to do, etc, prioritising delivery, You know my goals, you know what I want. Let's get this stuff delivered and in the game for me to play please."
- The rule: The lead sequences the work for delivery. A full update of the play machine takes every place as it stands once everything except the built place is delivered on main, whatever its furnishing or street figure; later updates carry the furnishing and dressing.
- (chat, 2026-12-25) "consider how much actually needs to be read - do you need to go through every room for example, or just read a random sample each time (to catch things that are likely to be repeated faults, like if a shape of thing is wrong in a sampled place it's probably wrong elsewhere too)?" and "Can we get away with just skipping that processor-expensive "look process" entirely?"
- The rule (the lead's decision on his words): No stills are taken during furnishing and dressing: a room or a street is finished by its counts and the checks in code. At a place's end a seeded random sample (one room in eight and one street in eight, at least three of each) is read cold, and a fault seen there becomes a check in code run over everything.
- (chat, 2026-12-25) "Local placing run - we can share the key measurements with the cloud sessions so they can tell how to place things. That's not the same as sharing the assets. And nobody has access to my private cloud sessions anyway, they are just as private as the build machine is!" and "Surely there is a way for all of this to happen in parallel with cloud sessions?"
- The rule: Measurements of held pieces that say how to place them are not the assets and may be given to his private cloud sessions, so that placing runs in parallel there; no game or mod mesh or picture goes with them. Not yet acted on: the session's automatic permission check refused the order; it waits on his approval in the session.
- (chat, 2026-12-25) "Helstrom: I know it probably isn't as good as our other new places but I don't mind it. Leave it as it is, other than the things I specifically asked to be updated for it on the issue."
- The rule: Helstrom stays as it is. It is changed only for the items he asked for on the issue: the torchbug jars lying on their sides, an arm to the Xanmeer on its signs and more signposts, main quest 6, and the local map trial.
## 2026-12-25: "furnish and dress [place]" is one order, learned once (chat)

- (chat, 2026-12-25) "all of this furnishing work has been quite painful, I will expect us to be getting good reusable code and skills and lessons learned out of it so it will be much faster and better for the next place we build, without me having to remind anyone about any of it (like we should just be able to say "furnish and dress [place]" and it just do it much faster and better than today's work - like today involved a lot of fixing and correcting and gradually learning how to do it will, so next time we shouldnt have to repeat that process, it's learned already, so it should be good much faster without me having to remember how or why. Make it so"
- Furnishing and dressing a place is one resumable command, `python -m tools.places furnish <place>`, and one recipe (place-interiors, place-grounds) that a new agent follows from those four words alone. The rulings of 23 to 25 December on furnishing stand inside it: authored per room by its builder, placed by code the kit's way, Skyrim's amounts and kinds at the first placing.
- A lesson learned while furnishing goes the same day into the command as a refusal with its test, or into the step of the recipe that owns it. None is left in a state file, a scratch script or an agent's memory.

## 2026-12-26: four calls answered (#131, comment 8088572104)

- "Ysan delete.": the three old Ysan work folders (ysan, ysan-land, ysan-land2) are deleted with their uncommitted copies of Thorn's id files; the copies were discarded the same hour, the folders go once main is proven to hold their commits. One-off.
- "Add the reminder.": the end-of-turn reminder (`tooling/tick_readings.py --hook` as the Stop hook of `.claude/settings.json`) is approved.
- "Highwater push.": Highwater's kit session may push its finished models to `export/highwater`, now and after later fixes; his words were passed to it.
- "Yes I will change the type. Post here when you're ready for me to, with step by step instructions": the build machine goes from m7i-flex.xlarge to m7i.xlarge by his hand; the lead posts the steps on #131 when the work is saved and the machine can be stopped.

## 2026-12-26: this session's close (chat)

"Built places: everywhere is 89+ now, the \"everything else\" chart is basically just waiting on everything getting on the play machine. Have the sessions polish off the last little bits then get everything on the play machine, check it's working and loading and game starts etc, give me the machine swap instructions on GitHub, then shut yourself down. Don't do any agents walks in-game this session, I'll do this round of walks myself so give me a clear easy checklist."

- The agents finish the last short items; then one update of the play machine with everything; the lead checks the update worked, the game loads and starts; the machine-type steps go on issue 131; the lead stops itself.
- No agent walks the game this session. He walks this round himself, from one clear, easy checklist the lead writes for him.

## 2026-12-26: the planner session runs Opus 5.6 at medium effort (chat)

"Change the planner session default agent to opus 5.6 medium". Done the same hour: the user settings' model, `tooling/next_session.sh` and `infra/build-vm/resume.sh` start the planner session on `claude-opus-5-6` at medium effort, compacting at 400k.

## 2026-12-26: outdoor cost is worked beside the update, and built light first time (chat)

"Can any of the owed triangle/performance/textures/draw calls work happen in parallel? Just thinking there's no point getting everything in the game if it's just going to have terrible framerates. And I thought we'd solved this already anyway by figuring out how to do it on one city such that we can then rapidly replicate for others? And create the high performance version first time going forward so you don't have to build them cut". The work runs now, beside the world run: one method in the shared code, applied to every built place, and the lane check fails a place over Skyrim's heaviest view on triangles and textures as it does on draws.


## 2026-12-26: the ground under a place never moves; known possible faults go in his walk checklist (chat)

"The ground should not have moved under Helstrom. Fix that. It should be as it was. If that ends up not being possible then you will have to deal with the result (I.e. do the required moves and leave Helstrom in a playable state). But really the Helstrom ground should just be put back to what it was as it should never have changed. And it sounds like it's a general pattern to resolve anyway. I can't imagine which of the tasks I set you would result in the ground changing under all these places, and authored local ground changes were always supposed to be local patches, the full world ground was supposed to be frozen." Helstrom's ground is put back as it was; only where that proves impossible are its things moved to leave it playable. The same for every place: the province's ground is frozen and each authored change of it is a local patch. A world run is measured against the file before it, place by place, before its file is used.

"If there are potentially known issues like those tests that suggest there are hovering trees, include them in my walk checklist." Every fault a check suggests and nobody has looked into goes into his walk checklist with where to look.


## 2026-12-26: the update builds no stale copy; a place fault is cured the way our other places do it (chat)

On the update's build reading its own old copy of places' ground and reporting that the world had moved: "We cannot be having that sort of mistake in future." The update's build reads one ground per place, the world file's, and never levels or rewrites a place.

On a brief that had an agent measure how Skyrim's towns give street cells their location, to cure Thorn's doors: "don't do this, find how we have done it elsewhere, e.g Helstrom." Where another place of ours already does the thing right, the cure copies that place; Skyrim is measured only where we have no working case of our own.

## 2026-12-26: unattended means decide; the road cuts near places are approved by the lead for him (chat)

On the call put to him (approve the ground cut under roads near 15 places, or put it back): "Argh stop putting questions to me, you are running unattended, decide for me. Whatever will result in least hassle/work to leave us in a state that all important checks pass and the game does what I want". Decided A: the road cuts stay (the roads lie on the ground; the other choice brings back 110 buried or hanging road stones and 261 badly seated); the few things left on moved ground beside a road are set back on it. The rows of `newworld/sources/ground_ordered.jsonl` were written by the lead on these words.


## 2026-12-26: what is built stays built, and a change is an edit (chat)

"What I want is that stuff that's been built stays built and if I want it edited then it is edited. That's it. It's not complicated."

"I mean, do we need any rerun or rebuild stages at all ever??? In my mind, we are just building a world and building places in it, and when we need to make edits to that world we make them? So surely we don't need any of this keying or remaking or anything anyway? I get it for some things like tests, checking that edits we make don't break anything, but we don't need to do rebuilding or remaking things surely?"

"LOD - presumably some of this can be the same shape too, like we just edit the files or distant models that need to be edited?"

The rule covers the world's layers, places, furnishing and dressing, walking meshes, collision, street blocks, the taking in of a kit, faces and the far landscape. Nothing of them is made again from its inputs, whatever code, rule, table or record has changed. An edit is made because someone asks for it; it names what it changes, makes only that with what follows from it there, and leaves everything else as it is to the byte (`tools/newworld/edit.sh` for the world, `python -m tools.places built edit` for a place). A check in code fails anything built that changed without an edit. What still runs over what stands: writing the game files out from what is stored, the tables and pages made from them, and the checks.

Of the checks (2026-12-19): "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible, so the only bits ever rerun are those that genuinely need to be, relating to specific bits that have changed." And: "Whenever an agent claims it will need a full recheck or full rebuild of anything, challenge them on it. Set this as a persistent rule for planner sessions for now and for future planners too." A claim that something built must be made again is refused; a claim that something must be checked whole is asked for its measurement.


## 2026-12-26: triangle cutting stops until his walk (chat)

"Ok so stop trying to cut triangles for now though and let's see how it is in my walk." No more triangles are cut from Gideon, Thorn or Tsonac until he has read the frame rate on his walk; the cuts made and not landed stay on the branch `outdoor-cost-rows`, to be taken up or dropped by his readings. The budget at a kit's making stays.


## 2026-12-26: no requirement of a daytime insect or bird near an arrival spot or a way in (chat)

"8 arrival spots have no daytime insect nearby (Fort Thornmoth, Nenria, Ysan and the wreck)." Get rid of this requirement. Clarified the same evening: "No no I am fine with there being daytime swarms and birds and everything, and in fact I do want them, what I meant was I don't want a whole place to fail just because it doesn't have them. I meant get rid of the test." So the small life is still laid, by the tool and the skills' steps as before; only the test that fails a place or the world for lacking it is gone.


## 2026-12-26: the test of the mods' AI-clause evidence is removed (chat)

"A test on the mods' AI-use evidence: not looked into; it is in the handover." Get rid of this test too The test that failed main where a mod's entry lacked evidence on its AI clause (`test_dependencies_have_ai_clause_evidence`) is deleted. The evidence already recorded and the tool that reads it stay.


## 2026-12-26: insects and birds are a design choice of each place, made while it is built (chat)

"Fort Thornmoth, Nenria, the wreck and Ysan have not been given insects at the eight spots" we shouldn't have insects literally everywhere. It should be a design choice made during the build. Obviously an underwater shipwreck shouldn't have bees for example. Small life is laid where the place's builder chooses it for that place, never everywhere by rule and never to fill a spot a check once listed. The eight spots at Fort Thornmoth, Nenria, Ysan and the wreck of the Pale Harvest are given none on that account; each place's builder decides, the wreck under water getting no bees.

## 2026-12-27: a page is updated only when what he sees on it has changed (chat)

"If it didn't need to be updated then it shouldn't have been, and our process shouldn't make us update pages unless they actually need updating". The Atlas and the story explorer are republished when something he would read or see on them has changed, and only then. A change to a note of ours that names a script counts for nothing, and a build equal to the published page is not sent.

## 2026-12-27: how each people builds, and the main quest's places reauthored as a proposal (#166)

"Do we have the per culture identity properly recorded and pointed to in the repo? (With within-region variety still for different types of places obviously). ... I liked the sound of pretty much all the things in the architectural vocabulary section. ... And check all our places against it - are they the correct architectural identity for what the place is, its history (e.g. ayleid Vs kothringi vs xanmeer-era Argonian Vs whatever else), its people and culture (if it has them), and its region. / On kothringi, the only description I've seen in our project for kothringi architecture is something like "round stone houses" which is very boring and narrow. Make this better. ... Must be lore grounded or at least not lore-breaking. / Floating reed towns/villages - I liked this." How each people builds, the living and the gone, is one table (newworld/sources/styles/identities.json), shown in the Atlas; a place fits its builder's row, then who lives there, its region and its kind, with variety inside each. Kothringi building is far more than round stone houses. Floating reed settlements are wanted.

"One to overrule: previously I said don't change places that the main quest touches. I've changed my mind. Reauthor them too, just make them still provide what the quests need and achieve our goals about good level/dungeon/quest design etc in providing it. Give me something to compare the main quest touching places authoring side by side before and after so I can decide what I like to keep. / Don't update the story explorer and quest records yet (if they are affected), I want to know what the proposed reauthoring is first and edit/approve it before you then do all the downstream impacts" A place that the main quest goes to may be reauthored, and still gives the quests all they need of it. It is written first as a proposal beside the place as it stands; its record, the quests and the story explorer change only after he has approved that place. A place already built stands. The most major places of each major faction that the main quest does not use are not reauthored, chosen by common sense; its lesser places may be. Ysan stays the stone giant.

## 2026-12-27: things that move (#131)

"With reauthored places, I saw you had a rule against things that move unless they moved in the base game. How confident are you that you could make things that move? E.g. water wheels, hydraulics, moving platforms, drifting floating houseboats, anything else. If you think you could then I am fine with having some moving things authored, especially for "dungeon" type places and Delves and whatever where it will make them more interesting and we can use them for creating puzzles and things. Could also be used to make various places more interesting as well. Used kind of sparingly though, and I'm guessing we'd want them as flexible kits that could be combined in various ways. Don't need to build the kits yet, this is just about authoring. We can build as we need them." The current rule is at the end of this section.

He added in chat the same day: "Things that move: are you *sure* you can't make anything that moves with the player standing on it? This feels wrong to me. I've seen mods for sailable boats for example. And surely there is some way to do moving platforms and things? You know like in a Zelda dungeon or something" He was right: sailing mods carry a walking player on a moving deck with a plugin of their own. Moving floors, lifts, rafts and boats on a set route may be written, and need our own plugin before they are built.

Later the same day, in chat: "I don't think we should just randomly throw in moving stuff without properly planning it out. I would think that we would want to have moving things where they (a) form part of the identity of a place - like part of what makes it an interesting unique place - e.g. possibly the stuff about the basket, cage and bell might be in this category, there may be other opportunities for this elsewhere too? - at a high level I guess we can author this now, (B) are part of the level design of a place - in which case they shouldn't be fully authored now, they should be authored and integrated properly at the point of building the place, following good level design guides, or (c) are used for enabling traps and puzzles (including the ancient Argonian hydraulics stuff) - in which case the high level authoring could describe that the place has these sorts of things in it but we shouldn't author the specifics until we're actually building the place and properly designing it in detail. ... We're doing the high level design now so should keep everything at the appropriate level. I don't want to randomly throw in some promises that just "sound cool" now out of context as random things." On 2026-12-28, in chat, of the list made from it: "The final thing is the remaining moving pieces stuff. Almost everything in the "Part of what the place is" section feels completely pointless (apart from the ones I've clicked keep on already). Just decorative cosmetic stuff about chimes and flapping things and one completely pointless giant bow to fire. A little bit of that is fine but primarily if we're going to the effort to make moving things then they should be things that the player can *use* and have a *point* to them. When I said "Part of what the place is" I was imagining things like, let's say you had a city over multiple levels in an old mine shaft, you could imagine that to get around it you need to travel in mining lifts, up and down baskets on vine rope pulleys, that sort of thing. That's just one example but shows a bit what I mean, and that would be at the lower end of the spectrum in terms of having a point to it (lower end because in theory you could just have like ladders and ramps instead of lifts). I am sure you can come up with things with more purpose to them for the player. Some of them could even be local quest and story hooks, like some Argonian hydraulic system that you need to use to access a key depth or height (which in turn needs to have a point to it) and that is broken and you do a quest to fix it and then use it. Could be some of this sort of thing in one or two of the main quests that we're working on (the ones that touch Eurydike and vicrium maybe)." The rule now: A thing that moves is one the player uses, and using it has a point: it is how he gets about a place of many levels, or it opens a depth, a height or a way worth reaching, and it may be broken and mended in a quest. A little that moves only for show is fine; most is for use. While a place is only a record: movement that is part of what the place is, used by the player, is written in one high-level sentence; machinery for traps and puzzles is said to be there and no more; movement that belongs to the layout is not written. The specifics are designed when the place is built. Only kinds the game can do (docs/research/skyrim/moving-things.md); a floor that carries the player needs our own plugin first. Each rests on cited lore and on what the local people would build and do, of every people and not Argonians alone; the cranes and stone places that stand stay. (His words: "e moving things design stuff all must be lore-grounded and local-culture grounded and all the rest of it just like our other rulings and principles and goals for place (re)authoring." and "find all lore that may be relevant, not just this. There are probably lots of other lore things we could ground in/extrapolate from. Be comprehensive.")

And on the list made from it: "remember it's not just argonians in the province. And we already have several stone places (like the stone sleepers of tsonac) and cranes in several places and I want to keep them. I didn't just want you to slim down the 17, I also wanted you to look across everywhere and decide on other opportunities too." The silence of the lore on machines bars nothing: every people counts, what stands stays, and all 260 places were read for what could move.

## 2026-12-27: the display driver on the play machine (#131)

Asked whether the next update may install the free Virtual Display Driver 25.7.23, which makes Windows there trust its publisher, SignPath Foundation, so that the game fills the unfolded screen: "Yes to the driver". It is taken off again if it does not give the right size.

## 2026-12-27: Aunike Crown and the inland Kothringi (#166)

"Make it just being that the cavern is a special burial place, no need for the "no stones for cairns" thing. And yeah if we can make the basket still usable then cool we can do that. We'll figure that out when we get to building it. Have you checked the other inland kothringi places for incongruous sailor references or hooks?" The rule: Aunike Crown's cavern is simply a special burial place of the ridge; no reason about loose stone or cairns. The basket is still usable if we can make it so, settled when the place is built. A Kothringi place's reason or image uses sailors, ships or rigging only where the place itself is on water that boats use or its own story is about boats; elsewhere it rests on their other crafts (metal rope, bells, stone, beads).

## 2026-12-27: the far landscape is made before his walk (chat)

"It's not this - the map has never shown the trees and buildings it should - and we've made LOD loads of times. And while we're on it, please make the LOD in this session too so I have the correct version in when I do my walk. This should include the fix for the distant mangrove having no leaves" And before it: "If trees, buildings or roads are missing, after diagnosing why, fix it." The rule: The far landscape is made now, in this session, before his walk, with the world map's trees, buildings and roads and the leafy distant mangroves right in it, each proven on the small world first. It is then used as made, and later changes to the world or a place are edits of it.

## 2026-12-27: the Kothringi capital is a delve (chat)

"But the capital I wanted as a late game dungeon delve type place, with some overworld and with a load door into the underground, with the bulk of the city being built into enormous underground caverns." The rule: Orestheia, the Kothringi capital, is a late-game delve: a small part of it stands in the open, a load door leads underground, and most of the city is built in enormous caverns. The Kothringi as a people are not told as sailors: the table of how each people builds covers their inland styles, by the ground they stand on.

## 2026-12-27: notes on the reauthoring review page (#166)

- ""on the only firm ground for miles" is an annoying AI writing pattern. Ban this sort of thing. "The only x for y" basically, or "the last x before y", or things like that. It's overused and almost always wrong anyway as you always seem to write it without actually checking if it's true." The rule: No text says 'the only X for Y', 'the last X before Y', 'no other X' or the like. Say where the thing is and what is round it (lint B79).
- ""stopped in a day" is one of our banned constructions. I don't think the writing and text rules have been applied properly at all throughout this artifact." The rule: 'Stopped in a day' and its like are banned (lint B80), and a proposal shown to him has had every writing rule applied to all of its text before he sees it.
- "Economy here and everywhere else needs to be more interesting, there is a lot of boring stuff about tolls and fish and chimes and whatever. "More interesting" means more relevant for things the player would actually use, and more varied between places across the province, whilst still being lore consistent. / "Chimes, light metal rope and boats" seems to basically be the economy of every single inhabited kothringi place. This will be very boring. Vary it, and make the economy closer to things the player could actually use, everywhere. / Yeah when I said review the economy thing for everywhere I meant *everywhere* across the whole province." The rule: Every place's economy is built on things a player would use, differs from the other places' across the province and rests on the lore. Tolls, plain fish and chimes are never what a place lives by.
- "Our crocodiles are based on slaughter fish and cannot sit on land/roofs, only in water." The rule: Crocodiles are only ever placed or described in water, never on land, roofs, banks or platforms.
- "I deleted this as I don't think it is true: "The mound people do not let strangers on their bank". Check all these other reauthored places in the review for factual correctness of claims and edit any that are not backed up." The rule: Every claim in a place's text about a people, a custom, a creature or the wider world is backed by the lore or the records before he sees it, or it is taken out.
- "Also just get rid of the "what is happening" section everywhere, they are all bad. We will properly author local stories and quests later." (owner, chat, 2026-12-28) The rule: A place's text has no section on what is happening there: no invented local quarrel, loss or mystery. Local stories and quests are authored properly later, as quests.
- **The dead are a key theme** (owner, chat, 2026-12-30): "The walking dead: they're rare" no I changed my mind they don't have to be, the dead are a key theme of Argonia identity and lore. The rule: The dead (undead, ghosts, the former people of a place) don't have to be rare: they are a key theme of Argonia's identity and lore, and are used wherever they suit a place, each with its cause and its own people's body, never a draugr. Places already changed on the issue 166 page keep their records until something about them is changed for its own sake.
- "Take new but also needs to be nuanced with Gideon and Blackrose's architecture - they need to be distinct from each other but with some noticeable shared visual language/architecture as they all have imperial history. So the imperial bits should read similarly, while their other bits should be different and they should have different silhouettes and identities overall. / Soulrest needs to *feel* like an old capital. / Does the lore actually support Xanmeer here?" (owner, #166 review page, 2026-12-28) The rule: Gideon, Blackrose and Soulrest share one Imperial look (stone, plaster, tile, arches) in their Imperial parts. Their other parts, silhouettes and identities differ. Soulrest feels like an old capital.

## 2026-12-28: puzzles and long dungeons (chat, and again on 2026-12-29)

"I also want most of our dungeon and delve type places, including in the main quest, to have puzzles and physics traps and similar in them. Like Zelda BOTW or TOTK kind of thing but appropriate for our game and world. For now you can put them in the "The place is said to have it and nothing more. The traps and puzzles are designed with the rest of the place" category, but should give some thought to the province-level design appropriate thinking - how we vary the styles across the province, tie them to cultures and history etc, and what that means for our records and place descriptions. The main quest treasure hunt quests that go to dungeon type places must all have interesting puzzles in them, and all the dungeons must be long and complex, multiroom, multilevel, drawing on dark souls 1 level design principles and tutorials for Skyrim modders on how to make good dungeons (research both of those things and start/add to a dossier/guide/tutorial for us on dungeon design - merge with anything we already have - make it easy for future agents to find)"

On 2026-12-29, in chat: "I want you to research and design for us a proper, instructive, detailed guide on how to design dungeons, including puzzles as part of the holistic overall design, based on guides that you can find online about how to create Zelda-style dungeons and on Dark Souls 1 style level design / much harder than the Zelda ones, because this isn't a kid's game / Don't reauthor all the places yet. I want to see what you pull together for the guide that agents will use first / after I've iterated that with you and signed it off, we'll apply it to some of the main quest places"

Later the same day, in chat: "Oh yeah, also Skyrim's puzzles are famously rubbish, so don't base any of ours on those particularly closely. I'm thinking especially of the rotating pillar puzzles, for example. I don't know what people think about overall level and dungeon design in Skyrim, but I suspect that Zelda and Dark Souls will be more highly praised for this in general, overall."

On an enemy that can't be beaten at first (chat, 2026-12-29, "for now"): to "Can a dungeon have an enemy that you can't beat the first time you meet it? I'd allow that once in the main quest, and elsewhere only where you can see it and avoid it.": "yes".

On how long dungeons are (chat, 2026-12-29, replacing his answer of an hour earlier): "Also, I've changed my mind. Low danger band shouldn't always mean short. High danger band should always mean long. And light danger band 3 and 4 should usually be long. But even the lower ones should have a mix of short and long, if that makes sense. Otherwise, early in the game, the ones you always do is going to be kind of boring, right? So you should have long ones throughout, basically, but some minor places can also be shorter."

On puzzles that have to be solved (chat, 2026-12-29): "Ways past 'nobody gets stuck for good in the main quest' please please stop doing this. I am telling you, like I did before, that we CAN make puzzles essential. Sure, we shouldn't make it so that a player can get _completely_ stuck, e.g. stuck in a room with a key-only door to get out and no way to get to the key. But we can and very often should make it so that the only way to progress is to solve a puzzle. Why do you keep resisting this?"

And: "Ok and fix the old rule! I literally asked you to do this in the first prompt in this session. I said the default should usually be that the puzzle is essential."

His feedback on the review page's puzzles (chat, 2026-12-29):

> "There is always another way past, so a puzzle can't stop anyone from finishing the main quest." Why did you think it should be like this, where did that principle or rule come from? I need to know where so we can edit it. This is a terrible principle, it will make most puzzles pointless. The allowed shapes should be: 1) the puzzle is essential and there's no way round (default, preferred, solving the puzzle is the task). 2) the puzzle route is an intentionally authored alternative "way round" the "main" route - e.g. to avoid a hard fight (rare, occasional; alternative route must be secret and hidden, so it's like an Easter egg if you find it, not signposted towards, and its puzzles must  be hard. Gives the player a choice of fight or puzzle).
> "and solving them tells you something about what you came for" fine if they do but the main point of these puzzles is that solving them is necessary to complete the dungeon/level/quest. I said I want them to be a bit like on Zelda BOTW and TOTK, and that's exactly how they function there (necessary to complete a shrine or a dungeon) so how did you decide the opposite? Genuinely need to know so we can change any rulings or research findings or principles affecting this.
> "The puzzles are made of what the people who built the place left behind" I agree with this principle in general, although we can also have traps and puzzles made by the people who currently live there too of course (e.g. traps set by inhabitants of hostile places to keep out intruders; things in friendly places that are "puzzle shaped" even if not explicitly described as puzzles - e.g. local quests that have you fixing a mechanism to restore functionality to a lift that enables you to access a new area (which in turn has some purpose to why the player would want to go there), etc). The problem is you immediately broke the principle. The risen lotus place wasn't built by anyone who would have left traps or puzzles behind. It makes no sense at all for there to be traps or puzzles at that place, and it's not a dungeon.

On 2026-12-30, in chat, his full brief for the guide written again from nothing, and what he added through the day ("Listen to me, dying and reloading is fine, I want it, the entire dark souls franchise is built on it"), stand word for word in [owner-brief](research/dungeon-design/v2/owner-brief.md).

The rule: Solving a dungeon's puzzles is necessary to complete the dungeon, level or quest, as in Breath of the Wild's and Tears of the Kingdom's shrines: that is what they are for, and it is a bonus and never the point if solving one also tells the player something about what they came for. Two shapes are allowed. (1) The puzzle is essential and there is no way round: the default and preferred, in the main quest too. (2) Rarely, a puzzle is a secret other way beside a main way that is something else, such as a hard fight: hidden like an Easter egg, never signposted, and hard. No other way round or past a puzzle is designed, proposed or added; the only thing never allowed is a player who is trapped, with no way out and no way to reach what opens it. A puzzle or trap is there only if somebody had a reason to make it: the people who built the place, or those who live in it now (traps against intruders; in friendly places puzzle-shaped local quests, such as mending a lift that leads somewhere worth going). A place where nobody would have, such as Risen Lotus, has none and is not a dungeon. Most dungeon and delve places, the main quest's among them, have puzzles, physics traps and the like, much harder than Zelda's and never one task done five times. Puzzle is meant widely: the whole dungeon, each fight and each enemy's place is a problem learnt by failing at it, as in Dark Souls 1. The design is taken from Zelda, Dark Souls 1 and puzzle designers; Skyrim's own puzzles are never the model, its rotating pillars above all. Every build solves the same puzzle; what a puzzle needs (a spell, a key) can be got by each build in its own way, and a door that is not a puzzle may have several answers. Nothing is levelled against the player. Styles vary across the province by culture and history. Main quest dungeons are long, with many rooms on several levels. Long dungeons run right through the game: the highest danger band is always long, bands 3 and 4 usually long, and the lower bands a mix of short and long, so that the early game is not boring; some minor places can be short, with good variety across the province. An enemy that can't be beaten at the first meeting is allowed once in the main quest, and elsewhere where the player can get away from it. There are five kinds of dungeon, each designed in its own way: plain places in the manner of Skyrim and Morrowind, with no puzzles, almost never one or two rooms (wrecks apart), always with an interesting design; small puzzle dungeons, loosely like Breath of the Wild's shrines and harder, on one or two mechanics that grow harder; Dark Souls levels, long and authored step by step; major dungeons, Zelda's temples blended with Dark Souls, with keys, a found item or ability, minibosses and a boss; and stealth dungeons, areas of guards, light and noise that a sequence of timed moves gets through unseen, where a fighter can also fight everyone. Dying and reloading is wanted in every kind, without qualification. Traps are Skyrim's and harder to spot; an ambush is most often somebody round a corner or in a niche. Danger follows the danger band, and a new character should find the most dangerous places impossible. Healing has no rules of its own: potions, beds, an earlier save. Every boss room is made to the size of its boss. Boss people are hard, high-level people with good gear or spells, on the combat we have; all of Dark Souls 1's bosses are models except the Bed of Chaos. Communion powers for dungeons are offered in the guide as an option: learnt, on the shout button, never once a day, useful in the dungeon and in the world. Mines have ore, and every material any gear needs has a source in the province, shared out by region as the lore supports. While a place is only a record it is said to have puzzles and no more. All are designed by docs/design/dungeon-design.md, which the owner signs off before any place is reauthored by it.

## 2026-12-28: the review of the reauthored places (#166)

"I have finished my review of the reauthored places artifact, with my rulings on everything in the first section" and "I am happy with all your proposals on the undead." The rule: His choice, note and edits on each place of the review page are what is applied to its record. The cut of the undead on that page was applied to those records on 2026-12-28; the dead need not be rare from 2026-12-30.

## 2026-12-28: services and finds match what a place lives on (chat)

"Also just thought, in the place records and data (is our database getting updated as it should be?) the sections on services (and any other relevant ones - "what it gives the player"/what the player finds there? Local goods and loot?) need to match up with the new "what it lives on" sections that have all been reauthored around things that are actually useful for the player" The rule: A place's services, sellers, trainers, what it gives the player, local goods and loot match what it lives on, so that what its economy line says a player can buy, learn or have made is really there; the database is rebuilt from the records with every change to them.

## 2026-12-28: every built place is on the world map (chat)

"On the map, I will want *all* built places on it, now (I.e. those already built) and going forward (when we add/build new places), not just Helstrom" The rule: Every built place is on the world map with its own buildings, walls and great trees, in their own shapes, those built already and each new one: a place put on the play machine gets its far view and map form in the same update, and a check fails for a built place whose buildings the map does not draw.
## 2026-12-27: the trees on the world map (chat)

"I don't like the cross shaped trees" The rule: a leafy tree on the world map reads as a tree from the map's own camera, at both zooms, never as crossed cards. It wears a crown made from its own model and leaves at level 16 (`tools/newworld/world/maptrees.py`), and the far landscape's check fails on one that wears crossed cards.

## 2026-12-29: climbing in the design of places (chat)

"And yeah, I want climbing in our game well fostered. We have free climb, so it's important for the guide to bear that in mind and to use it sometimes as well, deliberately, as part of the place design. ... don't overdo this, don't use it for everything. Just saying is another thing in the toolbox"

On running out of stamina: "I'm thinking more like how much stamina you have may affect how far you can climb, right? Like it does in Breath of the Wild." and "Yes I like that as how climbing should work. There is already a handover file for the next big session agent to work from, so add that climbing change into there, and yes, design on the assumption that we will implement it that way."

The rule: Climbing is fostered: every dungeon is designed knowing the player can climb its fixed walls, and some, never all, use a climb on purpose as part of the place, a puzzle or a challenge. Stamina decides how far a player can climb, as in Breath of the Wild: at nothing they fall, and none comes back until they stand on something (our own version of FreeClimb, docs/phases/next-big-session.md). Places are designed on the assumption that it is done. A wall's height is fixed for everyone.

## 2026-12-29: how far we copy Skyrim, and adding to the engine (chat)

"One of our standing rules says to find out how Bethesda did a thing and do the same" yeah change that rule to make it more nuanced, and cite dungeons as exceptions. And yeah, it's good to be aware of what the Skyrim engine can do, but also to think about what we can do to extend it or edit it or add on to it. Like, I'm sure lots of mods have added things into Skyrim that the original engine didn't do, so we should think about that in terms of our restrictions too.

The rule: Skyrim's way is measured and copied where Skyrim did the thing well. Dungeon and puzzle design is the named exception: the design comes from Zelda, Dark Souls 1 and puzzle designers. What the engine cannot do is called impossible only after looking at what a mod, our records and scripts, or our own plugin could add, and nothing rests on such an addition until it has been tried.
## 2026-12-30: a kit for every people (#168)

- "Using our established kit development approach and loops (see the codex city builder repo), fully develop a kit for building *and* furnishing & dressing (including loose items to pick up) every architectural identity that we don't yet have a kit for. / remember you are aiming to develop flexible, reusable, combinable kits so that we can have a manageable number of pieces that can be flexibly combined to create a very large number of outputs / None of this will reach the game now, it is a separate side lane (set of lanes) developing kits that will then reach the game later." The rule: Every architectural identity gets a kit for building, furnishing and dressing before its places are built. Its builder reads every place that needs it in full, writes the requirements, and builds the smallest number of complete buildings and scenes that cover the large majority of the pieces, never a whole place from the Atlas. Nothing of it goes into the game until its places are built.

- "you must give those cloud session agents access to the specific measurements for our owned skyrim assets and mod assets - do not give them access to the models themselves, but they must have access to the measurements so they can factor them into furnishing, dressing and loose item placement" The rule: Every cloud session that builds, furnishes or dresses has the measurements of the Skyrim and mod pieces we hold (kits/core/furnish/measures.jsonl and held.json in the kit repository), and never the models.

- "Create an artifact for me to view and explore the kits by identity and feed back on them (specifics and in general per kit). I don't want to go into the level of reviewing every individual piece, what I want is to see examples of complete buildings and scenes ... with matched linked interiors and exteriors that I can see images of from various angles (with correct lighting as designed) and walk around in a 3D explorer with WASD and feed back on." The rule: He reviews kits on one page, by identity: a chosen few complete buildings and scenes with their insides joined to their outsides, pictures from several angles in the light they are designed for, a 3D explorer walked with WASD, and notes on each scene and on each kit as a whole. Never a list of single pieces.

## 2026-12-30: Codex, the build machine and Fal for the kits (chat)

- "Also I have a chatgpt subscription and want to make use of the allowance there through codex. Let's put two of the kit work lanes on there. You can still orchestrate and communicate with it through GitHub. Post on my issue with exact prompts for me to copy to kick off those lanes (and if you are moving onto them from current Claude code lanes then do whatever you need to do on the Claude side too) / Codex doesn't need fal as it can create images directly." The rule: Two kit lanes (Velothi and Ayleid) are built in Codex on the owner's ChatGPT allowance. He starts them from exact prompts posted on his issue; the lead directs them through GitHub, ends the Claude sessions they replace, and they make their own study pictures without Fal.

- "And on your question, do B" The rule: The build machine stays on until the last kit session of #168 ends, by a watch job that ends with them; the idle alarm is left as it is.

- "And I have topped up Fal so the agents can generate studies. / Fal - no - they are allowed to make them directly, no point coming through you as a bottleneck, and set no arbitrary number cap on studies, that's dumb. I already ruled before about how to do this, up to ones study per room and scene etc plus the key views of all relevant areas. / Each lane doing its own generated studies is a critical part of each agent's loop in terms of ensuring we get to the level of detail and visual quality required. See my ruling on this. Make it happen" The rule: Kit builders make their own studies, directly, with the Fal tools of their own session (Codex with its own picture maker), never through the lead. No number cap: the fewest key views that cover every relevant area, then up to one study for each room and each outdoor scene. A lead who starts a cloud session attaches the Fal connector to it. A single study is still tried at most three times and then dropped. Studies are the critical part of each builder's loop: every scene and room is made from its own study, its render set beside it, cut in tiles and cured until it is the study's equal (kit repository: docs/identities/README.md, tools/studied.py).

- "Parts of Gideon's kit can be reused for other imperial style buildings in the same region. / Thorn kit similarly parts of it should be reused for other places that are authored to share an architectural style with it (or with parts of it) for consistency. The actual buildings should be different, everywhere should be unique, but can reuse things from the kit and combine in new ways if that makes sense. All kits should be flexible like this." The rule: Every kit is flexible and lends its parts: Gideon's to Imperial building in its region, Thorn's to places authored to share its style or a part of it, and so for all. The buildings differ everywhere; parts are combined in new ways, never a building or a layout copied.

- "Agreed on building out the Xanmeer kit. Decide on an appropriate split between kits for tsonac-style towns and cities vs wilder Xanmeer places and proceed as you see fit. / Why was tsonac's code not merged? If it exists, can we merge it?" The rule: The Xanmeer family is built out as a town kit (xanmeer-stone: Tsonac's kit and what other lived-in stone towns need), a ruin kit (xanmeer-ruin) and its swum part (drowned-xanmeer), on shared stone, tiers, stairs and bands. Tsonac's code is on the kit repository's main; finished kit work is merged there by the lead when its session ends.

- "Huh interesting, I'm getting more $ usage per % of weekly allowance than usual, I think there's a promotion on. In that case you actually have $1,300 left from now. / Don't have cost limits per session, do what I told you to do, monitor the spend yourself as you go and then wrap the work up when we're almost at the budget limit." The rule: The kit work of #168 has 1,300 dollars at list price of Claude usage from 13:35 UTC on 30 December 2026 (in place of the 800 whole; about 137 was spent before). Near it every session wraps up cleanly, with one handover document. No session has a limit of its own: the lead watches the whole and has all wrap up when it is almost spent.

## 2026-12-30: matters of taste are never forced to one shape (chat)

- "past the hiding place, they come out behind you" doesn't always have to be this. For taste/preference things in general I want you to avoid forcing agents to always use exactly the same specific implementation every time for any one specific thing. Where an enemy comes out at you from (behind you, from the side, up from the floor, down from the ceiling, firing a ranged weapon or spell from somewhere, etc) is a case by case design choice not something that should be forced to the same shape every time. Same problem with your variety line "one alone, then two from different sides, then one you're meant to see so that you miss the other." Will not give variety it will give the same sequence in every dungeon that has ambush enemies.

The rule: In every guide, skill and brief, a matter of taste is left to the designer case by case: it gives the questions to decide and a wide range of examples said to be examples, never one implementation, a sequence or a set to complete, and variety is got by comparing with what is already made, never by prescribing an order. What is fixed is only the owner's own rules, measured facts and the checks. Where an enemy in ambush comes from (behind, the side, the floor, the ceiling, a ranged weapon or spell from somewhere) is such a choice.

## 2026-12-30: the player dies a lot, and the design pushes towards it (chat)

- "Could the player have known, and should there be an ambush at all?" This question sounds like it will push agents to make ambushes too obvious and also to cut down on having them in the first place. Take it out. Remember, for the whole guide, like dark souls it SHOULD be designed based on the assumption that you will die a LOT, go back to your last (or an even earlier) rest/save and repeat sections, learning as you go. Do we have a rule somewhere advising against that in some way? You seem to be very reluctant about it. Find the rule and change it. Explicitly make it so our project pushes towards that kind of shape not away from it

- All dungeons deadliness (I.e. how easily it kills you) must be logically linked to their danger band. Puzzles cna and should always be fun and difficult. Deadliness should increase with danger band. / 40 deaths in a major dungeon is a bit extreme. Let's say 20. But these are very rough anyway as it will be impossible for you to create a test for this that is at all worthwhile so do not try

The rule: Everything dangerous in the game, dungeons above all, is designed on the assumption that the player dies a lot, goes back to the last save or bed or an earlier one, plays the stretch again and learns. How easily a place kills follows its danger band and rises with it; within the band the harder version is taken over the gentler. Puzzles are fun and difficult in every band. No ambush, enemy or place owes the player a sign beforehand (a trap can be spotted, very hardly: G-traps-hard-to-spot); ambushes are plentiful and not given away; no safe practice rooms; nothing is softened or left out because somebody might die. After a death the player can tell what killed them and can beat it now that they know. A major dungeon kills a first-time player about 20 times, very roughly; no test of how often a player dies is made. A player can always walk back out of a dungeon, to train and come back. It replaces the two-signs warning of the quest principles, the readable danger of the lethal places' rules, and every safe first lesson.

## 2026-12-30: a short way out, traps that can just be spotted, and boss creatures on Precision (chat)

- I do want pretty much all dungeons to have a short one-way way out, unless there's a good reason not to; agents can decide case by case. / "A long, hard way back is good, as long as there's something to do on it" kind of think no actually, pretty much always we should have a one-way shortcut back, after you've completed the dungeon it feels weird to make you slog back out again.
- Traps - should pretty much always be *possible* to spot in advance, but always *hard* to do so. E.g. very subtle signs, barely visible tripwires and pressure plates, perhaps sometimes clues in different rooms or similar; swinging blades that you can see if you wait for a bit before crossing a space, etc. this is for traps specifically. Agents should be designing case by case to make them possible to spot in theory but very hard/subtle to do so.
- Boss creatures: for whatever ones we choose (including the hydra), we will need to check if Precision combat already applies to them, and make it apply to them if it doesn't - that work should go into the existing handover file for the next main game session agent. We shouldn't *over* do this though, e.g. they can still have area attacks if authored to do so.

The rules: Nearly every dungeon ends with a short way out that opens only from the inside, from where it finishes to the outside or the front door. An agent leaves it out only for a good reason, written in the design; what it is differs from place to place. Nearly every trap can be spotted before it goes off, and it is always very hard to: a very subtle sign, a barely visible wire or plate, a clue in another room, a blade seen only by somebody who waits. Which it is, is decided case by case and written in the design. This is for traps only; ambushes and enemies owe no sign. Every creature chosen as a boss, the hydra included, is checked for Precision's melee collisions and given them where it has none. Attacks authored to cover an area stay area attacks. The work is in docs/phases/next-big-session.md.

## 2026-12-30: the player each danger band is for, bosses in stages, and creatures for all the country (chat)

- "Long way back: I meant going back in after a death" yeah well long way back in after a death doesn't need any special treatment, when you die you reload an earlier save, so it's just exactly the same as the last time you went in. Which is fine as you have learned things as the player so you'll do it better second time. Also if the player saves regularly then it won't be particularly long. Just don't worry about it, leave it to the player.
- Deadliness: in the guide make sure agents don't make the same mistake you did earlier and assume the player will always have 100 health and 100 stamina (like they do at the start)! That's literally a level 1 player. Look at Skyrim and online guides - roughly what level would you expect people to be at various points in a typical Skyrim playthrough (each quintile of the playthrough) - what health and stamina would they have at those points - then map those to our danger bands. So D5 should be instant death to a level 1 player, and a decent challenge to a player of equivalent level to a Skyrim end-game player. Have we measured or estimated or ruled on this anywhere already when talking about danger bands? / If that's tuned against 100 health then that should be updated to the more nuanced version I've just describe too. Do a deeper dive, where else do we define or rule on danger bands? We should probably just have one place where its specced and everything else points at it
- For the most major dungeons (including a selection that we could use in the main quest - I'm going to do some work on it) they should be proper multistage boss fights. I am sure these exist in mods.
- The 81 big creatures - you said you were filtering to those most appropriate for the marsh - but remember our province isn't literally *all* marsh, it has variety.
- "Where the levels come from: they're my estimate from search summaries of guides and player posts, which have the main quest finished at about level 30 to 40 and thorough players ending at 50 to 65. Each level adds 10 points, and I assumed four in ten go to health and three in ten to stamina." Nuance this for mage vs stamina-first (no magic) Vs health-first (no magic) builds

The rules: The way back in after a death gets no design and no rule. The player loads a save and plays it again; how far back that is, is theirs. No danger, trap, blow, boss or climb is judged against 100 health and 100 stamina, a level 1 character's. Each is judged against the player its danger band is for: the fifths of a normal playthrough give D1 about level 5, D2 15, D3 25, D4 35 and D5 50, with the health and stamina of each in docs/design/danger.md, "The bands". D5 kills a level 1 player at once and is a decent challenge to an end-game one. Nothing is levelled to the player. The bands are defined in one place, docs/design/danger.md with newworld/sources/danger/bands.json, and everything else reads or points there. The boss of every major dungeon, and the biggest fights of the main quest, go through several stages, each fought in a different way. Which bosses the main quest takes is the owner's. Creatures, bosses above all, are chosen for the country the place is in: Black Marsh has sea, coast, islands, jungle, mesa, ridge, grassland and caves as well as marsh. Each band's player is three builds, health first with no magic, stamina first with no magic, and mage; a danger is set by the stamina-first one and looked at for the other two.

## 2026-12-30: cover, and climbs that need a potion (chat)

- "cover in a boss room" I think cover is something that designing agents should think about throughout. I'm not saying always have it everywhere, I'm saying the decision to have it or not, in which areas, what kind, and what for should be conscious decisions made by the agent across the dungeon holistically, including boss rooms. Dark souls almost always had some form of cover in boss rooms, from memory, and it varied from boss to boss in both type and permanence (e.g. ornstein and Smough pillars get destroyed; some cover is like different elevations you can run up and jump off, etc). I think I definitely want all major boss rooms to default to having intentionally designed cover that is tailored to that particular fight and varies across boss fights, so "using the room" is a key part of the boss fight metaphorical "puzzle". Cover in other dungeon parts of various kinds should be intentionally *considered* and authored, agents deciding case by case.
- "A climb that everybody has to make is therefore set by what the mage can manage" but remember fortification and retore spells and potions! Don't make them too easy.

The rules: Cover is a conscious decision in every area of every dungeon, made for the dungeon as a whole: whether there is any, what kind, what it stops, how long it lasts and what it is for; none is a fine answer when it is chosen. The room of every major boss has, by default, cover designed for that one fight and different from other bosses' in kind and in how long it lasts, so that using the room is a key part of working the fight out. A climb everybody has to make is not kept low for a mage with nothing: stamina potions and spells count. It may be as high as its danger band's health-first player gets unaided, a mage bringing a potion or a spell, and higher where the dungeon supplies the help. Nobody may be left for good at the foot of a climb they have no potion for.

## 2026-12-30: one-way drops, potions, and how long a fight lasts (chat)

- "Saving anywhere: the guide never deals with this, and it takes away much of the point of short ways back and hidden beds" forget about this. It doesn't take away the point of those things. But yeah do deal with the climbing thing and the length of fights health thing. Kicked down ladders, pits and shafts can work if tall enough I guess? Although with stamina potions they'll never be able to lock everyone out. But then again maybe that's fine, if people are determined to break the ordering and are willing to put the time and cost and effort into getting the potions and stamina necessary to do so then that's fine by me! I suppose we need to make sure that doesn't *completely* break the dungeon though, i.e. shouldn't make it impossible to complete somehow. So that should be in the guide. Need to be designed primarily for those things to be one way, but also such that if somebody does manage to hack it, then that's ok

The rules: A kicked-down ladder, a pit, a shaft or any other one-way drop is designed first to work one way: taller than its danger band's strongest climber, the stamina-first player, gets in one climb without a potion, or leaning out or roofed so that it can't be climbed. A player who gets up it anyway, with potions, spells or a higher level, is allowed to and is never punished or blocked. The dungeon can still be finished from everywhere such a climber can get to, in any order and without another climb. A wall that would skip a puzzle is closed by its shape, never by height alone. Being able to save anywhere needs no treatment in the guide: short ways back and hidden beds keep their point. Enemies' health and the length of a fight are given for each danger band. The heights and the health are in newworld/sources/danger/bands.json and shown in docs/design/dungeon-design.md, section 1.

## 2026-12-30: no smoke, what a stealth dungeon is, and ideas that make sense (chat)

- Forty doors sounds frankly extremely stupid. And I really am not convinced by any of these smoke mechanics you've proposed, here and before. Ban them. And your example there makes me think you've misunderstood my brief for the stealth dungeons. They don't need those kinds of puzzles. I was clear about what they should be like. Go back to my original message about it. And the library - if the books are flying then they won't weigh down the scales now will they!

The rules: Smoke is never part of a puzzle, a trap, a fight or a way past anybody in any dungeon or place: not moved, let in, hidden in or used to drive people out. It may only be scenery, as from a chimney. A stealth dungeon's puzzle is only where the guards, enemies, traps, light and noisy floors are over a series of areas, and the timing of the moves that get through unseen to the prize in the last room. No machinery, no mechanic, no set-up to work out. The player keeps their weapons; caught, they fight their way out or reload; a strong fighter can go straight in and kill everybody, and that is a full way through. A plain dungeon has no invented mechanic or clever trick: it is a believable mine, cave, fort or wreck. Any dungeon's main idea must make sense when it is said aloud in one sentence, and work as the real thing would: what flies weighs nothing on the floor below it. The Forty Doors design is dropped.

## 2026-12-30: our own items, ideas that belong to Argonia, drawn maps (chat)

- yeah ok but like in general don't copy those other games' items too obviously! We want our own items for our game.
- I'm also...not really sure about this whole waterfall of books thing. It doesn't feel very Argonia to me? What's the lore basis for it?
- It being Ayleid isn't a problem, our province has Ayleid ruins in it
- Also those diagrams and maps in the screenshots you showed could be much better. Can't we have them like nice hand drawn style?

The rules: The items found in dungeons are our own: each comes out of its place and its people. Other games teach what an item is for (it opens the rest, and helps with the boss), and are never copied so that a player would name the original. A dungeon's main idea feels like Argonia and rests on lore that can be quoted, and the design says which part is The Elder Scrolls' lore, which is our records' and which is new. Ayleid ruins belong to the province and are as good a place as any other. The maps, room drawings and side views of the dungeons played on paper are drawn in a hand-drawn style, in ink and wash on old paper.

## 2026-12-30: stealth dungeons are long, get harder and keep changing (chat)

- The stealth dungeon also sounds kind of short. Ok with it being fort backdoor but I would expect to be working my way *up* through a number of levels and many rooms (possibly starting by going down a hatch outside into a cellar or something), with escalating stealth puzzles difficulty and varying things that affect the challenge throughout. All stealth dungeon places should have escalating difficulty, varying stealth puzzles throughout and different things that interact with the stealth mechanic at various points. But do not mandate that they all do this in the same way or all climb up a building or something, agents should design place by place. Update the guide

The rule: A stealth dungeon is a full-length dungeon of many rooms, usually over several levels or parts. Its stealth puzzles get harder as it goes on, no two are the same problem, and at various points something new changes how sneaking works. Which things, in what order and in what shape is designed place by place; no shape, such as climbing a building, is required. Fort Blackdoor goes up through a number of levels and many rooms, perhaps from a hatch outside into a cellar.

- **Lengths, varied areas, and research by the designer** (owner, chat, 2026-12-30): "Does the guide have something on variety of lengths within danger bands and across the province? I already discussed/ruled on that at some point. Long dungeons will also need deliberately authored variety of areas and shapes within them so they're not just like 30 slight variants of the same thing. Again, go back to the Zelda and dark souls and Skyrim research." "Stealth dungeon things that interact with the mechanic - most of the examples you gave sound a bit iffy. Research better ones. And put in the guide that whatever mechanic(s) the designer is working on, it should do it's own research on what variants would work well for that mechanic. Zelda (but a harder more dark souls like version), dark souls and Skyrim (again, more dark souls like version) are the primary targets. And remember there is a lot of variety within those games so don't reduce them down to an overly simplistic summary."

On a small puzzle dungeon in Lethal country (same day): "Where band and kind disagree, the band wins..." I guess this would be ok if the small puzzle dungeon is very deadly somehow? Danger band affects deadliness (and toughness, e.g. amount of health enemies have) primarily (but not exclusively).

The rules: A danger band sets deadliness and toughness first, and length after that. Lethal dungeons are always long, except that a small puzzle dungeon may stand there at its usual size if it is deadly enough for the band; bands D4 and D3 usually long, D2 and D1 a real mix of short and long, with long ones from the start of the game to the end; only minor places are short. Lengths also differ within a band and between neighbours across the province, read against the one list of dungeons. A long dungeon is made of areas that differ on purpose in shape, size, height, way through, light, surroundings and what is done there, decided before its rooms are drawn from real rooms of Zelda, Dark Souls and Skyrim, never one kind of room with small changes. Whatever mechanic a dungeon uses, sneaking included, its designer does their own research on which variants work well for it, going through real rooms of Zelda (made harder, closer to Dark Souls), Dark Souls and Skyrim (closer to Dark Souls) first, never working from an over-simple summary of those games; the guide's lists are only a beginning.

- **What feedback on a test dungeon is for** (owner, chat, 2026-12-30): "We're just doing rough tests here so doesn't have to be perfect, the primary goal is so I can test your dungeon design. / For all feedback I give on these test dungeons, think about what the feedback means for the _guide_, not just the test dungeon specifically"

The rule: A dungeon played on paper is a rough test of its design: the playing tool need only be good enough to judge the dungeon by. Every piece of the owner's feedback on a test dungeon is first asked what it means for the dungeon guide, and the guide is changed for it, not only that dungeon.

- **The loops a dungeon goes round before it's built** (owner, chat, 2026-12-30): "The guide should also have a section on loops at various stages. Should be a design stage loop of design (including the research stuff) - fresh agent reads and reviews against the guide and requirements and goals/rules - redesign - review again etc until it passes, then build the play on paper version and do a loop of having the sonnet agent play it and feed back against the set of design criteria that the play on paper stage is intended to test (as we've been discussing), then rework and loop until it's like 9+/10 by the reviewer on all criteria. At that point it's ready for building. Fresh research can be done at any point as required"

The rule: Every dungeon goes round two loops before it is built: design with research, then review by a fresh agent against the guide, the requirements and the goals, and redesign, until it passes; then a version played on paper by a fresh Sonnet agent that marks it on the guide's design criteria, and rework, until every criterion has 9 out of 10 or more. Then it is ready to build. Fresh research may be done at any point.

- **Whether a dungeon can be built** (owner, chat, 2026-12-30): "I am also concerned about deliverability, e.g. the wax/sap one. Should I be or not? Deliverability should form part of the guide and the first review loop"

The rule: Whether a dungeon can be built is part of the dungeon guide and of the first review loop: the design lists how everything unusual in it is done in the game, how sure we are and the plainer version, and a fresh agent checks that list. A design that needs something we cannot build does not pass.

- **Bosses can't be skipped** (owner, chat, 2026-12-30): "Bosses: getting past one without fighting has to be harder than the fight, or cost you part of the prize" you shouldn't be able to skip them.

The rule: A boss can't be skipped: not crept past, talked round, paid off or run past. The way on, the prize and the way out wait until the boss is beaten; cleverness makes the fight easier. A stealth dungeon's last room is still won by sneaking, as he asked, so whoever is there is a guard and not a boss.

- **Dungeons end simply** (owner, chat, 2026-12-30): "Simplify our requirements in the guide for endings. This sounds just dumb to me ... how do dark souls levels end? How do Zelda dungeons end? Both of those you just best the boss and get a reward. Even Skyrim, mostly if there are multiple endings it's because of choices you made earlier, not some random choice at the end."

The rule: Most dungeons end simply: beat the boss or reach the last room, take the prize, leave. No choice is added at the last moment. Where a dungeon can end in more than one way it comes from what the player did or chose earlier, usually in the quest that sent them.

- **Everything in a dungeon is intentional, and no one shape is forced** (owner, chat, 2026-12-30): "Always obey our golden rule about not forcing one shape everywhere (apart from certain fundamental things like almost always having a shortcut way back at the end) ... It's just that everything should be intentional. If you design a puzzle to not be beaten by simple sprinting, then make sure it can't be. If a puzzle can be beaten by sprinting, was that intentional? Check for anywhere else that we're forcing a single shape on everything when we shouldn't be."

The rule: The guide's tests ask whether something was meant, not for one answer. Sprinting through a trap may be exactly what the designer wants; a puzzle meant to be solved must not be beaten by it. Only a few fundamentals, such as the short way out, hold nearly everywhere.

- **Dungeons that quests send the player to** (owner, chat, 2026-12-30): "some dungeons will be places the main quest sends you to (I am going to reauthor the main quest to send you to more of these) or a faction quest does, or even just some minor questline. So how do we handle that?"

The rule: The dungeon guide says how a dungeon and the quest that sends the player there fit together, by who sends them: nobody, a small quest, a faction or the main quest. The owner will rewrite the main quest to send the player to more dungeons.

- **Only what the game can do** (owner, chat, 2026-12-31): "The play on paper dungeons shouldn't have events in that you couldn't or wouldn't get in an elder scrolls game, e.g \"A brass hook has come up between two treads and closed round your left ankle.\" combat doesn't work like that or go to that level of detail. ... The dungeon master agent is leaning far too DnD and not enough like it's describing what would be happening in our actual game." And later the same day: "the guide should make designers only author and implement things that are actually possible and correct for our game. ... This is one narrow example, the key point for the guide is the general principle here."

The rule: Designers and builders write and make only what is shown to be possible and right for our game (Skyrim's engine with our mods), in everything a design says: enemies, what the player is allowed to do, moving things, rooms and puzzle answers. Each names what makes it happen and where that was found; what can't be shown is left out or replaced with something plainer, and a new thing goes in the table of what can be built. No text says the player can do a thing unless it has been made to work. Attacks come from the measured lists of what each body can do.

- **The player can come at any time** (owner, chat, 2026-12-31): "remember the general open world principles: you don't know when or what order these quests will be done in Vs other things in the world, and shouldn't assume that we control that. The only linearity we can control is the order of quests within a questline. E.g. what if you already have iron ore? ... What happens if you visit this place outside of the quest? (There will be different situationally dependent sensible options for how to handle these things. E.g. some main quest essential places could be sealed until you get to the quest for them; that won't be appropriate for many others though)."

The rule: A dungeon or quest takes nothing for granted about what the player has done, been told or owns, apart from what the same line of quests has already given them. Each design says what somebody finds who comes without the quest, before it, during it or after it, chosen place by place.

- **Paper testers check workings, never taste** (owner, chat, 2026-12-31): "Take taste calls out of the play on paper agent loop's remit. It should be checking more \"mechanical\" things ..., like how our quest writing play on paper agents do. Basically checking if it works as intended, deliverability, and checking against the various principles and goals I've set. Not whether the agent \"likes\" it."

The rule: The agent that plays a dungeon on paper checks whether it works as designed, could be built and keeps the owner's rules, and gives no marks and no opinions. What's fun is the owner's to judge.

- **The page of paper dungeons** (owner, chat, 2026-12-31): "Make the dungeon master write much more concisely, there's way too much text. If there are moving things in the scene (e.g. swinging blades or traps, guards patrolling, lifts going up and down, etc etc) they should move on the 2d visuals too. ... when you're in combat effectively it should pause and then I say what I would do. ... Are you keeping records/logs of my own plays on paper in the artifact? Use them to tune/guide how the player on paper agents act to some extent." And later the same day: "The dungeon master agent is quite clearly not working and doesn't keep context or sequence or something. Also it doesn't reveal enough of each room for me to be able to tap to walk, I can't tap in the blank space ... give me ability to just play on paper some specific puzzles as well as a quick test, as another tab but in the same style as the full dungeons ... It also doesn't need to keep saying in metres how far away things are or the size of areas, I can see on the map."

The rule: The paper dungeons' page: very short telling, what moves in a pattern moves on the map and time stops in a fight, notes can be left anywhere, the whole map can be looked round with each puzzle explained, and the owner's plays are recorded and used as the example for how the testing agents play. The dungeon master keeps the whole exchange, never asks what it can decide, gives no distances or sizes unless asked, and what must never go wrong (directions, a fight said to be won) is done by the program. Any spot on the map can be tapped. Single puzzles have a tab of their own, begun from the real dungeons.

## 2026-12-31: dungeons are read on one page and puzzles are tried in 3D, not played on paper (owner, chat)

He tried the dungeons played in words and dropped them: "I don't think this approach works." What takes its place, in his words: "one-page designs - yes, we should have these, but just one for each of the 5 types to begin with, and I want to explore via interactive map"; "they need to make it easier for me to understand the different floors/elevation. like zelda maps perhaps?"; "i have changed my mind and am prepared to do a 3D viewer with simple shapes as an initial test"; bare rooms in the game: "Don't do this yet".

On puzzles: ""A good hard puzzle usually has a simple idea that's difficult to spot, and these may just be complicated" update the guide to say this explicitly, and let's redesign sunstone spire's puzzles so they meet this rule."

On stealth: "surely we can test *soemthing* about the design of the stealth puzzles off game? like the timings of patrols, places to hide, points where you need to draw guards off by firing an arrow to make a noise somewhere else (etc)".

The order he gave: the guide; the one-page designs of the plain, Dark Souls and stealth dungeons, with the puzzle and major ones left empty; one good puzzle in 3D, iterated until he's happy with how puzzles are designed; only then the puzzle and major dungeons.

This replaces the rulings of the same day on playing dungeons on paper (what its testers check, and how its page and dungeon master behave).

## 2026-12-31: dungeons are simple and make sense, and an agent walks through each map as he did (owner, chat)

After stepping round the map of Ninth Shaft he liked "the overall map and layout design, and the general vibe", and wants to read it again once the words are rewritten. What he found wrong: "there were lots of signs of the designer overcomplicating (which we need to change the guide to help avoid in future), and loads of weird logcal fallacies ... it says "step over it or cut it" - but cutting it would alert them! ... people in hostile places you can't talk to anyway as they attack on sight."

The review: "as part of the loop engineering we should have a reviewer agent step through these designs in the way I have, including visual checking ingestion of the map at several zoom levels, not judging for taste but checking with a fine toothed comb for logical inconsistencies, and for any other rule-breaking or failure to deliver my stated principles and goals. Get that in the guide now but don't run that loop yet" It isn't run yet. He gave another example the same day: "In a fight they strike, leap and spit; a doorway or a pillar between you stops the leap", in a room with neither. And on an answer that no button does: "use the toe holds" isn't something you can do in our game. ... Again I'm not making a point about the narrow thing here, I'm making it about the general thing

## 2026-12-31: after playing the first puzzle in 3D (owner, chat)

Of "The long floor": "That pillars 3D puzzle is excellent! That's a great example of one puzzle that could come out of the guide. It was a great level of difficulty." The next is another, different puzzle in 3D: "You can also add activating things this time. Nothing relying on precise jumping yet." What changed in the guide and the reviewer's skill, in their words:

- Only thing I would tweak slightly is having something like subtle lighting to draw your attention upwards when you're in the cellar so you are subtly drawn to looking at the tops of the pillars where the information is. Incorporate this in the guide - doesn't always have to be lighting, but the agent designing the puzzle should think of a *subtle* way to direct an observant player's attention in the direction of the clue.
- remember the guide says you should design with free climb in mind (and reviewer should check for this) - in that puzzle couldn't I have just climbed along the walls? So they'll need to be made as a non climbable slippery surface or be too long for a mid-level player to climb in one go without running out of stamina, or something.
- for the guide and the reviewer, it needs to work through branches, like in ninth shaft, what happens if "if you step back too far you fall off the open side of the stair"? What do you do then? Do you die, or are you in a new area and what do you do from there?
- There's also a sequencing error in ninth shaft (reviewers should be made to pick up on things like this too, and careful sequencing needs covering in the guide)
- Named people need to be introduced (update guide, reviewer should check for this too). And think from player's perspective, is this person hostile, if so then they can't talk to me, what do I care about, does it matter why they're there, are they just another fight or something else?
- I'm pretty sure we *will* be able to do moving floors and lifts eventually in Skyrim so you can use them if you want.
- Number 9 says "If you've been quiet, you hear two men talking up ahead and they don't know that you're coming. If you've been noisy," this needs to be more precise, what do we mean by quiet and noisy and how will we trigger this in game? Does "quiet" mean you didn't trigger the cups, or didn't get into a fight, or both? Guide and reviewer should cover preciseness of terms and consideration of how to deliver.
- if there's a story behind the place (e.g. that whole bird thing in ninth shaft) then we want the player to be able to find it out right? And if the place only has hostiles in, then that can't usually be dialogue (unless you have, say, a boss who you have some dialogue with first before the fight starts? Is that possible in Skyrim?) but basically the designer needs to design, case by case, how you find out the story (can be books and notes and things too, visual hints and clues are good as part of it but can't tell the whole story by itself). It's ok for it to be a bit optional for the player to find out the story, just should always/usually be *possible* if they want to
- First two 3D puzzles are fab. Give me another! And you can include traps that kill you this time
- For deadliness (derived from danger band) for the first two misdirection puzzles, if you wanted to put these puzzles in a deadlier dungeon you could also add deadliness integrated with the misdirection too. e.g. the pillars one - you could have some traps in the floor in the lower level (pressure pads that trigger darts, or similar), because the puzzle encourages you to look up at the tops of the pillars while you're down there, which would take your attention away from the trapped floor. So that's an element of misdirection integrated with deadliness. And in the lever/ramp one with the searchable tomb at the top, you could make the tomb trapped. I'm not saying always do these things, I'm saying that agents should decide case by case, and these are some examples of how to add deadliness to a nice simple misdirection puzzle in a way that is thematically congruent. Agents can probably come up with their own other ways too, as long as they don't overcomplicate.
- The guide and reviewer need to cover all the ways that you could end up branching - e.g. at 6, you're on a walkway above a lower cavern. So what happens if you fall or jump down there? And even if you don't, what happens if the people down there notice you? Does it matter?
- I love all three of these puzzles. They are great. Make me another one! What shape haven't we tested yet that we should? How about trying to make a mini version of one of the "major" dungeon types with more than one room?
- The guide and review also needs to cover something explicitly focused on the transitions between areas. ... you need to be able to come out of the water and then start climbing up, and rest ledge placement needs to work for reasonable stamina expectations. And amount of safe time I guess tuned to climbing speed too. That general shape should be in the guide (tuning safe times to movement and climbing speed in situations that rely on it). But also, what happens if they do see you? These consequences always need to be thought through.
- At 22 it mentions two people sawing, and then at 23 it says there is the boss plus two fighters, but all mention of sawing is gone. What's the continuity between sections? Attention needs to be paid to this generally. ... it says you only find the strongbox after the fight, but also that it's on a rope at the bottom of the well you just came up! Doesn't make sense. Guide and reviewer need to address continuity issues like this.
- generally I think we want to kind of telegraph when you're about to get to the boss or when you're at it? Think about it, Zelda has obvious boss doors, dark souls has fog gates. We shouldn't copy either of those precisely but we should have something (can be tailored somewhat place by place) to telegraph the fact somehow, in general?
- Fix those things and I think ninth shaft is good! Once you've updated the guide and (if needed) the reviewer skill, get the dark souls and stealth dungeons reviewed (and edited/fixed if necessary) and then I'll check those out
- The mini version of the major dungeon is fantastic. My only concern with it would be that some of the philosophy (e.g. "Every stone in the building is on the same chain") will probably only scale so far - after a certain size in that example it would probably have become almost impossible to track the impacts of the chain across a whole large building. So part of the challenge for agents will be designing large major dungeons that scale well.
- It should be that if they see you then something bad happens to you - e.g. they drop a stone down the well that knocks you down and crushes & kills you. ... This general principle should be in the guide and reviewer: if the intention is that you do something a certain way, then there should be bad consequences to failing to do it that way. (It doesnt always have to be made to be impossible to do it another way, and in fact often agents may decide case by case to deliberately author more than one way of solving a section, so think through the edge cases, I might not be fully right with this rule, but in situations like this one basically there should be consequences otherwise it's just pointless trying to do it the "right" way at all).
- I do think the wings could go bigger than what I just played, it was fairly short and I did beat it with only one death. Look up some dark souls walkthroughs for inspirate as well, e.g. Sen's fortress. And yeah I think you could divide large major dungeons into sections, with a shared thing within each section, and some bigger picture tie between them.
- "the diver's warning should break off mid-sentence" err why??
- What's the point of stealing the list anyway? Did you not see my standing crucial rule banning reliance on lists, tallies, rolls and bureaucracy generally? Is it not in Claude.md? It doesn't fit at all with the vibe of our province, and would make no sense for a bandit to keep paperwork anyway!
- does the lore support selling slaves? I thought we had ruled on no slavery in the province (we have abuse of the owing instead, and house Ulvarys as former slave owners profiting from the owing).
- It shouldn't feel like a puzzle dungeon with random enemies scattered in. They should feel intentionally placed as part of the puzzle (in a metaphorical sense) /level design/dungeon design. ... Agents should design enemy types and placements intentionally case by case. ... at dark souls difficulty/challenge level not Zelda's. Remember we can only place enemies and creatures that we are actually able to implement (I.e. own from Skyrim or mods).
- you took out agent taste judgments right? The marks are just against the extent to which it's obeying the rules and meetings the criteria from the guide etc? ... And if so then I think the bar should be 10/10 if possible
- Agents designing dungeons going forward need to always be given (somehow) enough information about all the other dungeons built so far that they can make there's unique first time without duplicating anything (rather than finding out later as a check). Update the dungeon design skill as appropriate

## 2027-01-01: after trying the five example dungeons (chat)

- As always think about what my feedback means for the general guide not the specific cases.
- Two doors is great.
- The warden walk one: deliverability - are we actually able to make an enemy carrying a big light blocking shield wall thing like that? And I'm not sure we should rely on normal enemy types for *this sort* of puzzle, their behaviour and AI will probably be too predictable. What about if the shield thing is like a piece of wall on rails that can only go up and down the corridor, and the enemy is chained to it so they can't go too far from it? They either pull it down the corridor or push it back up. You can either sneak along behind it, or kill it and then push the wall yourself.
- Sunken garden says: "You have no weapon in this room" but this is a Skyrim like game, we can't control that.
- Puzzle works but the door should start opening as soon as the switch is pressed, the fact it didn't made me think it was just broken.
- surely creating and animating a realistic working rootworm will be hugely difficult? Is that going to be a problem with e.g. the sunfed lizard too? I did like it in theory in just not convinced we can easily and non buggily deliver new enemy/monster types like that at scale, and the guide and reviewer should cover this. Unless you have thought this through and the plan involves using existing monsters with some easy adaptations to behaviour?
- And also canonically the rootworms are harmless! We ride them around the province for transport so why does this place rest on them killing you? This isn't properly lore grounded and the whole place should be reauthored from scratch.
- Is three puzzles and four puzzles too few for "puzzle box" and "major" dungeons though? Feels a bit thin.
- In general a lot of these games describe people as "the man". These designs should always intentionally think through who are the people there and what races and genders they are and describe them as such (an Argonian woman, an imperial man, etc).
- Guide and reviewer should prevent apocryphal stuff. E.g. there's a man with a board game in the stealth one! Does our world ha e boardgames?? (Maybe it does in which case fine but we shouldn't let anachronistic things sneak in unintentionally).
- And it says "a bandit with a board game under his arm", I don't think NPCs can have things under their arm. Like how the guide has a table of things the player can do (I think?) that gets used, it should have the same for NPCs.
- Final room of stealth dungeon sounded a bit overcomplicated. / Dark souls one looks good.

## 2027-01-01: main quest 5 becomes a dungeon; designed dungeons in the Atlas (#169, and chat)

- Storyline rewriting: don't implement any of this in the game yet, but do everything else for it, including fully writing the story, quest records, play on paper, fully designing the place and dungeon, getting everything updated in the story explorer and atlas, etc. From now onwards, dungeons that have been fully designed should have their one-page design pages (like we've had on the reauthoring review artifact) available in the atlas for them. Make it so agents will always know that going forward without me having to say. Record everything that's owed from this in terms of actual work required in-game to implement everything (completely and fully, so I can play it all through, including repairing my save) and to strip out the old Mn05 - in the existing handover doc for the next "main game" agent session.
- MN05 - drop the current version of this entirely, strip it out and replace it. At the end of 04 you have learned: The sap-takers are the Unbound, a cult of the tribeless; their leader is Cuts-the-Old-Knot. The sap is for a draught, and the draught is for something to do with "the Eye". The Unbound call the grey paste "the seal"; Sesk does not know what is in it.
- Questions you have at the start of 05: what is "the eye"? What is it for? Why are the unbound cutting trees and putting the grey paste called "the seal" in? Why does cuts-the-old-knot want sap to make a draught, and what does it have to do with the eye? MN05 must answer all of these except the stuff about the seal.
- so let's make Mn05 a medium sized "major" dungeon type, in an ancient Argonian site, where you uncover (Indiana Jones style) some ancient knowledge about the eye - what it is, some hints of the power it can have (that it can be used for great healing or great destruction), what type of place it's in (I.e. not where specifically but the type of place) and the fact that it's guarded by an ancient terrible power. You don't find out what the seal is or why the unbound are using it, but you can surmise that cuts the old knot is collecting sap to make a powerful draught so she can defeat the ancient power and take the eye. You report back to Nesh-Deeka and she tells you: cuts the old knot must be planning to find the eye and the root and use it for the "great destruction" the ancient tablets wanted of. You must find the eye and the root first, use it to heal the trees, and kill Cuts-The-Old-Knot to stop their plot.
- that fits with what mn06 as currently authored requires you to know at it's start: "By the start of 06, you know the order means to find the Root before the Unbound. Nesh-Deeka wants me to use the Eye where it sits to heal the trees. (So you also know broadly what the eye is and that it can be used and roughly what the root is). Her one lead is that an 'Eye of Argonia' is for sale in Gideon's market. The order wants the Root found before the Unbound and the Eye used there to heal the trees."
- let's make the site be a newly authored Xanmeer dungeon with deep underground sections, on the current site of Basket Willow in lake Ulaish (we had discussed getting rid of that island but actually let's keep it and put the Xanmeer on it). Get rid of basket willow place completely. Part of its dungeon identity should involve water as it's in the middle of a lake. The dungeon itself should be danger band D2. You get there by taking the boat from Helstrom to Truowa. You can ask around in town about the mysterious Xanmeer and island and where it is and how to get there. The water areas of lake Ulaish are mostly D4 which are probably going to kill you if you swim them (check and make sure we have dangerous lake monsters between truowa and the island). But there is one person who might take you on their boat (other people in town should tell you about them if you ask them about how to get to the island, and give you directions to the person - where and when to find them and how to find those places). That person's routine should be made such that they spend their evenings in a tavern/inn/place selling drink. If you talk to them anywhere else about getting to the island, they tell you you're crazy and to come and speak to them at the drinking place in the evening if you want to hear stories (they should also give you directions to where that is). If you speak to them in the evening and ask about the island, they say they'll tell you stories about it if you buy them a drink (you can give them any alcoholic drink you already own, or buy them from the drink seller). Then you progress through a topic sequence - give them one drink and they tell you rumours about the island but refuse to take you, give them another and they'll tell you some hints of it's history and what might be down there, but say it's too dangerous to go, give them a third and a line about them being too afraid to brave the journey and they get offended (they're a little drunk now) and say they're not afraid of anything and they'll take you right now. Then you follow them out of the tavern to their boat, speak to them again and confirm you're ready to go (if you're not and you go off for too long they restart their normal routine and you have to meet them at the tavern again in an evening and follow them to their boat again, but you don't have to persuade them again), and then it fades to black and you both teleport to the island (along with the boat) and it fades back in.
- you will need to think through how the quest play on paper agent works with/around the dungeon design process. Look at what the quest play on paper agent does. For quest dungeons, can you unify it with the dungeon design review process itself somehow to make sure that the dungeon provides what is needed for the quest?
- In 06, "a month ago" needs to be changed to "recently", "Two Unbound asked after the Eye in Gideon's market a month ago." In general avoid referring to specific time periods ago as player could always have gone off and done something else for a while.
- And I am happy to sign off the dungeon guide for now (I may request further changes to it later if course)
- "The story side is sound: everything you wanted the player to learn can be learnt just by looking" and reading right? I'm imagining reading stone tablets and slabs, maybe some books and/or old parchment scrolls or notes or whatever. All needs to be embedded in the quest stages/milestones so the player has to find them. (chat, 2027-01-01)
- "Somebody who's too weak for him can go and rest next door, and he keeps whatever damage they've done" wherever this came from, change the reviewer or the guidance or whatever so we don't get this sort of thing. Don't go easy on the player! If they're too weak then they need to toughen up - they can go back out and train up somewhere else to level up and then come back again (so you should make it that a player can always get back out of a dungeon again). Our game is supposed to be hard, we shouldn't give players an easy way out. Difficulty is fixed and you train up to meet it. (chat, 2027-01-01)
- Also the whole "water turns walls into coloured pictures" thing sounded a) stupid and b) un-deliverable. Tighten the rules on deliverability - don't go *overboard* , just tighten them *slightly* so that level of thing wouldn't get through. And add a rule in the guide and for reviewers about something to do with these central dungeon ideas just not being...stupid. I can't think of a better way to put it. (chat, 2027-01-01)
- When I said I wanted this dungeon to have mechanics to do with water levels I was imagining, you know, things to do with changing levels and the impact that might have on things that float, stuff getting raised and lowered, areas becoming accessible and inaccessible, puzzles involving that sort of thing (extrapolate from this, this isn't me giving you an exact spec it's a vibe) (chat, 2027-01-01)
