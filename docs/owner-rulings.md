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
- Agents verify by reading the files the game will consume (the ESP, the scripts, the DLLs, the profile) and
  loop until that read meets the bar; they never run the game themselves (2026-11-05).
- Write and review the first act before building any block, so the blocks are the ones the story needs; aim for
  a small set of blocks that combine into many quest dynamics, so proving each once (and their connectors once)
  proves every quest built from them, like a proof by induction; if a block is too hard, re-author the quests
  around the blocks that work (2026-11-05).
- Decided by the agents under the owner's hand-over (2026-11-05, "gate nothing on me; full permission"): the four
  free Creation Club files' self-starting quests are stopped like vanilla's; our plugin ships `Argonia.ini` to blank
  the race-menu bound-hands pose, as Live Another Life does; the Creation Kit EULA was accepted with the owner's OK.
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
- Process as light as possible. Agents avoid in-game testing if at all possible; the owner tests. Test a small
  number of building blocks once, then build everything from them.
- Delete as much as possible; this was a throwaway repo. Keep the build machine and the Paris g6.xlarge play
  machine; keep the rule that build-machine agents assume frequent interruption.

## Machines and money

- AWS London; the $100 a month cap is for AWS infrastructure only and binds from November 2026.
- The build VM is on demand (the owner's change, 2026-11-05) and runs only about 8 to 10 hours a day; the play
  machine stays spot. Every job resumes from where it got to after an interruption (decision 0037).
- Agents may always start and stop the game machines; a stop is never a reason to wait (2026-10-30).
- The game machine runs Windows (the licence cost is approved); the build VM stays Linux.
- 2026-11-29, decided by the lead, for the owner to confirm (#108): beds without fur are our own copies of the held
  beds with the fur covers repainted in cloth we already hold. Rich homes get the Xanmeer stone bed under a burgundy,
  green or blue blanket. Ordinary homes get King of the Murkmire's log or plank beds under a plain blanket (the
  Ashlander mat's cloth, or natural, green, burgundy or blue burlap). The poorest get the bare frame with its straw
  mattress and pillow, or the Ashlander cloth sleeping mat. Dunmer households get Solstheim's Dunmer beds. The
  Dunmer bedding and Skyrim's rugs were tried as covers and refused: the first looks plainly Dunmer, and the rugs look
  like hides.
- 2026-11-29, decided by the lead, for the owner to confirm (#108): the quest blocks once owed are built as Skyrim's
  own quests build them, each with a station at the proving ground. Some points are for you to confirm. The main
  quest's ending is a fade to black, the switches behind it, the vision's messages and the fade back, and is not a
  scene with speakers, because nobody speaks in it. MN14's duel is a real fight that ends when the gate-captain yields,
  not a tavern brawl with fists. The player's name is entered in the character menu opened at that stage, as
  Skyrim's opening does. The last seven blocks (the first theft, a visitor who wakes you, a called ally, a defence with an
  hour to prepare, a place that changes, a potion the player made and the ending scene with speakers) were built on
  2026-11-30 at the owner's word (#108, "Leave nothing owed. Deliver."), each with its station (posts 28 to 33). A
  made potion needs no plugin of ours: measured on SKSE's own Papyrus, a potion the player brews is a created form
  (form id FF......) whose effects SKSE's Potion functions read, so the generic script finds and takes it.
- 2026-11-29, decided by the lead, for the owner to confirm (#108): the staged mod packs keep only the files
  something names (a model, a plugin, a script, an archive or the engine's own folders); the rest is deleted on the
  build machine by the tidy and laid whole again by a restage. The play machine keeps every file. The disk is not
  grown: the cut and the tidy freed what was needed.
- Tidy up: delete temporary files, captures and anything we will never need, on the VM and in the bucket; never
  archive rubbish "to be safe" (2026-11-02). Claude usage is reported as a percentage of the weekly allowance
  (about 1% per $19), never in dollars.
- Stale machine images are deleted (2026-11-02, "explicit permission"); the owner deleted the last ones and the
  play machine itself on 2026-11-05.
- The play machine must not be interrupted often; the owner will pay a bit more, but not on-demand (2026-10-31).
  A g6.xlarge is comfortably strong enough; use whichever region is expected to interrupt less at a similar
  price (2026-11-05); Paris has been the machine since 2026-10-31.
- Changes to the owner's live services (the play-switch Worker, the play page, the stream config) get an owner
  call first (2026-10-30).

## Playing

- The owner plays entirely in third person (2026-10-29).
- **The game starts in third person** (owner, chat, 2026-12-07): "we want the game to start in third person and mostly be played in third person, so you need to have picked your race immediately." A new game opens the race, face and body screen at once and leaves it in third person (ANW_TravelGive).
- Controls: keyboard and mouse on the Mac; on the phone the GameSir X2s or on-screen touch; the whole game must
  be playable by touch (2026-10-28). Moonlight's Android app is an option.
- The gamepad follows DS1 Remastered on Switch by button position: roll on the right button, R1/R2 light and
  heavy, L1 block, L2 parry (2026-10-29). The collection's own bindings are the starting point now.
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
  not finished and is not reported as finished: the agent is continued until each is done (2026-11-24, #96).
- The lead (planner) session runs Fable 5.2 at medium effort by default (2026-11-24, #96).
- When the owner reopens the studio after agents have answered his notes, he sees his last autosave, where he had
  got to, with the new actions on top (2026-11-24, #96). Studio asks of the same day: every thing that acts as a
  light source carries its light, not only torches; two fingers drag the scene, pinch moves towards what is looked
  at, a swipe orbits the selected thing into the centre; a Deselect button; a faint edge outline; trees can be
  selected, noted and moved, and tree notes feed that tree type's generation rule; a drawn route is walked.
- The studio always shows the latest version of each place, with the corrections and edits the owner asked for or made
  himself, ready for him to start or keep working on; a guard or a tool that stands in the way of that is ours to
  sort out, not his to be asked about (2026-11-25, #100).
- Method changes are applied and recorded without asking; a goal change is an owner call (2026-10-28).
- The owner judges look; agents check for Nordic tells, never feel (2026-10-30, #43).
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
  gear is rare and situational (2026-11-22). Decided by the lead, for the owner to confirm (#89): the ladder and
  bands of docs/design/items.md; bog iron uncommon; chitin traded, bonemold only in Dunmer places; smithing
  perks kept through a power class per material; two mods added (New Armory Argonian Weapons, Beyond Skyrim
  Bonemold Weapon Pack).
- All weapons and armour have smithing recipes (2026-11-22).
- MN01: no starter kit in the barge. Dralin says the player will need to look after themselves on the road, has
  not much to spare, and offers a pick of one: a low two-handed hammer, a one-handed sword, a bow with arrows
  and a dagger, or an offensive spell tome (2026-11-22).
- Item types and frequency vary by region and locality as part of each region's identity, and make sense at
  every level from one fisherman's hut up through locality and region to the province (2026-11-22).
- A place's ground is changed as little as possible: much went into generating the world, and editing the place
  is the expensive end of the ladder. Ground is repainted or reshaped only where a check, a walk fault or a plain
  visible fault needs it; where the words are only cosmetic, the record, quest or story prose is changed to fit
  what is there (2026-11-22).
- The world rebuild is never run until the owner explicitly says so: it follows his edits and his save-and-finalise
  of all the places. Even then it never redoes the province's ground: the ground is good and stays; ground changes
  made by place building are local patches (2026-11-22).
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
- A place's closing full walk-through is owed only when a fix since the last full walk could reach beyond its own
  views (a structure or ground moved, walks re-routed, walk zones changed); otherwise each fix's recaptured views,
  the mesh probe and the checks close the loop (2026-11-22, on Helstrom's 40-minute walks).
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

- 2026-11-29, decided by the lead, for the owner to confirm (#108): the gaoler's Illusion test in the main quest's twelfth quest (The Cellar Door, at Fort Chalkmoth) takes a spell cast on him, such as Courage or Calm, and the opening's Illusion spell, Clairvoyance, is cast on yourself, so it does not pass. The priestess of the Temple of Dibella in Gideon, who already sells Restoration and Illusion spell tomes, now sells Courage and Calm among them: Gideon is where the sixth and ninth quests take the player, and in Skyrim the person who teaches a school sells its spells. The gaoler himself tells the player that words do not move him, and that his order tests its own by a calming or heartening spell laid on them, so the player learns the way from him. No new person was added. The opening's Illusion choice was checked: it teaches Clairvoyance; the Sparks tome is a separate gear pick, not tied to Illusion.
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
- 2026-11-29 (#108), decided by the lead, for the owner to confirm: gear the studio marked "not allowed" at Teel-Fen Weir. The weir is a poor place whose ceiling is the lowest tier (Common), and six pieces stood above it. Four of them, and two more like them, are the bone-and-leather robe, boots and gloves that its two wardens of the levy, Hulzeeth and Vasha-Ree, wear: the levy issues that gear to its wardens, the weir does not buy it, so it is allowed, and the studio and the stock check now allow a guard's worn issue up to the guard's issue tier (Sound) above a poor place's ceiling, as Skyrim's hold guards wear the hold's armour in the poorest village. The fifth was the green sashed tunic of Heem-Jasa, the minder of the young Hist: the sashed tunics are fine cloth, above the weir's ceiling, so she now wears the short green tunic of plain cloth, keeping the Hist's green. The other five drafted places had nothing marked not allowed.
- 2026-11-29 (#108), decided by the lead, for the owner to confirm: the Naga's own make is the Naga's alone, weapons and armour as well as clothes. The clothing picker had been fixed on 2026-11-25, but the pickers for weapons and armour still handed out Naga pieces, because the only flint knives and axes we hold are the Naga's. Twenty-six people of Helstrom, Jal-Veesa and Teel-Fen Weir had a Naga piece: twenty-three a Naga flint knife, axe or club, and three wardens of Jal-Veesa's levy Naga leathers. The knives are now bone knives (a fishing knife for the weir's cook), the axe a bone hatchet, the weir's night-watch club a plain Argonian wooden club, and Jal-Veesa's wardens wear the same bone-and-leather robe as the weir's wardens of the same levy. No trader outside a Naga camp sells Naga gear: the Naga are the marsh's brigands, not its trading partners.
- 2026-11-29 (#108), decided by the lead, for the owner to confirm: a room made entirely new from a building kit (a ruin, a cave run or a chamber no mod's own cell holds) is now built the same way as a carried room. It takes the lighting, sound and flags of one cell of the same mod (for King of the Murkmire's Ayleid ruins, Loreisian) and none of that cell's contents; the way in is a door of ours set inside it, and every piece, light and thing is laid by hand. Its stairs are walked as ramps, as Bethesda lays its walking mesh over steep stairs; that applies only to rooms made new, because measured on Helstrom's rooms it would have changed the jail's walking mesh. The proof was a four-room sunken Ayleid ruin in a throwaway test place, checked and walked end to end; the test place was then deleted, so it shows nowhere in the studio, the Atlas or the game.
- 2026-11-29 (#108), decided by the lead, for the owner to confirm: the proving ground (the place where you walk each quest building block's station) stands on dry, flat ground in the Valley of Storms about 590 metres north of Stormhold. It was first put a little further north, but that ground lies in the band outside the province's edge where the world has no walking mesh for people, so it moved one map square south. Its one building is a domed mud hut taken from Keeba Hollow in King of the Murkmire (the hut of Teiba there), whose one room is the "Proving Hall" where the indoor stations stand. Ten posts run along a dirt walk from where the travel power drops you, just west of post 1, each a wooden pole with a banner of its own colour and sign, so you can tell the stations apart at a glance; each post's keeper stands on the south side of the walk and that station's things lie on the north side. A young Hist stands by post 9, with its dead twin ready on the same switch for the station that kills it. Three hostile wanderers of the wild (two bandits and a nix-hound) that roamed within about 170 metres are removed, so nothing attacks you there but the stations' own bandit and mudcrab.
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
- 2026-11-29 (#108), decided by the lead, for the owner to confirm: the main quest's records were put inside what the
  quest builder can make, changing how steps move and never the story. At Karsh-Naal Camp (quest 4) the step that moves
  when the player reaches the camp stays: it is the approved block "an objective with no marker until found", and your
  ruling of 2026-11-19 asks for exactly that (the journal says someone is in the cage and the marker moves to it). The
  barge hold's door (quest 1) and the Kings' Gate (quest 18) were written as "open"; both lead into another space, so
  they are unlocked. In the opening, after naming five skills the player says "That is all five" to Okeeh and the bar
  lifts. Each seal-stone quest (14, 15, 16) ends one way, when its stone is taken, saying where the other stones lie
  and that all three go to Never-Writes-Twice; quest 17 shows "bring the stones to her" when the last stone quest ends.
  Quests 12 and 13 each end one way instead of two. In quest 12 the cellar errand ends when the player, having seen the
  jars, tries the inner door. In quest 13, if the steward dies the head diver names the tower; if he dies, the divers
  left at the station do. In quest 14 Corvus's yield line opens once he yields. In quest 18 the stones go into the
  gate's crystal sockets and the gate is then used to go through; whether Cuts-the-Old-Knot stands in the hall is set
  when the player believes her in quest 17, out of sight behind the shut gate. In quest 19 the choice box shows Give,
  and the Use that kills her, only while she lives. The order's ranks are numbers, Voh-Vastei 0 to Toh-Nassa 4; the
  Unbound's Knot-Breaker is their rank 0, the one rank of theirs the main quest gives.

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
- Set in Argonia (Black Marsh), 4E 201; no Nordic element reaches the player through what we add (0006);
  Skyrim's own voiced barks stay, filtered of lines naming Skyrim places, people or events (2026-10-31, #22).
- Dialogue is unvoiced text, Morrowind-like in structure and style; the writing rules live in the
  `dialogue-write` skill and `story/design/text/` (2026-10-27, 0024).
- Nothing is ever levelled against the player: creatures, enemies, loot, chests; danger bands are fixed and the
  player grows into them (2026-11-01, 0035).
- Quests have "action" (the player's skills used, varied), no talk-to-X-then-Y quests; the old main quest,
  factions and quest designs are the foundation, improved not replaced (2026-10-28).
- A detectives' faction, rival to the assassins and thieves (0025).
- A creature from a mod is used as its mod designed it (2026-10-30).
- Magic is mostly covered by Magic Expanded; reuse it rather than build magic (2026-10-30).
- Interiors may look Nordic where a borrowed interior is all there is (2026-10-30).
- Armour pieces stay as base Skyrim has them (2026-10-31, #21).
- A reward is an ordinary item unless the story needs a named one: the Ashgate strongbox's ring is a plain
  enchanted ring of about the strength and use of Fargoth's ring in Morrowind (Skyrim's Ring of Minor Health), not
  a ring of our own (2026-11-19).
- A place is drafted to its record (the place card the Atlas shows: summary, look, promises, the `source` note's
  replacements and additions); the source place is an asset pool and layout to draw from, and any source
  structure the record does not support is dropped (the Karsh-Naal mine; Jal-Veesa's stone terrace). Jal-Veesa's
  terrace goes and its houses stay (2026-11-19, #80).
- A source place is there to make a place easier to build: the record's "built from" note is a first idea the
  drafter rethinks; places the main quest uses get their closest-match source; a place with no close match is
  built from the whole asset pool, taking only what a source gives cheaply. The allocation is not redone from
  scratch (2026-11-19, #80).
- A Hist pool is always a pool of Hist sap (the sap stage's pool), never plain water; a rootworm stop at a Hist is
  at its sap pool (2026-11-19, #80).
- No place is moved: where a record clashes with the ground, the record changes (Jal-Veesa). Fixes are made at
  the root cause, as one decision that keeps the Atlas, the records, the sources, the story and the quests
  consistent, never symptom by symptom (2026-11-19, #80).
- The main quest is delivered as the owner authored it (main-plot.md and the MN records, Act I above all); places,
  records and sources are fitted to it, with only minor tweaks to the story where a place or the lore cannot carry
  it (2026-11-19, #80).
- A source place may serve several places, each adapted differently so no two feel alike, judged case by case:
  two stilt villages on one stilt-village source can be fine, many places on one source is not, and two mines on
  one source is not when another good mine source fits with light re-authoring (2026-11-19, #80).
- When things must change to fit, change the cheapest thing with the fewest knock-on effects (2026-11-19, #80).
- The terrain and the water are not rebuilt or regenerated in this review (2026-11-19, #80).
- A draft never holds an obviously wrong thing: a piece floating in mid-air, a bridge without two supports, a
  stand-in box where a building's model did not resolve (Helstrom's Xanmeer pyramid); the drafting tools detect
  and refuse them (2026-11-19, #80).
- Every data record ends 100% consistent with every other: the Atlas, each place record in all its parts, the
  sources and their notes, the story overviews, the quests and the drafts (2026-11-19, #80).
- A quest's people and things at a place get first positions in every place draft without being asked, drafted
  as their real records and models, shown in the studio's Quests layer for the owner to move and note
  (2026-11-19, #80).
- A place is drafted by starting from its source place as a connected whole and then reshaping, pruning and
  adding, never from scratch with the source's loose pieces: the modder's arrangement, the connections between
  structures, patrols, daily routines, ownership and the rest of the wiring are carried over where the source has
  them; structures move as whole chunks and are put where our ground matches theirs (2026-11-20, #80).
- A piece is seated by sinking it into the ground; nothing is "extended" to reach it (2026-11-20, #80).
- Place-drafting agents get eyes and hands in the studio's own 3D scene, to look, probe, act step by step, judge
  and experiment as a human designer does; a set of steps becomes an automated pipeline only once it is proven by
  hand, and its output is still checked. The owner will enable an MCP server or pay for a tool or a GPU machine
  where a measured case shows a big difference; no machine is changed before he says so (2026-11-20, #80).
- The place skills become a map and specialised sub-skills, with the map saying when to use which, as the quest
  skills are (2026-11-20, #80).
- Nordic pieces are fine to keep in general: no blanket ban. Use the Tropical Skyrim version where there is one,
  take an easy swap where there is one, and judge case by case; nothing is laboriously replaced when it is nearly
  fine as it is. This replaces decision 0006's "no Nordic element survives" for pieces in places (2026-11-20, #80).
- Not everyone needs a bed and a routine: a place's people are as complete as King of the Murkmire's own places
  are, by type of person and place, and no more (2026-11-20, #80).
- A rootworm does not come up through a Hist's sap pool. Canon (The Argonian Account, book 3) has the traveller
  leave the worm where bubbles rise through mud from an underground stream, red clay marking Gideon's stop. If a
  stop needs a hole in the ground it is made as a local patch of the place, never by regenerating terrain. This
  replaces "a rootworm stop at a Hist is at its sap pool" of 2026-11-19 (2026-11-20, #80).
- Killing a person the main quest cannot go on without shows our version of Morrowind's "thread of prophecy is
  severed" message; the journal never tells the player where to go instead. Heem-Jasa in quest 3 is such a person
  until the player holds the note; after that her death is harmless and the quest goes on by the note, which needs a
  new quest block (a person must live until a stage), proven once by the block test (2026-11-20, #80).
- Helstrom has a Xanmeer at its heart with a hall: the pyramid its source's builders left switched off was not
  meant to be absent. The hall is King of the Murkmire's throne room (the throne wing of Teeth of Sithis Halls),
  stripped, lit and lived-in; Teku-Sul keeps the whole of that hall dark, hostile and gated. Helstrom's record
  changes from "no stone" to "no new stone" (2026-11-20, #80).
- A loading-screen fact is changed to match our world where the two disagree (Blackrose Prison lies a short walk
  east of the city, not a day's march south) (2026-11-20, #80).
- Drafters take many more captures from many more angles during the work, and of every capture ask whether it
  shows what it was meant to or is a capture fault (the subject out of frame, the camera inside a crown or a
  solid); a place is never judged from one or two views, and an apparent absence is checked before it is reported
  (2026-11-20, #80).
- Lighting is not judged or changed from the studio viewer: the game's lighting is different. A place is not
  called too dark or too bright, and lights are not added or removed, on what the viewer shows; what looks wrong
  in light goes to the owner's in-game check (2026-11-20, #80).
- The studio viewer draws no grass or ground cover, by design; the game does. Bare ground, flat ground paint and
  slab-like bare terrain in a capture are not faults of a place (2026-11-20, #80).
- Drafters and the lead also judge a place as the player meets it: walks along set routes at head height, a set
  of looks every few steps (ahead, a little down, a little up, left, right, back, diagonals), up the stairs and
  over the bridges, stitched into strips and read; the same inside every room; with capture failures and route
  planning watched for and mended as the work goes (2026-11-20, #80).
- A place may carry its source's local ground shape with it: the ground inside the place's own footprint may be
  reshaped to what the source stood on (Jal-Veesa: the mound under its Hist), as a local land patch blended into
  our ground at the footprint's edge. Nothing outside the footprint changes, no water line moves, and the world's
  terrain is not regenerated. This amends "terrain is not touched" of 2026-11-19 for place footprints
  (2026-11-21, #80).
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
- The owner has seen the comparison of the two drafting methods (issue #82) and taken the places over to edit in
  the studio himself; the studio shows both drafts of Jal-Veesa side by side as two places (2026-11-21, #80).
- One agent owns a place and works through it iteratively (do, look, do more); a place is not passed between
  many agents. An agent's context compacts itself and a resumed agent keeps its history, so a brief never offers
  running short of room as a reason to stop, and an agent that says its context is full is continued, not replaced
  (owner, 2026-11-21, #80).
- The carried-whole method is the way places are built from here; stale skills, tools, instructions and CLAUDE.md
  lines are tidied to it and what is not used is deleted, leaving a clean set of skills for drafters and planner
  sessions (owner, 2026-11-21, #80).
- The owner can see both drafts of a place in the studio, edit either and choose either: a place may hold named
  variant drafts. He can also see the walking mesh in the studio and change it himself (2026-11-21, #80).
- The lane's source recommendations are applied: Reed-Sill Weir and Karsh-Naal Camp from Ree-An-Wo, Teel-Fen Weir
  from Huluxinoag, Ashgate Landing from the Hjaalmarch military camp with the Imperial barge's ship. Sharing a
  source is governed only by the ruling of 2026-11-19 above (a source may serve several places, each adapted
  differently, judged case by case); nothing may add a rule or tie-break against it (owner, 2026-11-21, #80).
- Where two places share a source, part of each one's hand adaptation is making it its own: different parts of
  the source, a different layout or centre, different added buildings, dressing and people's spots, so that no
  two places feel like clones; the drafter looks at the two side by side before handing over (owner, 2026-11-21,
  #80).
- The build machine stays awake only while it is genuinely busy (a real job or lane working) or while the owner
  has a studio tab open (the studio's own heartbeat); no timer job is run just to hold it awake (owner,
  2026-11-21, #80).
- Place work runs at medium effort (the `place-drafter` agent). The remaining Act I places are drafted by the new
  method in quest order, Ashgate Landing first, then Reed-Sill Weir and on, while the owner edits Jal-Veesa and
  Karsh-Naal Camp in the studio (owner, 2026-11-21, #80).
- Complete consistency is the standing goal and every agent works by it from the start, never finding out at the
  end: place records (every table), lore (canon and extrapolated; a slight deviation where forced), quests, story,
  people and drafted places all agree. What gives way when two disagree, from kept to changed: the main quest's
  sequence, plot and key events and the lore they rest on (main quest above factions); then what can be delivered
  well with the source place and easy, reliable hand work; then cosmetic detail, which is re-authored to fit what
  is built (a record's "light hide tents" over dark source tents becomes "dark hide tents"). Place-record prose is
  the cheapest to change. The rule is docs/design/consistency.md, named in CLAUDE.md (owner, 2026-11-21, #80).
- Decided by the lane, for the owner to see (2026-11-21, #80, "one home"): every checker rule is sorted in
  docs/design/consistency-rules.md. Few facts were really stored twice: a place's region and on_water are already
  derived from the map at build, and its region, culture and symbol are database keys, so the rules re-checking
  those keys and the map page's copy of the records were removed (the Atlas freshness check covers the page).
  Population stays the record's estimate that drafts deliver (0040), not a count of drafted people; prose restating
  a fact keeps its check. Names stay plain text in quests: only 3 places and 4 people were ever renamed.
- The owner will look at and edit all six Act I places in the studio on 2026-11-22; Jal-Veesa and Karsh-Naal Camp
  are finished by agents first, with the other four (owner, 2026-11-21, #80).
- A place is not done until it has been walked: a full walk-through with every issue recorded; the issues fixed;
  only the views that showed them recaptured, and again, until none is left; then one more full walk to see that
  no fix broke something else; and so on until a full walk is clean, or until an issue has stopped moving after
  several rounds, when it goes to the owner. Read lean: faults, strips and map first; full size only where doubtful
  and at doors, stairs, bridge ends and quest spots (owner, 2026-11-21, #80).
- Every fact has one home and everything else refers to it or is derived from it: where the checker compares two
  copies of a fact, the better fix is to stop storing one. An audit of the checker's rules on this follows the
  Act I places; no schema changes before the owner sees it (owner's question and the lead's answer, 2026-11-21).
- A fault passed to the owner is explained in plain English (what is wrong, as a player would see it, and what
  was tried) and says precisely where to look: the place, the thing by its name, where it stands (which house or
  landmark it is beside and on which side), and the capture that shows it, so he can go straight to it in the
  studio (owner, 2026-11-21, #80).
- Files the tools leave uncommitted are the lead's to handle, never the owner's (2026-11-21, #80).
- Before a place is built from its source, the drafter looks at the source as a place and judges it against the
  record: what of it is useful; how much of its ground to bring over, if any (the whole relief, only a
  structure's own platform, or none); and, where too little of it is useful, takes a better source. These are the
  drafter's judgement calls (2026-11-21, #80).
- A source place is adapted to our place's kind: what does not make sense for ours (mines, docks, landings and
  the like, by the place record) is taken out, relabelled to a use that fits, or moved to where it does make
  sense; adapt, relabel, prune, add (2026-11-21, #80; restating 2026-11-20). So Jal-Veesa, which its record puts
  on dry mud banks beside a Hist pool with its boats at the creek, gets no lagoon: the lead's call to restore the
  source's lagoon as placed water was withdrawn the same hour.
- Decided by the lead, for the owner to confirm (2026-11-21, #80): on carried ground a source piece is dropped
  for water only if it would stand in our water with no ground of ours for it; a piece whose own carried ground
  lies under it is kept (the old rule had dropped 22 landing pieces at Jal-Veesa, the Smithy's porch posts among
  them). The hatchery gland at Jal-Veesa gets no sap pool: the hatchery's steam pool is at its foot and there is
  no open level ground. Helstrom's place work runs alone, after the tool lanes, because its viewer is too slow
  beside them.
- Decided by the lead while the owner was away, for him to confirm (2026-11-21, #80): we do not bring a source's
  pond with its ground (a dock that leads somewhere is seated on our ground; what only made sense in water is
  dropped or moved to our real water); a unit's flag that faithfully copies the source's own arrangement is
  accepted with its reason where it reads as built; Jal-Veesa's Hist stands on a rocky rise where no spot at the
  trunk is open and level, so its sap pool is placed by hand at the foot of the rise where the town looks onto it,
  the tree's lowest roots reaching down to it, and does not surround the trunk; a player's-walk tour is filmed at
  960 by 720.
- The lead reflects periodically on the approach to place drafting, whether it is making progress and whether
  another approach would do better, and may change method on his own judgement (2026-11-20, #80).
- A place's layout is planned properly: every structure is seated and sunk by the amount it needs for the place to
  work and look as we want, decided for the layout as a whole; there is no blanket rule of sinking houses until
  their decks are low, nor of keeping the source's heights (2026-11-20, #80).
- Whenever a fault in a draft is fixed, the tools and skills are changed so that kind of fault cannot be handed
  over again (2026-11-20, #80).
- Climb anything big enough, Breath of the Wild style, through FreeClimb (2026-11-01).
- Parry, riposte and backstab are what the owner called souls-like (2026-10-29); the collection is used out of
  the box first, and that ruling is revisited only if the owner misses them.
- 2026-11-24 (#93, new art, in session; binding only if the "no art" rule is relaxed, #94): the simplest models to make
  are ones that reuse existing animations and behaviour: a new model held the same way as an existing sword, mace or
  hammer that "acts like" it. Where a weapon type (pike, halberd, spear and the like) exists in Animated Armoury or
  another of our sources, its animations are taken as good, and our own version of that type copies that record and
  swaps the model. Anything we make must look like part of the same game while being its own thing, by a hierarchy:
  the whole game first; then each culture, region or faction distinct from the others and consistent within; then
  levels below that ([the proposal](research/new-art/PROPOSAL.md), sections 4 and 5). A search for mods covers both
  Skyrim games on Nexus and description text, never names of the Special Edition alone (GKB Green Trees was missed).
- 2026-11-24 (#93/#94, new art, in session, later the same day; binding only if the "no art" rule is relaxed): plan 3D
  work for agents working BY HAND with eyes (placing, editing, moving, inspecting from several angles with the camera
  tied to coordinates, distance and framing), never shrunk to what a blind script can do; be ambitious on buildings:
  generated exteriors finished by hand, matching interior shells textured and hand-dressed, hand-designed
  snap-together kits, or both; multi-floor interiors need stair kits agents can use reliably. Skyrim does not cut door
  and window openings: they are added meshes and paint, and most interiors are reached by activating a door, window or
  other entrance that teleports. All gear must be usable by all ten playable races and the body and head shapes of
  character creation. The province is not only Argonian: Imperial remnants and their infrastructure, ruins of
  different eras, Dunmer culture and architecture and more, each looking tropicalised, overgrown or kept according to
  its place, age and upkeep ([the proposal](research/new-art/PROPOSAL.md)).
- 2026-11-24 (#93/#94, new art, in session, evening; the making rules bind only if the "no art" rule is relaxed): never
  rebuild what exists: before anything is called missing, be properly sure what we already hold, have composed from
  held pieces, or can get, by searching record names as well as files and by looking (grave-stakes, cattails, weirs
  and native boats were all wrongly called missing). Every model is both measured and visually inspected at every
  stage (generation, with a throw-away and a new prompt where needed; editing; clean-up; interior planning;
  placement), and the skills for those stages are built up and refined as the place skills are. Clean-up removes stray
  vertices and messy mesh and cuts the triangle count without losing the look. Bigger things are generated from a
  reference and their textures redone by hand, not hand-crafted whole. Placing, snapping and any use of a model is
  from its actual precise geometry, never bounding boxes. A new building's door is part of its mesh as generated, with
  an invisible plate over it carrying the prompt; the door need not animate. In a new place draft the source is brought
  in whole and our own buildings are swapped in at the adapting stage. Sources that contradict the lore are corrected
  to better matches (shared sources allowed). Agents hand-dressing rooms must not scatter things about the floor:
  follow a written method ([the proposal](research/new-art/PROPOSAL.md)).
- 2026-11-24 (#93/#94, in session): the owner asked for one quick test piece under the standing "no art" rule: the
  simplest thing we could make, put in a new asset explorer page for him to inspect in 3D, the page to grow into a
  general explorer of our asset work with feedback notes for agents on specific spots. A dugout canoe was agreed. This
  permits that one piece and the page; it is not the ruling on #94.
- 2026-11-24 (#93/#94, in session, after the first three examples): the shafts of halberds and similar long weapons are
  custom too, not a plain made-by-script pole. The loose things scattered about at Ashgate Landing's exterior (reed
  bundles and others, which he moved by hand) are the "floor scatter" fault; it is a row in skill-fixes.
- 2026-11-24 (#94, the owner's reply on the new-art plan): the three examples cost $7.07, too much; work out the
  cheapest route to the full amount at the quality needed, within about $90 (a month of Tripo's Max plan, $90 of Fal
  credits, or something else), with a few-dollar experiment that compares options and extrapolates to scale. The door
  is marked by the agent by hand, not found by a tool. Long-weapon shafts are generated, or made, so the head seats
  cleanly in a socket: two pieces are fine if they read as made to fit. The rule for references is "no moving parts":
  nothing the player would expect to move on its own (a dangling rope or string, a tassel); a coiled or taut rope is
  fine. King of the Murkmire is used as planned, no message to its author; reconfirm only if we ever publish. Swapping
  one plant for another across the province is allowed and is not a terrain rebuild; the terrain is never redone;
  never place BM&V's bamboo (it came out an artificial turquoise); be cautious, keep the regions' distinctive ground
  cover, no big overhauls. Obsidian: the Xanmeer weapons for everything they cover, the glass recolours only for gaps.
  The studio's agent actions (grid snap, piece palette, stairs, placing by relation) are for the owner to use in the
  studio as well. Blender work is batched: an agent keeps one session open and works many things in it.
- 2026-11-24 (#94, new art, in session, afternoon): from his look at the cost experiment, Tripo H3.1 is clearly the
  best on all three test models (canoe, hut, glaive) and gives the best textures; the shared repeating materials do
  not look as good, so the generator's texture is kept and consistency is got another way. The proposal's "things
  genuinely missing" track goes after the plants and the Black Marsh treatment tracks, so the no-new-art tracks run
  first as a minimal option. The order of work: use the full breadth of what we hold (the looked-at index), source
  the extras, then review the genuine gaps, then rewrite the proposal whole from that state, restructured round what
  he needs to know and the decision he is taking, with costs and the quickest, best-value wins first. Ask about
  Meshy as well as Tripo. The asset explorer is tidied: less on the page, the missing versions made (the hut with
  its door marked by hand, the glaive with grip, wear and end caps), a Meshy example, the person at true scale.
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
  be heard. A city or town's music plays in every cell its footprint circle touches, so it can begin up to one cell
  (about 58 metres) before the edge of the town. The soundscape uses the sound records of Skyrim and the mods we
  already load wherever they fit, and new sounds made with Fal only for what they lack: far creature calls and the
  alarm calls. Alarm calls are built from records alone. The animals' call plays from the predator's side, and each
  predator gives it at most once every 40 seconds. If the owner hears no alarm call in game, one setting
  (ANW_AlarmCallScript to 1) switches to a small script that plays the same calls, with no rebuild. Regions whose
  animals include no birds (Aunike Ridge, for example) have no bird layer.

- **2026-11-29, new art (decided by the lead, for the owner to confirm, #108).** Generated buildings are cut no lower
  than 30,000 triangles where they are looked at closely (the hut's 14,000 cut flattened its roots), and every
  generated texture is upscaled four times by Real-ESRGAN as a standard step (about a cent); long weapons are
  generated whole from one reference laid on the diagonal of a square picture, the hand-made shaft route set aside;
  the pieces drafting places most (lanterns, bedrolls, beds, baskets) are swapped to held pieces, not made. The
  programme itself, the Root-Folk houses and the record rewrites wait on his reply
  ([PROPOSAL](research/new-art/PROPOSAL.md)).

- **2026-11-29, Helstrom as a city (decided by the lead, for the owner to confirm, #108).** The world's road through
  the west districts is Helstrom's main street, as in Skyrim's towns, and it goes on as the Hist Road to the Hist
  Square. The old walks' trunk is the narrower Market Street. The East Causeway brings the three roads that meet
  north-east of the city in over a rope bridge. Each way in is marked by carved totems, Xanmeer banners and a lamp post.
  The main streets and the lanes are painted, because a city whose streets cannot be seen is a plain visible fault
  under the "least ground repainting" ruling. Six houses that stood on the world road's painted bed were moved off it
  to front the road, and eight cave rocks lying on it were taken away. Fourteen houses that shared one copied room
  each now have a home of their own from King of the Murkmire, chosen for who lives there. Nesh-Deeka's house keeps
  the source's room because its quest spots stand in it. Every bed has no fur: the graded beds go by the sleepers'
  wealth, with cloth mats for the rest of each household.

## Writing

- 2026-11-29, decided by the lead, for the owner to confirm (#108): the old version's quests set in Black Marsh &
  Valenwood's own world (MQ01, LQ25, LQ30, BC01 to BC03), its people's written lines, its opening on the barge and
  our records in its world are no longer built into the game; their story records are kept, so the change can be
  undone. A new game always starts in the new world. Black Marsh & Valenwood stays loaded as a mod our places take
  pieces from, with its own openings switched off.
- 2026-11-29, decided by the lead, for the owner to confirm (#108): the skill talk-write now writes the general
  dialogue of everyone in a drafted place of the new world, and the place skills send a place to it after its
  people and stock. Each person's brief is made from the place's own records (its people, the place record, its
  region and culture, the quests there), and each fact of the place is given to one person to tell, spread across
  the people, with the others pointing to them. The two old tools that only read Black Marsh & Valenwood's own
  people were deleted; their rules live on in the new tool. No skill was removed.
- Lines read as if they were Morrowind's, adapted to Black Marsh; the old written lines are not models.
- No personification, no verbless fragments, no dangling modifiers, nothing opaque to the player; British
  punctuation; held-back information says so; banned constructions live in `dialogue-write/bans.yaml`.
- Speakers and players may be any of the ten races; address and manner vary by player race, faction and rank.
- Quests, places, dialogue, characters and facts are consistent first time, by how they are written.
- Every world, people and quest call cites the lore dossiers (`story/lore/`) or the extrapolation (0032).
- 2026-11-06: the whole of the soulslike collection xyf1u3 is in the stack, Nordic-themed parts included ("I want
  the full mod stack from that collection in, even if there are some nordic themed elements"); decision 0006 item 4.
- 2026-11-06: reviewers return every finding they need, no cap in any round; the 3NF story database is the single
  source of truth.
- 2026-11-06: owner-facing writing assumes no context: every name explained, full sentences, no shorthand.
- 2026-11-06 (#51): TrueHUD's player bars on (done, fbdff408). Add Rim Parry And Execution and Elden Parry.
  GameSir layout like Dark Souls: B dodge and sprint, LB block, RB light attack, RT heavy or power attack, LB+RB
  parry then RB riposte (Rim Parry And Execution), LT shouts, the Tween menu on d-pad left or right; RB pressed
  during a dodge queues the attack for straight after it.
- 2026-11-06 (#51): Precision (Nexus 72347) goes into the stack. On the attack queued after a dodge the owner wrote
  "*make* the dodge mod support it" and "Writing our own skse code absolutely should not be ruled out by our build
  rules, I want to rule that in, make that change now". Our own SKSE plugin is allowed where no mod, record or
  script does the job (CLAUDE.md and PLAN §6 changed the same day).
- 2026-11-06 (#50): every quest uses named Skyrim skills (One-Handed, Two-Handed, Archery, Block, Destruction,
  Alteration, Illusion, Conjuration, Restoration, Alchemy, Sneak, Lockpicking, Pickpocket, Speech, Mysticism, plus
  climbing and swimming), and names which. Every main quest offers at least two ways through, each with different
  named skills, so different builds can finish it. Faction quests are tied to the faction's own skills ("for
  consistency and immersion").
- 2026-11-06 (#53): you can run with a weapon drawn (Arena Movement's faster variant). Explicit permission to
  override the safety check to install the attack-queue plugin. Swimming and climbing are not skills: they do not
  count as skills in quest writing.
- 2026-11-07 (walk feedback): never disable, rewrite or toggle the build VM's CloudWatch idle-stop alarm (the owner's
  `idle-stop-build-machine`: CPU at or under 3% for 6 periods of 5 minutes); for longer waits keep the CPU above 3%
  instead. The g4dn on-demand machine is the play machine from now on; retire the g6 spot and every snapshot, image
  and volume no longer needed. Every BM&V person must be talkable: a light backstory grounded in their place,
  profession and spot, their own set of topics (some shared) that are all true in the world (places and how to get
  there, nearby danger, rumours that lead to quests, loot spots, local ingredients, and more), written with the
  dialogue writer. Enemies and the player must stagger when hit: use the stack's poise mod if it has one, else add
  Nexus SSE mods 74032 and 72653 with all their requirements. Standing still, a dodge tap is a backstep (hop back),
  not a backward roll. An attack pressed during a roll fires when the roll ends.
- 2026-11-07: the g4dn's $0.80 an hour is fine: play is about 20 hours a month at most, not 50; the play machine
  must stop itself when the owner is not playing (its 15-minute idle stop stays on).
- 2026-11-08 (walk-2 feedback, tmp/walk-2-feedback.md): TrueHUD's new-game defaults are the mod's own except display
  criteria "dynamic" for all three player bars, hide vanilla bars on, bar width 150 (minimum 50, maximum 500), scale
  bars on, player widget anchor X 0.045 and Y 0.105. The player's health does not regenerate; magicka and stamina do.
  The compass is back on (the owner needs it to follow directions). A weapon drawn runs at the normal run speed, not a
  fast walk. Elden Parry's window is widened again (hard, not impossible, over the stream). A standing dodge is one
  backstep, not two (unless that is the mod's own clip). Magistrate's Levitate (Nexus SSE 24695) goes into the stack
  and its Levitate spell into the starting Magic menu. Talk: each person needs their own personality and their own
  knowledge, written into the speaker brief so the dialogue writer flavours their lines. The next walk re-tests only the blocks still unproved, not the
  whole test quest.
- 2026-11-08 (after walk-2 fixes): Backstab must actually work, not be explained. The standing backstep
  goes about half as far: the first of its two pushes, by trimming Dynamic Dodge's clip (the owner checked its
  permissions: customising is allowed) or by a shorter backstep clip, whichever is better. A lore fact said by two
  or three people is fine. The "New Order" soldiers' lines must be consistent with our lore, as everything must.

- 2026-11-08 (walk-3 feedback, tmp/walk-3-feedback.md; ticks in docs/owner-walk-checks.md, e570c531): passed: no
  health regen, compass, drawn-weapon run, Levitate, the parry window, block checks A to D. The standing backstep: cut the clip itself at the end of the first push (holding the
  keys while the clip plays whole "looks stupid"). TrueHUD: start from the Player Widget's "Combined" preset, then
  apply the owner's tweaks (Dynamic for the three bars, hide vanilla bars, width 150, min 50, max 500, scale bars,
  anchor X 0.045, Y 0.105). "Block Test, the end" shows "completed" but is missing from the journal's completed
  list (Block Test is there; Stats count 2). Directions are Morrowind's: a route by real landmarks taken from the
  world (follow the shore, swim to the island, take the path north, on your left a ...), varied by person and
  context; paces and a compass point only where the place is close. "My friend" at most once or twice a person, and
  friendly address only where the person's standing with the player warrants it. The
  backstab is Dark Souls': stand behind someone, locked on or not, and a normal attack does Rim Parry's backstab and
  execution. Skyrim's normal game music is on for now (Argonia music later). Walk checks: ticked checks stay where they are as the record; add the fewest checks that prove the
  change; the owner reports problems in the session.
- 2026-11-08 (new worldspace, nw-01, in session): the new worldspace runs in parallel with the BM&V work
  (docs/phases/). Project Tamriel's Black Marsh map, its regions map and the Hammerfell/High Rock
  key are public domain and are kept in the repo (newworld/sources/maps/), since they are the base the world is built
  from.
- 2026-11-08 (new worldspace, nw-02, in session): the phase is delivered including the LOD (the brief had it after
  the owner's walk; the owner changed this the same day). The goal is reached when the world, its LOD and the
  in-game world map are deployed and the owner's walk check is posted. The owner's edits to the plan (nw-02's brief,
  the README's lessons and the permission to use every mod named in the new-worldspace plan, nw-03's additions, the
  CLAUDE.md rule on updating skills after verified feedback) are committed as written.
- 2026-11-08 (walk-4 feedback, tmp/walk-4-feedback.md, in session): personification is banned in all dialogue (an
  inanimate thing doing a person's act: "the roll adds months", "the hold heard you"); every line we have is swept for
  it. The standing backstep becomes Skyrim's own vanilla backstep, not the truncated
  Dynamic Dodge clip. TrueHUD's Combined preset did not reach the game: apply it. The backstab gave the stagger but
  not the execution or its damage: make the execution play.
- 2026-11-08 (nw-02, in session): the old pipeline never fully fixed hard texture edges (it did fix the bare pebble
  swathes), so the new world's texturing proves edges gone by measurement and by looking at close crops. Water
  classification faults: closed little bodies classed as stream must be swamp, marsh or pond; a closed larger body
  is one congruent marsh, not part marsh and part stream; river stretches are never blackwater swamp; flow directions were mostly wrong (downstream along each channel to its
  outlet, from the channel graph, never across a channel or reversing mid-channel; a flowing channel may run into a still body, where its flow stops, and
  flow starts again where a channel leaves it). Fixed at the
  method's root and checked by a visual loop over the map in chunks until it reads sensibly.
- 2026-11-08 (nw-02, in session): King of the Murkmire, Tropical Skyrim, Depths of Skyrim and the other world-asset
  mods are asset dependencies of the new world's plugin, not active plugins: their meshes and textures are laid,
  their plugins stay off, and ArgoniaNewWorld.esm carries its own copies of the base records it uses (never mastering
  them).
- 2026-11-08 (in session): the personification ban goes into the dialogue skills now, without waiting for the owner's
  next walk; the owner is changing CLAUDE.md's rule on when skills are updated.
- 2026-11-09 (new-world feedback, tmp/new-world-feedback-2026-11-09.md, in session): every place promises only
  what Skyrim's own systems can deliver (a "strong current" is not something the game does), and every place gets a
  field for what it gives the player: hard gameplay, not local colour, drawn from the full range Skyrim's places
  give (fast travel, traders and specialist traders, smithing, crafting, cooking, enchanting, alchemy, spells,
  trainers, combat always paired with a reward in proportion to its difficulty, shrine blessings, rare ingredients
  and materials, treasure and so on; quests and factions left out for now). A place can give several kinds, and
  several of each. No purely invented place: every AGENT_INVENTED place is re-derived from the lore by logical
  extrapolation (neighbouring provinces may be drawn on, e.g. wrecks from Morrowind, Cyrodiil, Elsweyr or Valenwood,
  with a reason), and all extrapolation is one consistent story and timeline. Ledgers, rolls, tallies and the like
  are cut to a few, in vocabulary Black Marsh's own lore uses; all place data is reviewed and edited.
  Water: streams in the north that flow inland are reversed; flow follows each channel's curved course downstream
  toward the sea (even where it ends in a still body); a channel with no continuous water surface to the sea cannot
  be a stream or river and is a still kind. The owner's atlas edits (saved 2026-11-09, "update-2026-11-09b") are kept;
  the small stream fringes on the edges of bodies the owner made swamp or marsh become that body's kind; round
  Helstrom only the widest river courses stay river and the rest become green marsh. The terrain honours each
  place's terrain needs (islets for places in lakes). Then the terrain, the plants and the LOD are rebuilt and
  deployed for the owner's first walk or fly, posted as an update to issue #56, and the atlas updated.
  Six mods are asset and source-place dependencies only (never active plugins), for Dunmer, shanty and Ashlander
  places in the new world: Dunmer Settlements of Solstheim (Nexus 33751), Dawn of Grey Quarter expansion
  overhaul (71162), Project AHO (15996), Nexus 180133 (a Dunmer village), Ashlander camp New Zainab (14229), and
  Journey to Baan Mular and Morrowind (114518). Updating skills from feedback gets one consistent system, written
  into CLAUDE.md. On the desktop keyboard, dodge and sprint move from Alt to Space, and jump moves to Shift, on both
  cards (BM&V and New World).
- 2026-11-09 (in session): the atlas's water layer may look blobby, but in the game all water is one continuous
  connected surface at one level, and the seams between water areas, kinds and colours are smooth and gradual, never
  hard edges or gaps (a cell's water type changes only through a blend of neighbouring types, measured off game).
- 2026-11-09 (in session): on ledgers, tallies and the like it is the theme as well as the word: Black Marsh is not
  a bureaucratic place, and the player's play should not revolve round ledgers and documents. Concepts built on
  records, registers, counts and papers are reworked into Argonian life (the Hist, eggs, trade by water, raiding,
  ruins, beasts, kin, memory carried in speech and carving), keeping a few where a document is natural (an outsider's
  papers). The rework stays faithful to canon and to the one extrapolation spine, history and faith above all: a fact other places rely on is kept and only the way it is carried changes.
- 2026-11-09 (in session, the nw-03 interview): the place builder and the studio.
  **Scope.** The whole of nw-03 is built in one overnight run, with no core-first trial: the studio at a URL, the
  first draft of Helstrom loaded beside BM&V's Helstrom, the place-builder skill, the edits-to-lessons agent, and
  both interim save-and-load and save-and-finalise proven end to end. Everything is delivered; nothing is left
  for a later pass. Nothing is deployed to the play machine until after the owner's nw-02 walk.
  **Built for every place.** The tooling is built from the ground up for any place seeded on any source place;
  Helstrom on BM&V's Helstrom is only the first.
  **Real ground and plants.** The draft and the studio use the real current in-game world: heights, water level,
  trees, plants, ground cover and scatter are read from the built game file, checked identical to the deployed
  one. The draft seats every placed thing correctly in or on the terrain. The agent clears vegetation as
  appropriate while drafting; the owner can clear more and un-clear in the studio. The owner's terrain edits
  finalise into the land records that are then deployed.
  **Extent.** All of BM&V's Helstrom at its true size, landing included, the landing on our real riverbank. The
  layout is adapted to fit our terrain wherever possible; a land patch is the last resort. Our record's radius
  is corrected to what was built.
  **People.** Every service person our place record promises, working, with a bed and a routine; guards and a
  crime faction; residents only up to the bed count of the copied homes; each of the nine houses its own
  interior; placeholder names until nw-05; no talk beyond services.
  **Hosting.** The studio is drawn in the tablet's browser and served from the build machine behind the owner's
  Cloudflare login; the machine stays awake while a studio tab is open. AWS going over $100 in November 2026 is
  accepted for this (estimate $130 to $160).
  **Interiors.** Open in the studio from the first night with the same tools; routines run unbroken from street
  to room.
  **Finalise.** One tap runs record, build, learn and report unattended. Lessons from fault edits land in the
  skill as their own revertible commit; taste edits never become rules.
  **The phase file.** The owner's wording in a phase plan is preserved; agents add below it, never rewrite it.
- 2026-11-10 (in session): the commit guard. When `tooling/lane_commit.sh` refuses a commit as undoing recent work
  and the change is deliberate (a redraft's own output, files of a room the drafter dropped, the owner's finalised
  edits), the agent uses `LANE_ALLOW_REVERT=1` or commits the deletion itself; the owner is not asked to run it.
- 2026-11-10 (in session): the studio and the review. No "worth a look" list: the fault is fixed instead. No timing
  or frame-rate measurements on the build machine. Nothing already proven is tested again, and a test that is
  itself wrong or tests nothing the owner needs is fixed or removed, not satisfied. The lead reviews the code of
  the drafter, the builder and the studio itself, not through subagents, and keeps the skills current with what
  the review finds. A session with a goal never idles waiting on the owner.
- 2026-11-10 (in session, later): lanes and models. The lead plans and orchestrates; work goes to lanes and
  subagents again. Delivery lanes run on Opus 5.5 at medium effort; code-review lanes are forced to Fable 5.2 at
  medium effort.
- 2026-11-10 (in session, later): the studio draws exactly what will be in the game. People's routes are found on
  the built place's own walking mesh; streets, patrols and door arrivals lie on the built walkable network; nothing
  the game does not draw (editor markers, effect shells) is drawn; everything placed shows at any zoom; the owner
  leaves notes for the agent in the studio, about the place or about selected things; the Atlas opens inside the
  studio from the built page, with no copied code.
- 2026-11-10 (in session, later): stocking is part of nw-03 (building Helstrom "in its entirety"), as its own
  skill `place-stock`. Set dressing stays as the source has it; anything more significant is authored on purpose
  from who owns it, what and where the container is, and the place's record; no random loot, nothing levelled.
  Value, level and strength are derived on one fixed scale (danger of the ground, the place's facts, the owner,
  security, effort, provenance; cities are safe ground with costly things hard to steal). Every promise of the
  place record is delivered, or the record is edited case by case with a reason, never as a way out. Contents are
  editable in the studio, optionally. The full text is in the nw-03 phase file.
- 2026-11-10 (in session, later): light identities (name, household, trade, wealth, a line or two of backstory; no
  dialogue) are brought forward into nw-03 for Helstrom's people, before stocking; nw-05 may recast anyone. The
  stocking lane is delivered now.
- 2026-11-10 (in session, evening): the owner's own text ranks above agent text. A note or reason the owner writes
  in the studio is stored at an owner statement tier above anything an agent wrote, and an agent's later pass
  never overwrites it. World facts of people, economy and stock live in the database in third normal form from
  the start, populated more fully later (nw-05). The landing's walkability lane moves to Fable 5.2 at medium
  effort. The skills are brought up to date with every outstanding improvement.
- 2026-11-10 (in session, evening): travel. Fast travel from the map will be removed in time (not yet), so no
  place promises it. The place records' fast-travel promises are rewritten as promises about the travel network
  (boat, coach, rootworm), authored sensibly place by place, and delivered by the place build as a service.
- 2026-11-10 (in session, evening): Helstrom's stock and record. (1) The drowned Third Era villages and their
  boat-robbers come out of Helstrom's record. A city has no hostile occupants unless it has dungeon-like interiors
  (a dangerous cellar, a sewer); no extra place, such as a whole village, sits inside a city's own extent. (2) The
  levy wears BM&V's Argonian guard armour. (3) The smith carries and sells Argonian sword and armour: Helstrom is
  the capital city and has good things. (4) The owner's statement tier ranks top, above canon.
- 2026-11-10 (walk 5, `tmp/walk-5-feedback-2026-11-10.md`): too many people early on repeat each other (everyone in
  the hold, and Buys-The-Months, on months added for food): the dialogue writer skill must be context aware, so
  that several conversations in one space are written first time without repeating each other, the opening act's
  flow above all.
- 2026-11-10 (in session, evening): Nordic pieces. "don't worry so much about the nordic elements, e.g. the
  sconces. as long as our source places are the mods + tropical skyrim we should be OK." A piece a source place
  itself uses, from its own mods or Tropical Skyrim, is accepted as it comes; it is not reviewed by look or
  replaced. (The lead's reading: decision 0006 still governs what we add from elsewhere.)
- 2026-11-10 (in session, evening): the studio. A day and night view that approximates the game's lighting in
  both states, without shadows, so the owner can judge whether a place is lit enough and add or remove lights and
  see the effect. Notes are part of editing: the owner changes one thing or several and leaves one note for the
  agent about them, smoothly, without a separate step.
- 2026-11-10 (in session, night): redrafts. A whole place is never redrafted to change one part of it. What needs
  changing is changed and the rest is kept; a whole redraft only when a narrow change truly cannot be correct.
- 2026-11-10 (in session, night): the narrow-change rule stands for all future work, and the owner's edits made
  in the studio are applied the same way: only what the edit touches changes, and no later draft step regenerates
  over a place the owner has edited. The rule is a line in CLAUDE.md.
- 2026-11-10 (in session, night): the AWS limit is $150 a month, up from $100 (decision 0008 amended).
- 2026-11-10 (issue #60, the owner's reply): A, the fights removed from small settlements are restored as
  encounters near the place. B, a friendly place's goods are capped by its wealth as well as by the land round it.
  C, Helstrom stays in wealth band 4. D, the studio needs no shadows; in the game there is no cap on
  shadow-casting lights: each room keeps the source's own. E, vanilla Nordic pieces a source place's own room
  uses are accepted. F, the travel network stands as built.
- 2026-11-10 (in session, night): law. A native Argonian place has no jail (the lore: the Owing, no cell). The
  Owing is the playable sentence: the game's jail mechanism re-dressed as days of work, no cell. Capital
  punishment is part of native law: a person who resists arrest is fought to the death by the guards. The studio
  shows a kept invisible wall as a faint box when selecting, as it shows lights.
- 2026-11-11 (in session, morning): the LOD is built for our worldspace only (ArgoniaBlackMarsh), never for any
  other world in the load order. Each LOD run is checked for it: xLODGen's world list, DynDOLOD's preset and the
  folders and logs each tool writes.
- 2026-11-11 (in session, morning, before leaving the session unattended): (1) Far-off shapes (LOD models) for the
  placed things that have none and are too heavy to draw far off as they are (fallen logs, stumps, boulders): "how
  simple would it be to just make these too, in whatever is the most Skyrim native way that you can do? ... If
  there's a known simple and reliable way then just do it please." So a lighter far-off model derived from a
  placed model is allowed where a known, simple and reliable way exists (the lead's reading: this is a derived
  build output like the rest of the LOD, generated on the machines and never committed; it is the one exception to
  "we make no art"). (2) Parallelism wherever sensible. (3) Everything rerunnable must be right first time: clean
  recipe skills are written and maintained for whatever of this work agents will need again (the object and tree
  LOD will be rebuilt after places are built). (4) Long jobs run once: every check that can be made before a long
  job is made before it, and what it finds is fixed and checked again first; checks are not a formality. (5) Break
  bad patterns and going round in circles when found.
- 2026-11-11 (in session, morning): the skills for rebuilding the world and its LOD say plainly to run only what
  needs to be run: nothing that has not changed, or is already right, is regenerated. Each recipe names, for each
  kind of change, the stages it makes stale and the stages it leaves alone.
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
  able to edit plants without having to regenerate/re-place all of them (e.g. if I remove a tree or move a rock in
  the studio it would be madness to re-place everything else)." An owner's edit of a placed thing in the world
  (remove, move, add) is its own record applied over the placement; it never re-places anything else, and a
  rebuild after it redoes only what that thing touches.
- 2026-11-12 (in session, nw-03b and nw-04): (a) the owner needs a way into the new world from a phone with the
  game pad alone, "whatever is simplest/easiest to deliver"; (b) a delivery must not leave the owner sitting
  through Community Shaders' "compiling shaders" again: the cache is kept per card, archived, and proved complete
  at the end of a deploy; (c) the grey untextured grass at ArgoniaNWStart: "find all cases (could be others beyond
  this type) and fix"; groundcover changes are allowed for that fix ("I can rule back in groundcover changes for
  dealing with that issue"); terrain, trees, scatter placement and LOD stay untouched in nw-03b; (d) hostile NPC
  bands are "widely varied (in a lore consistent way) in terms of appearance and gear", gear quality and value by
  danger band and by who they are (the owner's edit of the phase file).
- 2026-11-12 (in session, nw-04 check #64): (a) "yes happy with nordic layouts as the base (they get adapted to
  our land anyway)": Skyrim's towns stay layout sources for our places; the call is dropped from the sources page;
  (b) "yes please source more ruin mods to mine. please do the same for any other bad gaps as well (e.g. the
  villages that got mapped to shrines)": every kind whose allocated sources are of another kind or culture, or
  score low, gets more sources, first by mining what we hold more finely, then by new mods taken as layout
  sources and asset dependencies the player downloads (never redistributed).
- 2026-11-12 (in session, nw-04 calls, issue #64): Skyrim's Nordic towns are accepted as layout sources ("they
  get adapted to our land anyway"); more mods are sourced and mined for ruins and "any other bad gaps as well (e.g.
  the villages that got mapped to shrines)". Sourcing mods is the lane's own job: "I do not want to be just
  presented with a list of mods to download at the end"; a gap is reported only after a proper search ("Improve
  your search ability").
- 2026-11-12 (in session, regional distinctiveness): after the walk of the new world the regions "still don't feel
  that different to each other". The owner asked for all of the lead's levers (sound, music, a wider air, water
  look, ground-cover colour, small signature things, creatures), planned in nw-03b's "Regional distinctiveness"
  section and delivered. Music: "our own versions of every Morrowind track, using Suno to adapt them to our Black
  Marsh game theme", consistent as one soundtrack yet distinct. Unmet creatures: "do a loop of reauthoring &
  searching & sourcing until you have a broad enough set of creatures meeting all the requirements".
- 2026-11-12 (in session, music, issue #65): the owner wants the actual Morrowind tracks as the base ("use the
  actual track as the base ... recreate the same motifs/harmonies/etc but with new instruments"). The agent
  declined to generate music that recreates Morrowind's compositions; it delivers an original soundtrack to the
  same roles, and a music system with one named slot per role and a drop-in folder, so any file the owner makes
  himself replaces a piece without a code change.
- 2026-11-12 (in session, creature mods of lanes C and D3): "I have checked and we have permission to use them in
  this way if we don't ship their assets directly and we make their mods dependencies for ours." Recorded on each of
  the eighteen creature mods' rows in mods/sourcing-register.json (`permission`, `permission_condition`). Before
  release the creature mods' plugins become real masters of our world file rather than record copies (owed in
  docs/archive/5-scale.md).
- 2026-11-12 (in session, nw-03b music and lanterns): (a) discovery sting: "Let's just use Skyrim's for now": in the
  new world discovering a place plays Skyrim's own discovery music (our discovery override removed from
  NewWorldMusic.cs and music/records.json; the slot stays in the pack unused); the death sting is ours and approved;
  the level-up sting is recut from the owner's own Overture. (b) Wild Hist lanterns stay only near places ("they are
  presumably placed there by people"): within 2 cells of a place in Murkwood, as built.
- 2026-11-12 (in session, evening): stings: the death sting is approved; discovering a place plays Skyrim's own
  sting for now; the level-up sting is cut from the owner's own Overture, at about the length of Skyrim's level-up
  sting (measured, not guessed). Hist lanterns hang only near places ("they are presumably placed there by
  people"); Helstrom gets its lanterns now, and Helstrom is deployed only "after I have done my editing and feedback
  on the draft in the studio".
- 2026-11-12 (evening, nw-03b music): the discovery sting is ours again (slot sting-discovery, recut to its first 4 s
  with a fade ending near 7 s), reversing (a) above: our override of the four discovery music types is restored. The
  level-up follows Skyrim's two parts: the UI sound UILevelUp plays our 8 s sting (sting-levelup), the level-up music
  type a 19 s cut of the Overture (music-levelup).
- 2026-11-12 (evening, nw-04 sense check, issue #64): "I think it looks good. Make the population match the source
  population though don't cut it down like we have done so far, that will just make them feel weirdly empty." A lived
  place's population is now its source's residents, with no blend or clamp (empty places stay 0; never under the
  people the record names; a source counting nobody keeps the estimate).
- 2026-11-12 (walk 6, the quests; tmp/walk-6-quests-feedback.md):
  the opening and the start of the main quest were "a complete mess". "Let's have nothing more complicated than
  Morrowind-level scripting for all of our quests, and do much less world-editing for each quest." The barge is
  kept; outside its door the man starts the talk himself: the player is not on his list, owes nobody, and is sent
  to a named place and person who inducts them into the main quest's faction. Everything authored so far is
  reviewed and rowed back, keeping the spirit. Quest markers on the map and in game for objectives and things to
  pick up or use. "Anyone in our game can die", with a message like Morrowind's when a main-quest person dies. An
  off-game paper playtest played by a fresh agent, on the game's own built version, part of authoring, never a
  gate, with a broad brief and an artifact to explore the runs. Issue #68.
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
- 2026-11-12 (in session, who writes the story, nw-05): "The overall story for the main quest and each major
  faction should be written by Fable by the way, it's comfortably the best writer. It should be aware of our
  various quest rules though and Morrowind level scripting so it doesn't write an overall story that is
  undeliverable. The art really is in achieving what Morrowind achieved: beautiful storytelling, deep world
  building, compelling narrative lines, moral ambiguity, genuinely interesting conflict (of various kinds) all
  within the constraints of minimal scripting". The main quest's and each major faction's overall story is written
  by Fable (the lead, or a lane forced to Fable 5.2), with the quest rules and the Morrowind-level ceiling in its
  brief; delivery lanes on Opus build quests from that story.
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
  player' loop" for the story and factions rewrite: "You author an overall story, then you take a fresh agent
  through it chapter by chapter or quest by quest without it knowing the context or what the ending will be, and it
  does the same sorts of things ... thinking aloud and giving its feedback. You use that feedback to improve your
  story, and loop until you decide you've reached the Morrowind level quality bar. For the main quest and each of
  the factions." Adopted by the lead for nw-05 (the owner asked "what do you think?"; no objection is recorded yet):
  the story is told to fresh readers one quest at a time as a player would meet it; at each step they say what they
  think is going on, whom they trust, what they expect and what they would choose; fresh readers every round; a
  separate reader checks each chapter can be built at the ceiling; readers are evidence, not votes; it stops when a
  round can retell it, wants the next chapter, splits on the conflicts meant to be ambiguous and raises nothing new
  the author agrees with.
- 2026-11-12 (in session, review loops must not go in circles): "with your overlapping checks (e.g. the separate
  deliverability check) ... you must not create circular issues - e.g. the player readers giving some feedback
  that leads to a change that the deliverability reader then says is undeliverable that leads to a change that
  then the player reader doesn't like... I think you need to get the feedback from all of them and make coherent
  sets of changes that resolve everything together and leaves the output in a state that resolved all of their
  issues without creating any new ones." And on fresh agents being agreeable: "you should consider this in the
  persona that you prompt them with (don't make them *too* harsh though or we'll never pass)." Every round gathers
  all readers' findings first (players and the deliverability reader), the author makes one set of changes that
  answers them together inside the ceiling, and the next round checks that set whole; a reader's persona is honest
  and a little hard to please, never hostile.
- 2026-11-12 (in session, nw-05, the story rewrite's vibe): "remember our golden rule about the vibe of Argonia,
  about minimising bureaucracy, and avoiding 'tallies' and 'rolls' and ledgers and paperwork and bureaucracy and
  process generally. Lean towards activity and action (of various kinds, I don't just mean combat, use your
  imagination and anchor on the variety of in game skills) over processes and procedures and records. And remember
  about different builds being able to complete main; factions have their own build leanings". For the rewrite: no
  quest turns on a document, a count, a hearing or a procedure; each turns on something the player does with a
  skill; the main quest can be finished by any build (each main quest offers ways through for different skills);
  each faction's line leans on that faction's own skills.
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
- 2026-11-13 (in session, truth of the world built into how quests are made): "behind quests I never play needs to
  be the thing about quests and dialogue consistent with the real game world. Not just as a check but somehow built
  into how quests are created in the first place. The built places aren't in yet though so bear that in mind (see
  the nw phase plan for the proposed sequencing regarding story authoring, place building and quest implementing)".
  The method (quest-system): a story names places by what the world's data says they are and lists anything
  physical it needs as a need of that place; the place's record carries the needs as promises and the place is
  built to them; a quest's record and its words are written only on a built place, from measured spots and the
  speaker's surroundings sheet; the truth reader is the last check, not the method. This follows the new world
  plan's order: story (nw-05), places (nw-06, nw-08, nw-09), quests on them (nw-07, nw-08, nw-10, nw-12).
- 2026-11-13 (in session, what the player can know): "agents will be like 'ok we'll use this house for the hatching
  shed that the quest needs', but then to the player there's no way to know it's supposed to be a hatching shed, it
  just looks like a house ... the agent doesn't think about what the player will know or how they'll know. That
  creates major issues". Whether a place or thing is what a quest calls it is judged only from the player's side:
  its look, the names the game shows on doors, rooms, markers and things, what stands there, what a person has told
  them. Every promised place and thing carries how the player will know it, and that is tested by a fresh reader
  given only what the player would see.
- 2026-11-13 (in session, nw-05): (a) the story hooks in each place's data: "I hadn't checked whether [they] were
  any good or not. They were kind of rough I think and not based on that much. You can and should review and change
  them wherever you think it's a good idea to, in order to make our story better." The hooks are raw material, not
  canon: a writer may take, change or drop one, and the place's notes are then brought into line with the story.
  (b) "Echo deep instead of lost city sounds good to me." (c) On the deliverability reader finding none of Act I's
  outlines buildable: "if it's easy for a reader to tell this, it should be easy for the writer to know it as well,
  and therefore to write buildable output in the first place. Make it so. Agents follow instructions, its
  instructions should clearly say how to design something buildable." The story-line skill tells the writer how to
  design a buildable quest and gives a mechanical check to run before any reader sees it; a reader finding an
  outline unbuildable is then a fault in the skill, fixed there.
- 2026-11-13 (in session, the place studio and the story): "stuff about the story may affect decisions I make about
  whether and how to edit places. It must always be mindful of the fact that I won't have the story in my head or
  know who people are etc, generally won't have much context for any of it." And: "I'm going to be editing and
  building Helstrom now as the first place before the slices so surely we need something now?" The studio shows, for
  any place and first for Helstrom, what the stories need of it in plain words that assume no knowledge of the
  story, who each person is to a player, and a warning (never a block) when an edit touches something a quest
  needs; the owner's edit stands and the story is changed to fit the place. Built now, in nw-05, not left to nw-06.
- 2026-11-13 (in session): (a) on every paper player making the same choice: it "might just be because they're all
  the same AI model right, they're not actually different people, so you probably need to give them personalities
  that are more different in order for that to be a fair test." A choice is tested by readers who are given
  different things to value, on different models where possible, each also arguing the options they did not take.
  (b) Helstrom is not redrafted for the stories ("It's a bit of a faff"): the stories and quests are fitted to what
  is already drafted; only small narrow additions (a lock, a named door, a thing placed) are made where a story
  cannot do without, and nothing larger without asking. (c) The owner does not open the studio until told it is
  ready.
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
  outcome alone; it is named with what it opens or closes. (b) On Helstrom's faults found by the sight test
  ("presumably you are actioning and fixing these right? What are you expecting me to do vs you?"): the agents fix
  them (names on rooms and doors, the small things a story needs, the stories fitted to the place); the owner need
  do nothing for the story and edits Helstrom only for his own reasons.
- 2026-11-13 (in session, the studio): (a) "Opening the studio - make it start the build machine, like how opening
  the play stream starts the play machine." (b) Notes: those attached to changes travel with the save and are read
  when the owner finalises, as now. Other notes: "I don't want them acted on immediately, I'd like to be able to
  write a bunch (however many I want), and for them to travel with the save, and then for me to decide when I want
  to send them for actioning as a batch." (c) Rewards: items and gold are the simplest and stand first; also
  "crafting recipes, potions recipes, perhaps some other fun stuff from Morrowind like unlocking spellmaking in an
  Argonian lore friendly way (we'd need to build a plugin for that presumably but would be cool if we could, later
  on, with it added to the plan)".
- 2026-11-13 (in session, closing nw-05): the session is drawn to a neat close to save usage ("a smaller amount of
  high quality output completed ... rather than a large amount partially completed"), the rest split into nw-05b.
  Then: "I would like the *overall* story shape and plot for the main quest at least done to completion please
  through as many rounds as necessary ... Try using sonnet 5.5 medium [for the player agents] so they're faster and
  cheaper. And you don't have to have done it quest by quest in all the detail. I just want to make sure our overall
  main quest plot is good enough". The main quest's plot is taken to the stop rule as a short treatment
  (story/design/quests/lines/main-plot.md); paper readers are Sonnet 5.5 at medium effort from now on.
- 2026-11-13 (in session): "Don't make 'choices divide the readers' a hard bar". Whether paper readers split on a
  choice is weighed, never required: each option must have an honest case and something of its own to give in play,
  and then the choice stands however the readers chose.
- 2026-11-13 (story explorer notes on the main plot, read from his drafts): (a) the main quest's plot is
  overhauled to his outline: freed from an Owing gang by the Toh-Reel-Ka, which hauls ties-less outsiders out of gangs as
  disposable spies; sick Hist trees; the Unbound draining sap; a long treasure hunt "like the film National
  Treasure" for the Eye of Argonia; the Toh-Reel-Ka's dream cellars as the twist; three endings (take, use, give) with play
  effects; Opus at medium effort rewrites the overall plot alone, with no review loop and no faction changes yet.
  (b) Everything in a story must be known to be deliverable, chosen while writing from the known set. (c) "Talker"
  is not a build; builds are melee, ranged, stealth and magic in their mixes, stealth always paired. (d) Every story
  and quest passes through the text rules; paragraphs a few sentences at most. (e) Something early "sells" why the
  trees matter. (f) Riddle side quests with no marker until found, their rewards made for the final fight. (g) Faction
  ranks with proportionate rewards. (h) A power explained once at the right point needs no "each says why". (i) He
  leans to fewer factions. (j) Endings as visions with end music, trees shown dying and
  villages abandoned; post-game hard dungeons with a mark of achievement. Recorded in owner-bar the same day.
- 2026-11-13 (in session, the knock-ons of the main plot's rewrite): (a) "Studio story panels mist be made to update
  automatically": the place studio's story panel is generated from the story sources whenever it is opened, never
  hand-written. (c) "Ledger, part of province plan, roster - update then": the consistency ledger, the province plan's main-quest
  section and the cast roster are brought up to the new plot.
- 2026-11-13 (#71, the main plot's six ceiling calls): "Approved on all 6." Each is approved only for its use in the
  plot: one staged ending scene (fade to black, music, the trees shown changing) for the endings' visions; the final
  choice on a message box; Cuts-the-Old-Knot called and sent away by a power as the Give ending's reward; a stage
  that kills one named person (the Eye in the Use ending); riddle side quests with no marker until found; sick Hist
  bark darkened by the recolour tool. Each is a new block proven once before use. On the ally: "are you talking
  about the antagonist in the finale? They wouldn't have been "summoned" at that point, they would already be there
  when you arrive, like I said": in the finale Cuts-the-Old-Knot is already there when the player arrives, never
  summoned, and nobody follows the player through the door.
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
  the line (Nenria is D4), and this goes into the skills. (g) Stories are written from each place's source place.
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
  loops, by Opus 5.5 at medium effort. Every faction's line climbs an objective ladder of difficulty with
  hand-made rewards in proportion. Recorded in owner-bar the same day.
- 2026-11-16, reward gear: "Yes to the Reed rank armour. Find unique interesting reward items for the other factions too if you can. I am happy to auto approve. You decide for me." Stormhold Warrior Armor (Nexus 96559) is the Toh-Reel-Ka's rank armour; six more asset-only reward mods were chosen and added as rows and credits without asking; the table is story/design/quests/reward-gear.md.
- 2026-11-16, tests: "Are there any tests that aren't necessary? Either unnecessary for this work specifically (in which case skip them for this work), or unnecessary in general and leftover from some legacy thing, in which case we can delete them?" and "can you make it so future work only runs the tests it needs, automatically, without me having to remember to ask". `make check` now runs only the checks a change reaches (the old gate.py, map the old gate_map.toml), lane_commit and lane_land use it, and `make check-all` runs everything before a deploy and at a phase's close. No test was found guarding dead code, so none was deleted.
- 2026-11-16 (in session, on #73): "I'm happy with all 11 ceiling things on that issue". The eleven blocks beyond
  the ceiling that the main plot and the faction plots use are approved, each only for its named use and each
  proven once before a quest uses it: listed in docs/design/blocks.md ("Blocks approved, all built"), quest-system and owner-bar.
- 2026-11-16 (in session): "Let the quest authoring thing use all these blocks though if they want to". The eleven
  blocks of #73 are open to any quest, not only the use each was first asked for. Each is still proven once before
  its first use. The six of #71 keep their narrow uses.
- 2026-11-16 (in session): "Yes open those too". The six blocks of #71 are open to any quest as well, each proven
  once before its first use. All seventeen added blocks are now general vocabulary.
- 2026-11-16 (in session): "Oh but actually not the one about cut scenes. They will be a pain to make I think. So
  whichever one that is, only narrow for that (the end of the main quest)". The film played by a stage is for the
  main quest's three ending visions only. The other sixteen added blocks stay open to any quest.
- 2026-11-16 (in session): the staged ending scene of #71 stays narrow, "only the use I described: 'The ending
  visions: a fade to black, music and effects on the trees at the endings. Yes means the ceiling is raised to allow
  one staged ending scene.'" So two added blocks are for the main quest's ending visions only (the staged scene and
  the film); the other fifteen are open to any quest.
- 2026-11-16 (in session): "I don't think those are different things. The 'film' you're referring to *is* the
  staged scene. That was my intention anyway". The cutscenes he asked for at the endings are the staged ending
  scene of #71, not a recorded film. There is no film block. One added block is narrow (the staged ending scene,
  for the main quest's ending visions only); the other fifteen are open to any quest.
- 2026-11-16 (in session): "I don't like the [old] name for the pirates (now Bramman's Brethren). All factions should have well
  researched lore-grounded names appropriate for their region and culture and role in society and goals. Change that
  one, and give me some alternative options for all of them (but don't change the others yet, post as an issue for
  my call)". The pirates are renamed Bramman's Brethren, after Red Bramman, the canon pirate-king of Topal Bay whose
  heirs they are; three researched alternatives for each faction's name go to him as a call, and no other name
  changes before he rules. The rule is in the owner's bar under "The factions".
- 2026-11-17 (story explorer notes on the plot pages): four writing rules. "Hold" is overused for a group occupying a place ("unbound scouts hold the cave"): use a variety of words and structures. "You also overuse the passive voice": the actor is the subject, "the player fights them or passes them by stealth". "You cannot fight a yard or a hall, you fight people or creatures in them." Agents are too concise about buying and selling ("sell that" for "sell this information"; "sold the course of the best ship" meant telling other privateers where it would sail, for gold): say in full who gave what to whom for what. Added to story/design/text/style-core.md and style-guide.md, the dialogue linter (B14 to B17) and the owner's bar under "People and talk".
- 2026-11-17 (story explorer note): "We have no Alten Corimont in our world. I think we should. Find a candidate in
  the atlas somewhere town sized and in approximately the right place per lore and where we have relatively little
  or no canon info about, so we can easily swap it out ... Maybe Yulca?" The map's Yulca (place id `yulca`, kept;
  alias Yulca) is now Alten Corimont, the freebooters' free port on the great lake's east shore, built from BM&V's
  Murkmire (docks, Dunmer outbuildings, a ship: canon's look); Jarecai takes Yulca's old source, Nyhus, in a
  one-for-one swap. The Agaceph keep their hamlets and lose only their town.
- 2026-11-17 (story explorer note): "Need to reconcile many things (in main quest and probably all factions) against
  story/lore/extrapolation/argonia-4e201-state.md. E.g. what happened to the An-Xileel successor state? ... Give me
  some options before changing anything. ... Actually I have decided we should overrule the earlier thing about a
  successor state called 'An-Xileel' still being in charge. I just don't think they'd survive Umbriel. I like the
  idea of it being a new party/faction who gained power largely by being *not* the An-Xileel, but who are now
  becoming increasingly like them, ironically, by the means they use to try to prevent the atrocity that is the
  reason everybody wanted rid of them (Umbriel). Let's call this party Xeech-Leel — People of the New Beginning.
  And the [main quest's order] becomes the Toh-Reel-Ka — Secret Warriors. ... The Toh-Reel-Ka would be the Xeech-Leel's
  elite intelligence and security organisation." And on a faction page: "Stuff like this ['The Archwardens'] (here
  and for all factions) will need to be reconciled with whatever we rewrite for the main quest regarding the ruling
  party/faction that succeeded the An-Xileel, and the titles and roles they use". Owner decision Q1 of 2026-08-24
  is superseded: the An-Xileel fell after Umbriel; the Xeech-Leel rule from Helstrom and keep the Archwardens as
  their office of fort, road and toll wardens; the Toh-Reel-Ka keep the dreamers. Written into the lore
  (argonia-4e201-state.md §1, §2.5, §10, §11.2), the rename map and owner-bar; every other mismatch goes to him as
  a call (issue #75).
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
  should be in the same style as our existing music." The rule against making art no longer covers music; the
  guardian's boss track is ours, made with Fal in the style of our existing music (CLAUDE.md "Never").
- 2026-11-17 (the reconciliation call, issue #75): "I don't think the faction names call *is* still open - I
  answered it conclusively here [#74]. 1 your recommendation; 2a; 3c Shadowscales are irrelevant to the main quest
  and the To-Reel-Ka; 5a; 6 recommendation; 7 I ruled on this in the submitted comments from the story explorer
  artifact; 8a, "face for the gate" is Cuts the Old Knot, you know this already; 9a; 10 yes to all, rewrite for lore
  consistency; 11 ignore; we are replacing anyway with the new world; 12a; 13 I've already answered on the name
  issue." So: every sale of a person in 4E 201 is a sale of an Owing (no Telvanni buyers now); the Toh-Reel-Ka do
  not know the Shadowscales survive and offered them no charter; no tree-minder knows of the dreamers. Applied to
  the ten plot pages, the lore and owner-bar.
- 2026-11-17 (#76): "It sounds like you've put Alten Corimont in which is good but I can't see it in the Atlas
  artifact. Same for Bramman's watch and other stuff." The Atlas is republished whenever the place records change:
  `make check` now fails while the published Atlas is behind them (`tools/newworld/atlas_state.py`).
- 2026-11-17 (in session, the main quest's records): "Write the detailed quest records for the main quest only."
  The paper player loop changes: "get rid of the different personas, and all the judgment about how good it is and
  any value or opinion or vibe checks. I've done that myself now." Its one focus is "providing the player with the
  right information they need in order to understand what's going on and what they're expected to do next". While
  writing every quest record the writer "explicitly needs to reason through precisely what needs to be provided to
  the player (map/in-world quest markers, information and explanations in dialogue, dialogue options for the player
  to ask about what Jel terms mean and about faction history or backstory, journal entries and the journal update
  toast lines, names on doors/items/containers etc) and at what point". The loop runs between the writer and a
  play-on-paper agent (Sonnet 5.5, medium) that tests "whether the quest gives the player what they need, at every
  milestone and point within the quest", back to the writer "until the play on paper agent gets it right (i.e.
  correctly knows what's going on at every milestone within the quest and knows what options it has for what to do
  next)". "The key outcome for me is just that any player playing through our main quest always understands what's
  going on and has the information they need to make their own decisions about what to do next, at every milestone
  and stage throughout." Then Helstrom's draft is edited to give the main quest's quests there what they need.
  In quest-write §3a, quest-record (`information`, `terms`), quest-playtest, quest-system and the owner's bar.

- 2026-11-18 (#77): "Add a toggle-able layer to the atlas for the fast travel network. Make it so it will be
  automatically always up to date if we make changes to the network". The Atlas has a "Fast travel" layer drawn
  from the travel network at each build, and `make check` fails while the published Atlas is behind the network.
- 2026-11-18 (in session): "change default model type to opus 5.5 medium effort for planner sessions (I'm out of
  fable usage for this week)". The lead session started by the build VM's wake (infra/build-vm/resume.sh) and a
  queued next session (tooling/next_session.sh) run on Opus 5.5 at medium effort.
- 2026-11-18 (in session): "raise the Aws limit from 150 to 200 for November". The AWS limit for November 2026 is
  $200; it returns to $150 in December (CLAUDE.md, decision 0008).

- 2026-11-18 (#78): "Currently the place edit studio is served from the build machine. I would like to be able to use
  it on my tablet offline, make a bunch of edits and leave notes etc (including saving locally and going away and
  coming back etc), then go online to 'save and finalise' when I choose to. I'm fine with having to (e.g.) load it up
  while online and choose 'download' or 'continue offline' or something before doing offline work. Note that we are
  not talking about distributing assets here; only I have access to the page (it's behind my own personal cloudflare
  login) so don't treat that as a blocker". The studio's Offline panel takes a place onto the tablet ("Use this place
  offline"); offline, every edit, save and note is kept on the tablet; back online nothing is sent until he chooses
  "Send my offline work" or "Send it, then save and finalise", and a save that moved on meanwhile is never
  overwritten (docs/design/place-studio.md, Offline).
- 2026-11-18 (story explorer notes 1, 3 to 6, 9, 11, 14 to 17): writing and quest rules. "Keep" for garrisoning
  or holding a place is capped like "hold" (B14). Journal calls to action vary, "I'm to" at most once a record (B19).
  The journal only records what the player learnt in the world, with a call to action; nothing is learnt from it.
  Each quest says what happens out of sequence or too soon (skip ahead cleanly, or refused and sent back) and opens
  to one place at a time. Every sneak way says what happens when caught and what is locked; every quest has a
  no-stealth way. Markers show the obvious route; the sneaky way is mentioned. Reminders are an optional topic, never
  repeated entries. Odd beats invented in paper playtests are dropped; findings get the plainest fix. Landed in
  quest-write §3a, principles/general.md 25, quest-review 5, 7 and 13, quest-playtest §5, the style guide and core,
  owner-bar.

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
  [docs/research/magic/PROPOSAL.md](research/magic/PROPOSAL.md) answers #104 and awaits his choice of option and his
  ruling on five schools or six; nothing is built before it. It was rewritten whole the same day from what the plan
  already holds, after he found the first version had ignored the planned spell sellers. Calls made in it: Mark and
  Recall are not sold; Levitate stays as ruled; no seller of fire is added; new names are plain English and spells
  the quests already name keep their names; a player of any race may be given a tree's communion as they may its
  blessing. Withdrawn: "necromancy and soul trap are foreign only" (an Argonian teaches them in House Cardruhn's line).
  Lesson for proposals: start from the plan's own records and story lines, then the built game.

- **2026-11-26 (in session), magic.** His earlier rulings on magic may be overridden: "my thinking is evolving as we
  go" (this lifts "reuse Magic Expanded rather than build magic" of 2026-10-30 as a limit on the magic proposal).
  Levitate in the starting Magic menu "was only ever temporarily as a quick test"; he wants it in the game
  somewhere, not at the start. Mysticism is cut: "it's not a Skyrim school". The schools are Skyrim's five and
  Mysticism leaves the list of quest skills (owner-bar, quest-write and the lore page changed the same day).

- **2026-11-26 (in session), the project.** "It is time to retire the BM&V experiment/version of the project, and
  promote the 'new world' version to be 'the' project we are delivering." The repo is to read as focused on
  delivering that project, with a short note of the history, not a patchwork; redundant things are archived; the
  new world's phase plans keep their names and his words, and may be added to
  ([0042](decisions/0042-the-new-world-is-the-project.md)). Calls made by the lead in doing it: the phase files
  moved up to `docs/phases/`; the BM&V phase plans kept unedited in `docs/archive/`; BM&V stays a mod we depend on
  for source places and pieces; the stack's owed walk checks carry over to the new world and the BM&V world's
  walk checks are dropped; removing BM&V-only code is a later piece of work listed in PROGRESS.
- **2026-11-29 (in session), writing.** Two sentence shapes are banned in all text and dialogue, both "annoying":
  "They farm what grows" and its variants, where "what" stands in for the thing; and "activate the door: it opens"
  and the like, where a colon hands a sentence to its own result. In the style guide (§1.6), the dialogue linter
  (B20, B21) and the [owner-bar](../story/design/owner-bar.md).
- **2026-11-29 (in session), how the lead works.** The 20-minute tick is for speed and efficiency and improves only
  where there is real waste ([tick](../tooling/tick.md)); beside it the lead guides its complicated lanes for
  quality and to prevent bugs, at several points and without fixed counts of questions
  ([lead-guidance](../tooling/lead-guidance.md)). Both are done by every lead without being asked.

- **2026-11-29 (#108), magic: his feedback.** One proposal, not option levels. Make much better use of the mod scene
  and curate rather than author; include Magic Expanded, not all of it; Mark and Recall at Morrowind's level and
  magicka; Argonian-style Destruction (lightning as the wamasu, rot, decay, poison, water, sludge, drain) and
  Conjuration (marsh creature summons up to behemoth class); classic Destruction and Conjuration sold by Dunmer and
  Imperial mages; communion designed per tree and tree-minder, with the shout-learning effect; the Argonian order of
  magic considered properly; spells that make sense keep their names, only authored ones are named; pointless effects
  and invented names out; Call the Wind out (sailable boats are dropped). Gaps in what the plan holds are approved for
  filling. The proposal was rewritten whole to it ([PROPOSAL](research/magic/PROPOSAL.md)).
- **2026-11-29 (#108), magic (decided by the lead, for the owner to confirm).** Calls made in the rewrite: minimum
  set Magic Expanded, Odin, Apocalypse, EDM Redux, extended set Triumvirate, CACO, Fourth Era Spell-Crafting, each
  line of spells from one mod only; Mark and Recall are Magic Expanded's records re-tiered to Apprentice Alteration at
  40 magicka each, sold by the Dunmer and Imperial mages; 12 summons of held creature records, never levelled; three
  sludge spells; 17 communion trees, none at Umpholo (its lukiul cannot hear a Hist) or at the Hist-shoot shrines;
  the Greybeards' word-giving effect stands in for the word wall's streams, which are built into the Nordic wall mesh;
  CACO's blood harvest from people is switched off; Resist Disease is kept to the three blessings and one tome, since
  diseases are common but mild. Spell Crafting for Skyrim (19697), Natura, Druid Essentials, Mysticism and Spell
  Research are not adopted, for the reasons on the page.

## 2026-11-29: homes and shops lock as Skyrim's do (decided by the lead, for the owner to confirm (#108))

- Every lived-in home of a place is owned by its household and is private; its front door is locked on the inside,
  more strongly the richer the household (the poorest not at all, then Novice, Apprentice, Adept, Expert), and
  everyone in the household carries the key. A shop is private and locked at Adept, its key with whoever works it.
  An inn, a tree-minder's or healer's hall and the guards' quarters are public and never locked. This holds in
  native villages and camps too, as Skyrim locks its Orc longhouses. Measured from Skyrim in
  docs/research/skyrim/routines-and-locks.md.
- About half a place's grown-ups spend the late evening at its inn, as in Riverwood and Whiterun. (Replaced on
  2026-11-30 by the ruling "the late evening goes by the kind of place", below.)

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
  where a person comes from, never where they live; each takes one of eight look templates of their culture and sex,
  no face shared within a household; story people and leaders get faces of their own. The plan is
  docs/design/appearances.md, with the three calls for the owner at its end.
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
  The spells are Flames (Destruction), Oakflesh (Alteration), Conjure Familiar (Conjuration), Clairvoyance (Illusion)
  and Healing (Restoration). Flames rather than Sparks because Sparks is already the spell tome Dralin offers on the
  landing, which would be wasted on a player who already knew it; Conjure Familiar rather than Bound Sword because
  marsh magic is folk practice, not a Daedric art. The choices, with their reasons, are one small table
  (`newworld/story/data/opening-school-spells.yaml`), so the magic proposal can swap them later in one place. Each is the game's own spell, so finding its tome later
  teaches nothing new, as in Skyrim.
- **2026-11-29, decided by the lead, for the owner to confirm (#108).** The two banned sentence shapes (the vague
  "what" clause and the colon that hands a sentence to its own result) were rewritten out of the new world's text:
  the place, region, culture and people records, the main quest's records and the line pages. The old Black Marsh &
  Valenwood talk and quest text still inside the plugin was left as it is, because that version is retired and gets
  no more work. Where a place record did not say what was traded or found there, the rewrite uses the goods its
  region's data gives.
- **2026-11-29 (#108), the block test (decided by the lead, for the owner to confirm).** The block test is kept and
  moved to the new world as the proving ground: a clearing with one domed mud hut in the Valley of Storms, about 585 m north of
  Stormhold, reached by the Argonia Travel power's new "Proving ground" button. It tests block shapes, not one
  sequence: 14 small stations, each a tiny quest built like any other, cover every shape and pairing our quests use or
  plan, in about 30 minutes, and none depends on another. A recorder of ours shows PASS or FAIL for each station and
  logs every step, and the log comes to us with the saves. A quest is built only from shapes a walk has proven, and a
  change to the builder or a generic script sends its shapes back to their station (narrowed 2026-12-05, below). The check only reports until
  the owner's first walk is recorded, and refuses from then on. The fifteen blocks not yet built have their stations
  written and are added the day each block is. The old test on Lilmoth's dock is removed.
- **2026-11-29, place drafting: swaps and interiors (decided by the lead, for the owner to confirm; #108).** The
  first step after a source place is carried is a like-for-like swap pass done by the drafter by hand (place-adapt):
  pieces plainly of another culture are found with the piece index and swapped after looking at them in place and at
  the candidates side by side. The easy-swap table still seeds a new place's swaps, but each seeded swap is looked
  at in place and kept or reverted. In a carried interior the drafter keeps the shell, its doors, its floor and every
  thing a person, quest or promise names, and freely moves, swaps, removes and adds furniture and clutter for the
  household that lives there; where more than three buildings of a place share one source interior (Helstrom's
  eighteen houses are one interior today), the others get a different carried interior that fits the building, and
  every house's rooms are used differently by who lives there. No two rooms may be near copies.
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
  - Places are built by hand: "place drafters/builders *must* be working mostly 'by hand' (and iteratively) not by
    blind script. That goes for the street network/town planning too. Previous attempts at place building by script
    were a disaster ... The by hand approach has been way way better so far; not perfect but better, and I am hoping
    to get to perfect by us gradually improving the skills and recipes over time."
  - Helstrom: "you can move them, I'm not wedded to any of the specific house placements in Helstrom currently";
    his one placement edit there is a boat at the landing that clipped another (his note).
  - Nothing of #108 is left "written up as next steps": "just get it all done (unless something is really massively
    out of scope)"; a room made new from a kit is to be built.
  - The modding skills: he is "not totally convinced" by the rejections; the sources are to be gone through in
    detail, item by item, against our own skills, tools and approaches, for what they know about implementing
    quests, scripts and the rest correctly (row D3).
  - The lead's guidance of lanes for quality and the tick for speed: the lead decides how best to combine them;
    decided by the lead: one conversation at each tick that asks about both, beside the design notes at the
    milestones ([tick](../tooling/tick.md), [lead-guidance](../tooling/lead-guidance.md)).

- **2026-11-29 (#108), the proving ground as built (decided by the lead, for the owner to confirm).** It was first
  put a little further north, but that ground lies in the band outside the province's edge where the world has no
  walking mesh for people, so it moved one map square south. Its one building is a domed mud hut taken from Keeba
  Hollow in King of the Murkmire (the hut of Teiba there), whose one room is the "Proving Hall" where the indoor
  stations stand. Ten posts run along a dirt walk from where the travel power drops you, just west of post 1, each a
  wooden pole with a banner of its own colour and sign, so you can tell the stations apart at a glance; each post's
  keeper stands on the south side of the walk and that station's things lie on the north side. A young Hist stands
  by post 9, with its dead twin ready on the same switch for the station that kills it. Three hostile wanderers of
  the wild (two bandits and a nix-hound) that roamed within about 170 metres are removed, so nothing attacks you
  there but the stations' own bandit and mudcrab.
- 2026-11-29, decided by the lead, for the owner to confirm (#108, D3): from the item-by-item audit of the modding
  toolkits (docs/research/modding-skills/AUDIT.md):
  - Every person's slot in a quest accepts a dead person, so a quest whose person died before it began still starts
    and moves on.
  - Every load door of ours names the walking mesh beside it, as Skyrim's doors do, so people can path through it.
  - Every carried room takes the location of the ground it opens onto.
  - Text the player reads is plain ASCII: no curly quotes, long dashes or one-character ellipsis.
  - A quest may not teach a vanilla spell whose effects are tied to that spell's own quest.
  - The world's origin is the owner's call, after a short in-game test
    (docs/research/modding-skills/WORLD-ORIGIN.md).
- 2026-11-29, decided by the lead, for the owner to confirm (#108, D3): a fight that ends in a yield is built as
  Skyrim builds its brawl. The fight's own quest makes the opponent and the player Essential, but only while the fight
  runs, so the beaten opponent yields (drops to bleedout) instead of dying. The flag clears when the fight ends. This
  is not a breach of "nobody is essential", which is about the people the story lets the player kill; outside the
  fight the person can die (docs/design/blocks.md, "A fight that ends in a yield").

## 2026-11-29: moving the world's origin, if you choose it (decided by the lead, for the owner to confirm (#108, W1))

- The world's origin can be moved only by an even number of cells on each axis. The map counts its own cells two of
  ours a side, and the scope, the regions and the database count map cells. So the note's 6 east and 143 north is
  offered as 6 east and 142 north. The tool takes any even offset you choose.
- Measured on our ground and places, 75% of our land lies within 64 cells after the best move by land area (6, 142).
  The note's 86% was wrong. Our places sit mostly in the north, and placing by where the places are gives a better
  offset: 10 cells west and 164 north. Every city, every town and all six drafted places then lie inside, with 18 of
  the main quest's 19 places; only 9 of our 258 places stay outside (Aphon Isle's three, the Grey Tooth, Rainbreaker
  Keep, Marque Landing and three wrecks). 68% of our land lies inside, the unpeopled southern halves of four regions
  outside. That is the recommendation, for you to choose with the in-game test of call #111.
- The move is a relabel of the world as built, never a regeneration. Every plant, creature and walking mesh keeps its
  place and its form id under its new number, and the rebuild after the move writes the world file alone. Rebuilding
  the stages after a move would scatter about a third of the cells' plants differently (computers round positions
  differently far from zero), and would move plants under the drafted places and your clearances. So the tool
  relabels what the stages wrote and proves every file is the old one moved before it marks a stage current.
- Saves made before the move cannot be carried over; a new game is needed, as it is after this rebuild anyway.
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
- The world's origin (owner, #111, 2026-11-30, provisional until he has looked on the Atlas): he leans to the
  mainland in one worldspace with the two outer isles (Aphon, Skeith) as worldspaces of their own. He chooses the
  square's position himself with the Atlas's Worldspace limit layer and confirms on the issue; nothing is built
  before that. A move is always described to him as where the origin goes on the map, never as a shift of the
  province's numbers.

## 2026-11-30: the world's origin chosen, the isles as worldspaces of their own (owner, #111)

- The origin goes where the owner put it on the Atlas: map cell (8, -166), just east of Julo on Lake Ulaish. He chose
  it so that both outer isles are wholly outside the mainland's square and a little more of the Gideon area is
  inside. He did not run the in-game test; the move is made on his word.
- Aphon Isle and Skeith Isle are each a worldspace of their own, reached only by the authored travel routes. From an
  isle the mainland is seen in the distance (distant land), and an invisible wall keeps the player from walking or
  swimming to it. Both isles are on the Argonia travel power.
- The mainland has an invisible wall at the limit.
- His note on two wrecks: the Brindle Gull (east) comes slightly closer to the coast; the Grey Heron (west, near
  Aphon Isle) moves into Topal Bay inside the mainland's worldspace if the player reaches it from the mainland, and
  stays with Aphon's worldspace if from the isle.
- The story, quests, places and everything else the move or a place's move touches are reconciled in the same piece
  of work, and the rebuild owed from #108 runs with it.
- The Atlas's place maps are mended (they showed grey with a few icons).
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

- Approved: faction emblems; shop and trade signs; the Eye of Argonia; the tribes' signature weapons (claw, rapier,
  halberd), with a record of each stand-in kept so we can switch back, and each measured against Skyrim's weapon
  models so that it fits the hand and is held correctly (the glaive's pole read too thick to hold); the Argonian room
  kit, to be used from now ("Sharing 13 interiors amongst 500 buildings is not going to feel very interesting for
  the player"), merged with Project Tamriel's interior guides into how place drafting does interiors.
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

- Banned in all writing: a clause of who-says-what squeezed inside a noun phrase, as in "a town built around a Hist
  its people say is asleep". It is awkward, it packs in too much, and it is overused. Say it in a variety of ways:
  "According to the people who live there, the Hist around which the town is built has been asleep for [x years]",
  or "The town is built around a sleeping Hist". It is "another example of agents trying to be too concise".
- The text-writing rules apply to every text a person reads, not only in-game text: artefacts, plans, research
  documents, issue posts. The lead and every sub-agent follow them while writing; no tokens are spent on a full
  check and review of documents.
- The owner is happy with the new music in the explorer.
- "Allow the compile check": a script compile check may be installed on the build machine (build packages there).
- When work on an issue the owner opened is finished, the reply goes on that issue, section by section of his
  request; a new issue is never opened for it (#115 should have been a reply on #108).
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
  fight". It is "further away and unseen from the main place".
- This is a rule of place drafting from now on: "Drafters need to be intentionally thinking about this stuff and
  about spacing and the local semantic logic of it all."
- Nothing of a place stands far under the ground (an evidence chest about 100 m underground at Teel-Fen Weir):
  checked at every place.
- In the studio the owner must be able to see and move every quest person and quest thing of a place (the Unbound
  sap-takers, the note).
- Helstrom's boat that clips another: dropped, or moved to the other side of the pier. Teel-Fen Weir's hide: beside
  the other area of water to the west.
- Work of his lost with the closed tablet tab is not chased further: he will check the places again.
- 2026-11-30 (owner, in session, on the squeezed-clause rule): it is not only about "says". The fault is two nouns
  butting up against each other with the joining word left out, with any verb: "the cow buffalo avoid", "the tree
  cats climb", "the temple people pray at"; "a Hist its people say is asleep" is an extension of it, "its people"
  being the second noun. One rule covers both, and it directs the writer to **varied** other constructions, shapes
  and ways of phrasing: "varied is important".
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
## 2026-11-30: the owner's points are confirmed on his issue, item by item, unasked (owner, in session and #108)

- The owner, in session: "have you actioned/completed the things from the last comment on issue 108? If so there
  should be comments to confirm on that issue. Make it so I don't have to keep asking for this proper issue behaviour
  and planners/agents will just do it all correctly and stop doing it wrong." Earlier the same day on #108: work on an
  issue he opened is answered on that issue, section by section, never on a new issue (after #115); an art lane then
  posted its check as a new issue (#116) for work he had approved on #94.
- What was wrong: CLAUDE.md sent every owner check and call through `owner_inbox.py --post`, which always opened a new
  issue; the skills quest-build, place-plan and world-build and the phase files nw-art, nw-09 and the #108 walk said the
  same and had the lane post itself; nothing recorded the separate points of an owner comment, so nothing showed which
  had been confirmed, and the inbox hook nagged only about unread words and missing acknowledgements.
- The rule now: work from something he wrote on an issue is acknowledged, reported and confirmed on that issue, item
  by item, in the ledger `docs/owner-items.jsonl` (`--item-add`, `--ack`, `--confirm`, `--status`, `--items`); an item
  landed on main is confirmed there the same hour, unasked; a new issue only for a topic no open issue covers
  (`--post` needs `--on N` or `--new-topic`); only the lead posts, a sub-agent returns the text and the issue number;
  the hook and `agent_stop.sh` refuse to let a done item go unconfirmed.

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
  sense in the marsh. The trade marks' brief is `docs/research/new-art/sign-design-brief.md`: glyphs in the held
  disc's own hand, drawn as strokes, not generated pictures.

## 2026-12-01: no trade sign is made; held signs only (in session)

- His words, on the stroke-drawn trade glyphs: "These are rubbish". Earlier the same day, of the generated pictures:
  "something from flaticon for going in a PowerPoint presentation"; and before that: "Do we really need to generate
  new signs for all of these anyway rather than use ones available from vanilla/tropical Skyrim/mods".
- What was wrong: two opposite attempts (generated pictures, then hand-stroke glyphs) both fell well short of a game
  artist's sign, and the lead kept iterating where the evidence said our making does not reach this bar.
- The lead's decision, his to overturn: we make no trade sign. A place hangs a sign only where the table has a held
  one that fits (the game's boards on the timber and Imperial places, Raven Rock's two trade banners at Archon, the
  two held mod signs). Every other cell hangs nothing: a shop there is known by its goods, its keeper and its door's
  name, as in Skyrim's strongholds and camps. A native Argonian marker returns only as a held or sourced piece made by
  an artist. The faction banners continue (he called them improving), fitted to the cloth.

## 2026-12-01: trade signs are made after all, by Fal with the held piece as the style reference (in session)

- His words, overruling the lead's decision to make none: "No don't do that. Make the table that I asked you to make,
  going through it cell by cell to get us to a list of what we actually need to make vs use held vs source. For those
  we need to make, generate them with fal but use the held spiral design as the reference style image".
- The rule now: the table's cells decide held, sourced or made, cell by cell, as a list he can read; a made mark is
  generated with Fal from a reference style image of the held piece it joins (the woven disc's painted spiral for the
  Argonian marks), never from a bare description and never drawn by a stroke script. The entry above this one is
  withdrawn.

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
- **The hung sign's cross beam must meet the stilt** it hangs from.
- **The nine faction banners are accepted**: "finalise and use them, get them in the asset index, make it so place
  drafters will be aware of them (for swaps and as pieces etc)".
- **The held inn board** (tankard, loaf and wheat) "is fine for imperial and timber inns if culturally appropriate
  for the place, let place drafters decide case by case".
- **The Company factor's sign** goes on the blank Imperial and timber board sign model, not a plank.
- **The Morrowind-style Dunmer shop banners** are accepted "for where they are appropriate".

## 2026-12-01: drafters know the signs and banners, and use them by judgement (in session)

- His words: "make sure [place drafters] know about the availability of all these things we're making, can find
  them easily in the index, are directed about when to put them in as 'swaps' or placed pieces for a place's identity
  (or identity of a specific locale or thing or whatever within a place as well - e.g. ships, shops, halls, camp
  grounds, forts, whatever - don't be restrictive - basically just want to be clear that place drafters have these
  things available and should use their judgment place by place and case by case about exactly where and when and
  how to use them)".
- The rule: every sign and banner we hold or make (faction banners, Argonian disc marks, trade banners in leather,
  reed, crocodile and snakeskin, the Morrowind shop banners, the held inn and trade boards, the Company's board) is in
  the piece index under plain words, and the place skills present them as a palette with what each is for; where,
  when and how is the drafter's judgement, place by place. The skills give no list of permitted spots.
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

## 2026-12-01: the nine faction banners approved (in session)

- His words, on the set with the Brethren's boat hook and the Lampbearers' lantern without rays, on tattered linen:
  "I approve that final set of faction banners!" The nine are final; a change to one is made only on his word.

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
  'guard'." They are called "Guard". Who else Skyrim leaves unnamed is measured and done the same way.
- A new game starts at Ashgate Landing.
- The Bosmer follower is dropped: "never heard of this before. Have no plans for this. Don't need it."
- Ashgate's hold: the old Nordic banners stay down, and "something of ours" goes "in their place, for whoever owns
  the ship/the place", hung with fastenings that fit.
- Signs and banners say what they are under the crosshair, as road signs do: "sap-seller", "Banner of The
  Chainbreakers".
- The main menu plays our Black Marsh Overture, not Skyrim's theme.
- Walks in the world are his alone: agents do not walk or move the player as a proof. A fix is proven on the
  records, deployed, and put to him as a check.
- Spell crafting "was always a nice to have for me rather than essential": whether to drop it is being answered
  from the story and quest plan.

## 2026-12-02: the guards' outfit (lead's call on his #118 walk, corrected after his question)

- The 24 November guard kit was chosen on purpose and stands: the Saxhleel bone-and-leather robe, boots, hood and
  helmet, and the Saxhleel and bog-iron arms. Only the Saxhleel gloves are withdrawn, because the worn audit
  proves them faulty (an env-mapped shape, and human-hand shapes tinted with skin) and flags nothing else in the
  kit. The guards of the Saxhleel issue wear Karsh-Naal's Saxhleel Tribal Bracers in their place; Karsh-Naal's own
  hide kit stays Karsh-Naal's. The audit cannot say which piece throws the grey planes, so nothing else is taken
  away on a guess.

## 2026-12-02: one world rebuild and redeploy at the end of the #118 work (owner, in session)

- The owner authorised a world rebuild and a redeploy as part of delivering his #118 walk feedback: once, at the
  end, when every fix is in, never several times along the way.
- The full music and the correct soundscapes are delivered and in the game as part of that work.
- He left the work unattended: decisions are made for him and recorded; the session stops itself when everything
  is delivered or when only a blocking call of his remains.
- A further world rebuild is allowed where it is necessary, for example when the rebuild at the end shows faults
  that need fixing; rebuilds along the way for convenience are still not wanted (owner, in session, same day).

## 2026-12-02: spell crafting is dropped (decided for the owner while unattended, #118 item 55)

- The owner asked "Do we need spell crafting?... Can we just drop it? It was always a nice to have for me rather
  than essential", and left the lead to decide for him. No quest, person, place or story row depends on it, the mod
  and its helper were never in the game, and keeping it costs days of work. It is dropped: the book of spellmaking,
  the two mods (Fourth Era Spell-Crafting, Dynamic Persistent Forms) and the Sisei-Xul's gift leave the plan. Lore
  still allows spellmaking to exist. He can reverse it with `spell crafting: keep it`.

## 2026-12-02: decided by the lead while the owner was away, for him to confirm (#118)

- Ashgate Landing holds 8 people (gang-master, cook, six cutters), not 15, unless a quest needs one of the others:
  Skyrim's camps hold 6 to 11 and its villages at most 13. Helstrom's 110 stays, inside Skyrim's range for a city.
- Unnamed: guards alone, shown by the place's guard name; everyone else is named (corrected by the owner on
  2026-12-07: the unnamed list is the short one, guards among them).
- Teel-Fen Weir's bedroll by the Hist moves to a hut's side; the Hist's ring is left to the minder.
- The guards' outfit of 24 November (the An-Wamasu robe set and Saxhleel gloves) is withdrawn: only the guards who
  wear it throw the charcoal-grey planes.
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
- The guards' kit of 24 November was chosen deliberately and is not withdrawn: only a piece proven to throw the grey
  planes is put right or replaced. This overrules the lead's call above.
- One voice for every Argonian man and one for every Argonian woman "is still going to sound pretty bad": the lane
  finds every fitting voice the load order and Nexus offer and spreads people over them.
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
stockade, banners and braziers; only the arch changes, for one that is not Nordic stone. The stockade's ends meet
something (water, a bank, roots, a building), so that it is a barrier and the gate is a way through it.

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

On how the walks check: "don't drift into any blind script stuff as part of the checks, we want it to be
hand-driven by agents throughout, the blind script checks have almost always been useless. Even the things ruling
about what's visible in a capture, agents can do a lot of that themselves by judging the image."

The rule, for this session's work on #118:
- An item counts as delivered when an agent has walked to it in the deployed game and judged it by eye, with a
  capture, on a walk sheet; feel is judged too and marked as the walker's impression.
- A walk is a route that checks many items in one loaded game; the walker moves and sets the hour by console.
- No scripted route, no automatic verdict on a capture, no pass computed from state where an eye can look. The
  console reads only what the eye cannot see (a lock, an owner).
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
skill ("The cold look") and tooling/lead-guidance.md: every judged still is read tile by tile, with a written list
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

## 2026-12-03: the walk loop is per place and does not wait for a deploy

The owner, in session: "maybe we don't need to wait for deploy before doing a bunch of other checks too. I will leave
with you to decide the most efficient approach. What I want is loops that use agent hand driven walks to test and
iterate/fix things that would otherwise be my in game walks, as much as possible, and as efficiently as possible at
every level (from the big picture set of things you're working on down to the micro level within a specific check).
You decide, and monitor & improve proactively through the ticks. You can also give me some calls or checks at the
end if they genuinely require me or you couldn't make work with the hand driven agent approach".

The lead's decision, replacing the loop of deliver, deploy, walk, repeat:

- **The loop is per place and runs from a tree.** A place's agent cures faults; the walk agent loads that tree onto
  the play machine by the bench and looks; an inspector reads the stills; faults go back. No deploy stands between.
- **The play machine is the one scarce thing,** so its time is queued and batched: one launch serves every place
  that one tree holds; the walk agent never waits on a reader; readers work while it walks the next place.
- **A fault is a row, and a re-check is one still.** Each fault is kept with the spot and heading it was seen from,
  so its cure is checked by standing there again, never by walking the place again. A place is walked whole once,
  and again whole only before the owner sees it.
- **Each fault class is caught earlier next time.** Whatever the game showed that a record or the studio could have
  shown gets a check there (a test, a place check, the studio drawing what the game draws), so the machine is kept
  for what only the game can show.
- **The deploy is the last step, not a step of the loop:** it is for what needs the whole build (the far view, the
  compiled plugins, a new game from the start) and is followed by one whole walk of every place.
- **What goes to the owner at the end** is only what an agent cannot judge (how something feels to play) or could
  not be made to work by a walk, each named with the reason.
- The tick asks of the loop itself: minutes of machine per fault found and per fault closed, what waited on what,
  and what was looked at twice.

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
  Skyrim populations (measure from all Skyrim places by type)." Every kind of place gets its number of people from
  the measured counts of Skyrim's places of that kind; a place over its kind's range loses people until it fits.
- **A camp of guards and workers is built as Skyrim builds such a camp.** Of Karsh-Naal's five hostile guards among
  six calm workers: "Is that going to feel kind of weird? What does Skyrim do for camps like this?" The answer is
  measured from Skyrim's own mixed camps and Karsh-Naal follows it.
- **Disk: cut the bloat at its source before buying storage.** "The main thing is we should cut out sources of
  *unnecessary* bloat rather than just throw more money at storage. If we genuinely do need more storage though
  then fine." Clearing by hand is cheap and is no reason to grow the volume; the volume grows only when what is
  needed does not fit after the rubbish is gone.
- **No guessed times.** "Do not guess any times. You have detailed time logs from all past work. Don't guess,
  measure and extrapolate logically." An estimate given to the owner is computed from the time logs and job logs,
  with the arithmetic shown.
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
- **The clawed hide banner is the elders' house's sign, and only that** (owner, in session, 2026-12-04): of the hide banner with a clawed foot crest that hangs on the elders' hut in Jal-Veesa: "we should write down what it is for then and use it for that consistently". Written as one meaning in the sign table of the place-dressing skill: the sign of a tribe's elders' house (where the naheesh gather), on that building alone, in every native place. Uses elsewhere (the wardens' banners at the two outposts, the way-in and weir-head banners at outpost m11, the proving ground's test rig) are faults to re-hang with another piece. Grounded in story/lore/topics/material-culture.md (naheesh, the Root Talk); lore says naheesh are respected but not in power, so the house is where they gather, not a seat of rule. Rulings row `clawed-hide-banner-is-the-elders-house`; no machine rule (the rulings audit has ban and require rules on materials and words, not on a base).
- **Walks and re-checks are hand-driven by an agent, never a blind script** (owner, in session, 2026-12-04): "don't drift into any blind script stuff as part of the checks, we want it to be hand-driven by agents throughout"; "walks must be agent hand-driven! And not done by blind script". The rule: no bulk or scripted still-taking in any check, re-checks included; a row's recorded stands are where the walking agent starts, and it moves and looks by hand between every still. The batch still-taker (tools/ingame/batch.py) was removed.
- **A wall's texture is judged from where a walker sees the wall whole** (owner, #118, 2026-12-04): of Helstrom's Causeway Watch outside wall, which a walk row (F031) called a flat olive field printed with log-end discs: "this looks fine to me? The capture is just close up". A surface is never called flat or wrong from a close-up at a door; step back and look again before opening a row. Recorded in `newworld/places/helstrom/rulings.jsonl` (close-up-texture); F031 is not a fault.
- **A place's story is not boring and is deep in its own lore** (owner, #119, 2026-12-04): of Helstrom's first city design: "in terms of the 'story' of Helstrom and its conflicts, it is boring and doesn't feel very lore consistent. Do a deeper dive into the lore and vibe of Helstrom as a place. Read our quest and story writing rules and skills. Read our main quest story overall ... Don't copy it for Helstrom's story, obviously, but it should be complementary." The rule: before a place's conflicts are written, its lore page, its region's and the topic pages are read whole, with the quest rules and the main plot; the story grows out of what the lore says of that place and no other, complements the main quest without copying it, and fits the buildings and people already planned so that changes are cheap. Helstrom's replanned story was withdrawn by the owner the next day and is a parked draft (the ruling of 2026-12-05 below).
- **A place's most notable building is described inside** (owner, #119, 2026-12-04): of the same design: "It also says nothing about what's actually in the Xanmeer despite the fact that it will be the city's most notable building." The rule: a place's design says what is inside its most notable building, room by room, as a player meets it. Helstrom's Xanmeer is described as built in the city's design table (newworld/places/helstrom/design.md, row 45).
- **Helstrom's central story and side quests are withdrawn for now** (owner, in session, 2026-12-05): "Helstrom: ditch the central tension and story for now. We will come back to it later, as well as side quests. Keep everything else that makes it feel alive but we will properly author its stories and quests further down the line". The rule: a place is built as a living place (its quarters, trades, hours, hearths, housing and things to find) without a central story or side quests of its own until the owner authors them; a drafted story is a parked draft, never the world's truth, a promise or a brief. Helstrom's parked draft is `story/design/quests/lines/helstrom.md`; its place notes, design table and promise list state none of it.
- **The LOD is built once, at the very end** (owner, in session, 2026-12-05): "I also think there is little point in doing LOD until genuinely right at the end, i.e. once that done line is pretty much at the finish, because it is super slow and you will just have to keep redoing it every time something that has a distant model changes". The rule: no LOD build until the walks are done and place changes have stopped; one LOD at the very end; a stale LOD never holds a deploy or a walk. In the skill `world-lod` and docs/PLAN.md.
- **Helstrom's Xanmeer is the city's seat, planned with the whole city** (owner, in session, 2026-12-05): "It feels like it should be an important seat of power building, or something other major thing like one of Vivec's cantons, and/or play some general important role in the lore of the city and in the player's journey/experience of the game (like the Jarl's seats in Skyrim). We will add side quests later but I want it integrated in the city properly from now"; "consider as part of the overall holistic city design ... perhaps the Toh-Reel Ka themselves should be based there rather than in some random mud huts". The rule: a city's great building is its seat, with people, hours and services, planned as part of the whole city's design (what moves to it and what that leaves); the plan is in newworld/places/helstrom/design.md, "The Xanmeer: the city's seat". The suggestion on the Toh-Reel-Ka is taken for the handler's work under her cover (the Tally Room) and not for anything that names the order; the main quest's meetings move there by the quest lane.
- **A village's sick Hist named in talk is sick in that village in the game** (owner, in session, 2026-12-05): of the planned later hearings in Helstrom's Xanmeer changing as the main quest's Hist sickness worsens: "the actual trees in the actual villages they say they are from will need to fall sick in game as well as the main quest progresses to fit with this. Bake this into the plan somewhere so it will get picked up without me remembering." The rule: any hearing, talk, rumour or journal line that names a village's sick Hist is true of the built game: that village's own tree is built as a sick state of that place, falls sick at the main-quest stage the line speaks from, and no line speaks before it. The schedule is `story/data/sick-hist-schedule.jsonl`; each such line is a row in `story/data/sick-hist-lines.jsonl`; `tools/places/sick_hist.py` (tested by `tools/tests/test_sick_hist.py`) fails on a break. In docs/phases/nw-10-implement-major-quests.md, the skills place-story, talk-write, dialogue-write and quest-write, and the parked Helstrom draft.
- **This session's walks burn down known faults and record no new ones, bar the really broken** (owner, in session, 2026-12-05; scoped to this session's walks for #118, made standing by the 2026-12-07 amendment of "Burn down the known work"): "new decision for this session - stop recording new faults from the walks (unless something is *really* broken, like on the level of the huge charcoal grey planes issue from earlier, or the un-enterable houses or doors being off their doorways etc - keep recording those and adding to the pile). Focus on burning down and confirming the ones we know about. This will help with the time to completion". The rule: until this session ends, a walk records a new fault only when something is really broken (the huge charcoal grey planes, un-enterable houses, doors off their doorways); those are still recorded and added to the pile. All other walk effort goes to burning down and confirming the faults already known.
- **Fog, mist and haze stay as they are, everywhere** (owner, in session, 2026-12-05): of Teel-Fen Weir's walk row F003, whose text called "white fog at midday" a fault: "The fog here is fine, it looks nicely like steamy jungle mist/humidity to me. I like the fog/mist/haze everywhere as it currently is". The rule: fog, mist and haze are never a fault in any place; none is recorded, cured or shown under a still to fix. The fog clause of F003 (the rest of the row, the flat green slab, the two people overlapping and the bare sand, stays open) is dropped from the progress page captions by `plain()` in `tools/newworld/stills.py`, which drops any clause naming fog, mist or haze.
- **The proving ground's walk is the block proof, never its looks** (owner, in session, 2026-12-05): "don't worry about fixing the visuals for the proving ground as it is only a temporary place anyway. The walks at the proving ground I think should be about doing the proving itself right? I.e. running the in game test things to test out the quest blocks and connections? This should be hand driven by agents, with log outputs and in-game visuals inspected for results, looped until all the blocks work as you want them to so we can be confident that we can build quests out of them". The rule: The proving ground's looks are never fixed or walked (a temporary place); its walk is the block proof: an agent hand-drives each block's station in game, reads the logs and the screen for each result, and loops cure-and-retry until every block and connection passes. This supersedes any rule that makes hand checks never a gate, for this walk alone. Rows about how it looks (road paint, LOD, door names, dressing) are closed not-a-fault; rows about a block, a quest thing or a connection not working stay. In docs/design/blocks.md, block-test.md and agent-walks.md.
- **Discs are for trades, banners for factions; no town has a mark of its own** (owner, in session, 2026-12-05): "I can confirm they *are* the spiral. We don't have specific markers or banners per town. Discs are for trade signs, banners are for factions (and some banners for trade signs too)." Of the two spiral discs on Jal-Veesa's north gate, placed as the town's mark. The rule: a woven disc is a trade's sign, hung at that trade's door or stall; a banner is a faction's, hung where that faction holds the ground (some banners are trade signs too); no disc or banner is placed as a town's or place's own mark; the held spiral disc (`ArgonianLakeHouse.esl:000010`) stands for no trade and is not hung. Place-dressing "Banners and signs" and town-approaches say so.
- **A walkway end over a sand heap takes a short plank steps piece; the ground stays** (owner, in session, 2026-12-05): of Jal-Veesa's walk row F022: "on jal veesa and the sand heap issue - it is actually fine as it is basically. And the bench next to it. Just add a short plank steps piece leading up onto the walkway (sunk in the ground so it's top edge snaps cleanly onto the deck). Do the same for this sort of thing in future too". Where ground meets a walkway or deck end, a short plank steps piece of the place's own kit is sunk so its top edge meets the deck; the ground is not regraded for it.
- **A small banner or cloth sign hanging flat on a wall is fine** (owner, in session, 2026-12-05): of a walk-film frame captioned "The town's gate marks are easy to find now, but the elders' banner on the upper walk is still a small dark cloth flat on a wall that you only see face on. That part of the banner fault is still open." (a hut wall with a small cloth sign hanging flat beside a door): "Re this, this kind of thing is fine". The lead's reading: a small banner or cloth sign hanging flat on a wall is fine and is not a fault; no row, caption or cure names its size, darkness or flatness. Jal-Veesa F026 is not-a-fault; the elders' banner rehung on a rod today stays. Indexed as S-small-flat-banner-is-fine; every place in `newworld/places/rulings.jsonl`.
- **No second paper playtest after dialogue; written lines are checked against their intents** (owner, session, 2026-12-05): of the paper playtest after a quest's dialogue is written: "It's not necessary. The playtest has already been done with the gist of the dialogue in, so as long as the written dialogue delivers what the gist intended, then this will be fine". The rule: the paper playtest runs on the designed record, whose topics' intents stand for their lines (moment 1), and on the built plugin (moment 3); there is no playtest of the written dialogue. In its place a reader who is not the writer checks every topic's written lines against the topic's intent and the facts the stage's information plan needs the player to learn there, one row per topic (topic, intent, delivered yes or no, what is missing); a "no" goes back to the writer. In the skills quest-system, quest-playtest and dialogue-write, and in story/design/owner-bar.md.
- **People differ as Morrowind's do; lines are not squashed** (owner, session, 2026-12-05): "I definitely do want the stuff about different people having recognizable personalities. Not caricatures per se, but across our people and across our places we want a range of personalities. Some of them, a small number, can be extreme. ... I don't want everybody to always speak in short plain lines because then they'll always just sound the same ... one of the issues with AI writing is that it's often too short ... too concise, and then it ends up being really confusing and hard to read." Each person's sheet holds situation, attitude, what they care about and register; reply length follows Morrowind's measured range for its kind (dialogue-write, "Who a person is" and "Length by kind").
- **No gimmicks in dialogue** (owner, session, 2026-12-05): "Be very careful with these, as they can quickly become kind of stupid and gimmicky ... made somebody say 'my friend' in every single sentence ... I just don't think Morrowind ever did this sort of thing ... I want our overall dialogue to feel like Morrowind's, basically. Or maybe also like Skyrim's ... It's like corny AI rubbish." No trait scales, habits, pet subjects or catchphrases; `personality gimmicks` checks.
- **No check rewards telling a person from a few lines** (owner, session, 2026-12-05): "If you have to be able to tell what somebody's personality is ... concretely from one thing they say ... or even just three things they say ... that feels like it might push it in quite a gimmicky caricature direction". The reader reads a whole place's talk in order and asks whether everyone sounds the same and whether anyone reads as a gimmick.
- **A debt of work is counted in days, never months** (owner, in session, 2026-12-05): "'Months owed' should always be days owed; months sounds silly, it's not granular enough." Said of the Owing (the cutters at Ashgate Landing "count the months they still owe"; a gang-master marks bundles short and adds "a week more"). The rule: the Owing and any debt of work is counted in days everywhere it is said (lore, story, quest records, places, people, talk); a nushmeeko is one day of owed work; a number is said as a person would say it, rounded (four months became a hundred days), exact only where that matters to the speaker and given only where it is needed, keeping people's debts in proportion; calendar months, seasons, ages and how long ago something happened stay as they are. In story/lore/topics/labour-and-bondage.md, story/design/owner-bar.md and the dialogue linter's B26 (`.claude/skills/dialogue-write/bans.yaml`, tested by `tools/tests/test_dialogue_lint_owing.py`).
- **An answer on screen is one or two subtitle lines at a time** (owner, in session, 2026-12-05): "the Morrowind dialogue UI was very different, so it could fit a lot more text on screen at once … for ours, you would need to split a big chunk or wall of text out … 1 or 2 lines that come up at a time, like how Skyrim does it". The rule: an answer is built as several responses of one or two subtitle lines each, cut at sentence ends, never one wall of text. In story/design/owner-bar.md.
- **No arbitrary caps; measure and manage** (owner, in session, 2026-12-05): of "a limit of two heavy jobs at a time": "arbitrary cap. Never do this. Measure and manage properly". The rule: a limit on jobs, sizes or counts is derived from a measurement (memory, time, disk, what the machine was seen to bear) and stated with that measurement; never a round number chosen by feel.
- **Where the record and the built place disagree, the record gives way** (owner, in session, 2026-12-05): of Teel-Fen Weir's promise of five Veesa-Teeleel against the three people built: "can we safely just change the record whilst delivering the quest's core needs? If so we should always do that as it's much cheaper than changing what's built". The rule: Where a record and a built place disagree and what is built meets the quests' core needs, the record gives way, changed everywhere it is said; what is built changes only when a quest's core need cannot be met otherwise. Teel-Fen's promise p14 and its place note now say three (Hulzeeth, Paa-shei and Heem-Jasa); MN03 needs only Heem-Jasa. In docs/design/consistency.md.
- **Lanes land themselves; landing rebuilds nothing; main is checked after** (owner, #117, 2026-12-05): "'Landing' has been the bottleneck before as well … It's always just to do with bad process. You really need to sort this out. You have my clearance to do absolutely whatever is necessary, including overturning earlier rules or rulings related to process, to clear this bottleneck." A lane lands with `tooling/land.sh` once its lane check is green; no queue; `tooling/main_check.sh` checks main after. Overrules the earlier rules that the lead lands lanes one at a time through a queue and that a landing builds or checks places.
- **At each projection tick the lead finds and removes whatever holds the done line flat** (owner, in session, 2026-12-05): "on each of the 2 hourly time measurement and estimation ticks, after the calculations have been done, look at the data behind the 'done' line. If it is not going up as it should be (e.g. it's been flat or very slowly rising), figure out why, identify the bottleneck and fix it. I was doing this job before (e.g. when I asked you to overhaul the 'landing' bottleneck). I want you to do it for me now. Do not guess. You have complete authority to totally overhaul or rewrite any test suites, gates, deploy process, landing processes or any other process equivalents to those things. You know the outcomes I want, those remain the same". The rule: at every two-hourly projection tick the lead, after recomputing, reads the done counts and hours per category in `docs/projection-history.jsonl` against the rows two and four hours back; where done is flat or rising slowly it finds the cause by measurement (never a guess), names the one bottleneck with its numbers, and replaces the process at its root in that tick, with full authority over test suites, gates, the deploy process and landing; it also checks that finished work is being counted. The cron and its prompt are in `tooling/projection-tick.md`. Indexed as F-projection-tick-fixes-flat-done.

- **2026-12-05, a proof is keyed by what the game runs (decided by the lead for the owner under his order of
  2026-12-05, his to overrule).** His order: "complete authority to totally overhaul or rewrite any test suites,
  gates... or any other process equivalents... the outcomes I want remain the same", and, unattended, "make decisions
  for me". The ruling that a quest is built only from proven shapes stands whole: a shape is proven only by a hand
  walk of exactly the records and scripts the game runs. What changes is how "changed" is found: a builder or generic-script change returns to its station only the shapes whose built records or attached scripts it changed. A proof keeps
  the hash of its station's built records in the walked plugin and of each generic script they attach, and the walked
  plugin's sha; a proof made before is re-keyed only from the very plugin file that was walked, while it is kept.
- **2026-12-06, a proof holds across a uniform change a walk has exercised (decided by the lead for the owner under
  the same order of 2026-12-05, his to overrule).** A station's proof holds across a builder change when its built
  records differ from the records it was walked on only in fields that a station hand-walked on the new build has
  exercised, and it attaches the same generic scripts, unchanged. `python3 -m tools.questform proven --rekey-by-diff
  <plugin>` diffs each station's records field by field (record type and field, as `NPC_.SNAM`, a person's factions)
  between the kept plugin it was walked on and the new one, and carries the proof over only then; any other change
  sends the station to be walked. A hand walk names the fields it exercised (`proven --hand <station> --fields
  NPC_.SNAM,NPC_.ACBS.template ...`). First use: the builder's law cure (every new person's factions written on its
  own record) was walked at pg01, pg02, pg08 and pg13 and carried to the other stations by the diff. The rulings it
  leans against, named for the owner: a shape proven only by a hand walk of exactly the records the game runs (above),
  and no pass computed from state in a check.
- **Nesh-Deeka keeps the city's runners, in the Runners' Room** (owner, in session, 2026-12-05): of her cover as the assembly's tally-keeper in the Tally Room, "AI agents seem to be obsessed with bureaucracy and tallies and roles… It is not at all black marsh in vibe"; to the lead's proposal that she keep the city's runners, "Yes to the Runner Room thing. She'll need some dialogue topics you can ask about as well, for her to either uphold the cover story (if you haven't gotten to her in the main quest yet) or explain the 'Runner Room' name and cover story to you if you have joined the toh-reel-kah." The rule: her cover is keeper of the city's runners (who carry word and small loads between Helstrom and the towns) in the Runners' Room behind the Xanmeer's throne, said so everywhere; her topics, shown by gate on Toh-Reel-Ka membership, uphold the cover before the player joins and explain the name and the cover after. In story/design/owner-bar.md (Writing: not bureaucratic), Helstrom's rulings.jsonl and MN05.
- **The opening offers one topic at a time** (owner, session, 2026-12-05): "Okeeh initial new game topics first needs to just be the one about your name, then your trade, then unlock the others". The rule: at a new game Okeeh offers only the name topic, which opens the character menu; then only the trade topic and its answers; once the trade is picked, her other topics (Where am I, Who are you, the Owing, a Hist, Jal-Veesa) open, by the quest form's gates on MN01's stages. The lead's reading, labelled as his: a first conversation that sets the character up offers one topic at a time. In story/design/owner-bar.md (People and talk) and MN01. Superseded in part (owner, chat, 2026-12-07): "it should just come up with the race picker and face and body creation screen first, like normal, but then not ask you for your name, and then you only get named when you speak to Okeeh": the race, face and body screen comes at the new game with no name asked, and Okeeh's name topic opens the name entry alone.
- **The world's plants are a fixed base beside the ground** (the lead, for the owner under his order of 2026-12-05 to make decisions for him, his to overrule; 2026-12-06): his words on plant edits, "it would be madness to re-place everything else", and his rule for the ground, "a fixed base, never regenerated unless the owner asks, every change a local patch". A change to the road verges re-placed every plant of the province on 2026-12-06 and moved 756 of the 1,436 world plants round Helstrom. The rule: the placement as it stood at 00:22 that night is pinned with the ground (`newworld/sources/ground_base.json`); the `place` stage never runs again unless he asks; a changed placement rule reaches the world only in the cells a row of `newworld/sources/flora_patches.jsonl` names, by the `flora-patch` stage, which prints each cell's things kept, added and removed before it writes. In the world-build skill.
- **A creature's borrowed race is a fault only where it is really jarring** (owner, in session, 2026-12-06): of the Black Marsh crocodiles, "they are basically reskins of wolves - they run around and move like wolves and even bark and howl like them"; then "They're only a problem if the behaviour and sounds will be really jarring like with the crocodiles. If the behaviour and sounds look and sound enough like the animal then it's fine", and "Don't bring me nexus candidates just sort it all out yourself." The rule: a mod's creature that wears a vanilla race is judged by whether that race's gait and voice are really jarring for the animal; a jarring one is replaced by a proper version in a mod we hold, else by our own record change (a fitting vanilla race, or its sounds swapped or silenced), a new mod only by the normal sourcing rules; the fine ones go on the ecology check's allow list (`BORROWED_RACE_ALLOWED`, tools/newworld/ecology/anim_audit.py) with a one-line reason; no candidate lists for him. Done 2026-12-06: crocodile and wamasu (wolf race), marsh turtle and haj mota (mammoth race), tree viper (chaurus race) moved to Here There Be Monsters' own-race creatures; lizards (skeever), big cats (sabre cat), forest spiders (frostbite spider) and forest guardians (flame atronach) kept.
- **The opening's spells come from our magic plan** (owner, in session, 2026-12-06): "The spells you get for naming magic skills or choosing a profession for magic skills in the opening: these should ideally be low level spells from our magic plan - I.e. not just generic 'flames' and healing or whatever, but from the list of more Argonian relevant magics that we've authored. Part of immersing you in the world immediately". The rule: Each school's opening spell (MN01, a trade or a named magic skill; newworld/story/data/opening-school-spells.yaml) is the magic plan's native Novice spell of that school where the plan authors or adopts one (Sludge for Destruction, Conjure Mudcrab for Conjuration), never a generic Skyrim spell when a plan spell fits; where the plan has no native Novice spell of a school, Skyrim's novice spell on the plan's native list stands, with the reason in the table. Alteration (Oakflesh), Illusion (Clairvoyance) and Restoration (Healing) keep Skyrim's, as the plan has no native Novice spell of its own there (Swift Swim and Water Walking are Apprentice and Adept); Sparks stays Dralin's tome.
- **Out of the barge hold at Ashgate the first person met is Dralin** (owner, in session via the lead, 2026-12-06): "Ashgate - looks like the first thing you see when you come out of the hold is hara jeel. That makes it seem like they should be part of the opening, but they're not, they're a random side character, so they should be somewhere else. The first person you should encounter after leaving the hold should be Dralin." Done: Dralin Uveran's day stop from 9 to 15 is on the landing at the jetty's land end, where MN01 already sets his speaks-first spot, and his afternoon from 15 to 19 is by his hut, where the road scene with Naa-wulm plays. Hara-Jeel's day stop stays aboard (she sleeps in the hold, and a ship's people keep to their side of the gangway) but moves from the deck between the hold door and the gangway to the bow, behind a player who steps out facing the gangway.
- **No quest creatures by Ashgate's landing** (owner, in session, 2026-12-06): of main quest 1's two mudcrabs on the river bank below the landing and its young crocodile, "Yeah just edit this out and leave the mudcrabs and crocodile further away (which I think was already done) so you don't get attacked in the camp or by the landing". The rule: MN01 places no creature of its own at Ashgate Landing (outpost-m13-m65); its cast, placements, the place's promise and its record's dangers note no longer name them; the world's wild creatures are the only ones about, and none stands where it can reach the camp, the landing or anyone on them. In Ashgate's rulings.jsonl and MN01.
- **The opening's spells come from our magic plan** (owner, in session, 2026-12-06): "The spells you get for naming magic skills or choosing a profession for magic skills in the opening: these should ideally be low level spells from our magic plan - I.e. not just generic 'flames' and healing or whatever, but from the list of more Argonian relevant magics that we've authored. Part of immersing you in the world immediately". The rule: Each school's opening spell (MN01, a trade or a named magic skill; newworld/story/data/opening-school-spells.yaml) is the magic plan's native Novice spell of that school where the plan authors or adopts one (Sludge for Destruction, Conjure Mudcrab for Conjuration), never a generic Skyrim spell when a plan spell fits; where the plan has no native Novice spell of a school, Skyrim's novice spell on the plan's native list stands, with the reason in the table. Alteration takes Lesser Swift Swim, the Novice step authored of the plan's native water line (Swift Swim is Apprentice); Illusion (Clairvoyance) and Restoration (Healing) keep Skyrim's, which are on the plan's native lists at Novice; Sparks stays Dralin's tome.
- **Core exchange first** (owner, session, 2026-12-06): "Like with Okeeh, some of dralin's topics should be in sequence, with the general ones only unlocked when you've been through the core sequence first. What other dialogue should be like that during quests too? Key shape to get right across currently authored quests and going forward. Am sure Skyrim does it". The rule: Core exchange first: while a person's core exchange of a quest is open (a first meeting the quest stages, the naming, the offer, the choice, the report back), that person offers only its topics, each step opening the next; their general topics, other quests' topics, place talk and rumours return when the stage moves on. Written as core: true on the record's topics; the compiler refuses a general topic at a core stage; the builder (CoreHolds) holds every other player-chosen response of the person by GetStage != n. Skyrim's Blocking branches do the same (728 in 249 quests). In story/design/owner-bar.md (People and talk), docs/design/quest-form.md, blocks.md, quest-write and MN01 to MN05.
- **Whoever would take the initiative leads** (owner, session, 2026-12-06): "Dralin's 'talk first' greeting seems to just say 'yes, Sera' then give you a topic for 'I came off the barge'. This feels odd. If someone is talking first to you then they should be leading the conversation. He should recognise you and be talking to you, not waiting for you to prompt him and tell him you came from the barge. generally, people who you would expect to be taking the initiative in the conversation (through quests or sometimes for other reasons I guess) should do so". The rule: Whoever the player expects to take the initiative leads: a person who speaks first says their own opening line (they know the player and say what they came to say) as the start topic of a Blocking branch, never copied as a topic the player starts or under a greeting (speaks-first-leads); anyone else who leads (one who sent for the player, one the player is brought before, a guard who stops them, one reacting to what the player did) opens with a greeting gated to that stage, which the player's first prompt answers. In story/design/owner-bar.md (People and talk), quest-form.md, blocks.md, quest-write and MN01, MN02, MN04.
- **Quest topics head the menu** (from the owner's walk of MN02, reported by the lead, 2026-12-06): (walk of MN02, reported by the lead) quest topics listed after the four place topics, so the menu must be scrolled to find them. The rule: A quest's topics head the dialogue menu: quest topics at topic priority 60, place talk and rumours at 40, as Skyrim's quest-line topics (50 to 99) sit above its town talk (30 to 40). In quest-form.md.
- **Hostile guards attack on sight** (owner, session, 2026-12-06, of MN04 at Karsh-Naal Camp): "They should attack on sight. If they 'see you at the pouch' it means you were sneaking and then have been seen. I.e. they attack on sight: they couldn't see you, then they do, then they attack you." Nothing changes in the camp or the quest; MN04's record and walk plan say it so.
- **Guards never speak of a Jarl** (owner, chat, 2026-12-06): "I noticed guards saying 'by order of the Jarl, stop right there'". The rule: Our guards never speak Skyrim's guard talk: no Jarl, hold, Thane or Skyrim. Their arrest exchange and shouts are our own (ArgoniaNWPlaces CrimeTalk, as Dragonborn gives Solstheim's guards their own quest and dialogue faction), worded by the place's law: native places the Owing under the elders, foreign places the Archwardens' cells; guards are never in GuardDialogueFaction nor of a GuardVoiceTypes voice; the place check (guard_talk_problems) and tools/tests/test_arrest_talk.py fail otherwise.
- **Quests can be finished by directions alone** (owner, chat, 2026-12-06): "Throughout, it must be theoretically possible to complete all quests by following people's directions (which should get recorded in the journal), plus standard wayfinding things like road signs and in-game fast travel network, rather than just blindly following the quest markers. [...] when you're sent somewhere the quest giver just needs to tell you how to get there (if it's far away this should include fast travel option - like boat from X to y then to z then follow the road north etc - and an on-foot option), and for that to be recorded in your journal, and to be correct against the actual game/world. [...] the location you're going to could be a dialogue topic with other relevant people who you might expect to know about the place, so you can get supplementary directions from them too. [...] some initial quest-giver directions could be like 'ask around in stormhold for rumours of a cave nearby. You may need to grease some palms' [...] Earlier rulings about Morrowind style directions still stand." The rule: every stage that sends the player to another place carries `sends`, told by the giver and written in the journal (a way on foot; for a far place the travel network's way too), measured true against the world by `tools/questform/directions.py`; a compass word along a named road is fine anywhere; markers stay ([quest-form](design/quest-form.md), "Directions").
- **Ask around for a place** (owner, chat, 2026-12-06, same message): people who would know a quest's destination hold a topic about it with their own directions; a giver may name a town to ask in, where several people hint and tell on a Speech check or a bribe, the telling written in the journal ([blocks](design/blocks.md), "Ask around").
- **Player settings for markers, fast travel and cities** (owner, chat, 2026-12-06, #118): "Find out if there is some inbuilt setting for toggling quest markers on/off. Same for map-based fast travel. If not, implement one for each so I can try it out. ... The 8 major cities should be marked on the map from the start so you've got something to aim for, but also give me a setting to turn that off as well (I guess these should be 'MCM' settings or something? I'm not sure, you decide". The rule: the MCM page "Argonia" (MCM Helper, quest ARG_Settings) has three switches: quest markers (compass, map and floating; the compass itself stays), map fast travel (paid passages such as boats work either way) and the eight major cities on the map (Archon, Blackrose, Gideon, Helstrom, Lilmoth, Soulrest, Stormhold, Thorn: shown from the start, fast travel only once found, as Skyrim shows its hold capitals). Defaults: all on. A quest still gives a marker for every stage; the switch is the player's choice to hide them.
- **The compass bar starts off; a small dial shows the facing** (owner, chat, 2026-12-06, #118; the later ruling over "the compass is back on" of the walk of 2026-11-07): "I am planning for us to turn the top-of-screen compass bar off entirely in the HUD settings btw so make the game start for me with that as default. Are there any mods or anything in settings for base game or one of our existing mods for just a minimal compass type thing just to show what direction you're facing (in terms of compass directions)? That would be useful". The rule: the game starts with the compass bar off (the prefs stack.ps1 lays, and the Argonia page's fourth switch "Compass bar", default off). Neither the base game nor a mod we held had a heading-only readout, so Simple Compass Hud Widget (Dylbill, Nexus 66178, with Dylbills Papyrus Functions) shows a small dial whose needle gives the facing. Quest markers still show on the map and over the target.
- **One command puts everything ready onto the play machine; plain words for it** (owner, chat, 2026-12-06): "the language is annoying. 'A seal that lays whole' sounds like a seal laying an egg! Use plainer English. I don't really get it anyway. Can't you just plan and sequence properly so that when the play machine is ready for a new lot of stuff to be put on it, you then just...put everything on it? Whatever's ready at that point." When the play machine comes free and a walk is next, `tooling/update_play_machine.sh` builds what changed on main, checks it and copies everything ready onto the machine in order, or changes nothing and names the faults; people read "the checked build", "update the play machine" and "the build check", never coined nouns ([process-history](design/process-history.md)).
- **Work is delivered and walked by agents; the path is designed once, in plain English** (owner, chat, 2026-12-06): "I don't care how you do it, what I care is that you deliver work and get it walked by agents on the play machine. I don't want that held up by any bad patterns or processes. Sort it out. It still looks like a weird patchwork to me. Don't be afraid to design again from the ground up." And: "I never know what build, land, lay, stage, deploy etc any of that I don't know what it means, use plain English for everything." The path from a finished change to an agent walking it is one design ([process-history](design/process-history.md), at its top), with nothing a person must start or wait on by hand, and every word a person reads is plain English with no coined process nouns.
- **Never "names" as a verb of saying** (owner, chat, 2026-12-06): "ai agents overuse 'names', as in 'names the fault' or 'names the antagonist' or 'the villain is named' or using name in various other ways like this. Should use a variety of different constructions to express these sentiments instead." Never use "names", "named" or "naming" as the verb for saying, listing or pointing to something ("names the fault", "names the antagonist", "the villain is named", "named in the record"). Use a variety of other constructions, and vary them from one sentence to the next: says which, tells you who, points to, lists, shows, gives, calls it, introduces, mentions. A character having a name ("her name is Tsaxi-Rei", "a boatman named Aweeta") is fine; the tic is the verb. Prose linter B27 warns. Recorded in [owner-bar](../story/design/owner-bar.md), "Writing"; lint B27.
- **Plain English for everything the owner reads; no process words** (owner, chat, 2026-12-06): "I never know what build, land, lay, stage, deploy etc any of that I don't know what it means, use plain English for everything." In anything the owner reads (issue posts, plans, reports, documents, in-game text), use plain English for everything: the process words build, land, lay, stage, deploy, seal, gate, lane and preflight are replaced by what happens, in plain words ("put onto the play machine" for deploy; "checked and added to the main copy" for land; "the part of the world that was changed" for lane). He does not know what these words mean. Prose linter B28 warns, run with --owner-facing, and owner_inbox.py runs it on every post and comment. Recorded in [owner-bar](../story/design/owner-bar.md), "Writing"; lint B28.
- **Say "the game files", never "the build"** (owner, chat, 2026-12-06): "I don't know what 'the build' is either." In everything a person reads, "the build", "the checked build" and "the build check" become "the game files", "the checked game files" and "the game files check" ("the game files were made and checked", "making the game files stopped on a fault", "update the play machine"). Script names, flags and state paths keep their names. This replaces the wording of the 2026-12-06 ruling that said "the checked build" and "the build check". Prose linter B28 now says so; recorded in [owner-bar](../story/design/owner-bar.md), "Writing".
- **Quest walks carry the places' owed checks** (owner, chat, 2026-12-06): "Quest walks can do incidental place checks as well btw if there are any owed - they are walking in the places after all, and taking stills, so they might as well be checked for anything else they usefully can be at the same time. Just more efficient." Before a quest walk, each place on its route has its `STATE.md` in-game list and open fault rows read; those stills are taken on the way and recorded against the place's rows, and the walk queue entry lists the places (docs/design/agent-walks.md, "A quest's walk").
- **Agents know up front what their change is tested on** (owner, chat, 2026-12-06): "No set of game files has passed its test since 09:19?? ... That would be a crazy long time for nothing to pass. How do we give agents what they need to know up front so they can design their work to work first time rather than failing tests later and then finding out?" Agents are told before they start what their change will be tested on, by kind of change, in one plain sentence each with its one command (docs/design/what-your-change-is-tested-on.md); every red found only after a change reaches main becomes, the same day, a sentence on that page and a check an agent can run on its own change first.
- **Directions said in many shapes** (owner, chat, 2026-12-06, reading the directions of MN03 to MN05): "I can see a writing issue straight away - overuse of the 'a good walk'/'a fair walk' format. This is like the problem we had with 'I'm to' earlier. We need to have a wider variety of different ways of expressing this, not just one or two all of the same shape (and don't just swap for one other thing because then that will be overused instead). Check Morrowind and Skyrim for inspiration and phrases." The rule: Directions are said in many shapes, as Bethesda's givers say them: mostly by landmark and leg, distance words the exception; no one shape of saying distance or route is overused across a quest line or a place's people (a lint cap measured from Morrowind's own spread), and a replaced phrase is not swapped for one other.
- **Directions follow the journey as walked** (owner, chat, 2026-12-06, reading the directions of MN03 to MN05): "Agreed that these clearly need more landmarks. I am pretty sure I would miss it if I were just told 'a good walk east'. We need to be referencing specific landmarks and thinking through the journey step by step as the player will make it." The rule: Directions are written from the journey as walked, step by step: the leaving point, each turn or decision, what the walker crosses and passes in order (bridges, fords, streams and which way they run, forks and signposts, travel stops, built places in sight and the side of the road or water they stand on), and the arriving landmark; only drafted places and what the world itself shows are named.
- **The first trip to Helstrom is by rootworm only** (owner, chat, 2026-12-06, reading the directions of MN03 to MN05): "For the first Helstrom visit in the main quest, they shouldn't tell you the on foot directions, they should just tell you to take the rootworm because the overland route is too dangerous for you right now." The rule: The first trip to Helstrom in the main quest is told as the rootworm only, with the reason that the overland way is too dangerous for the player yet; a send may have a travel route only when its line says why (this replaces the rule that every send also tells a way on foot, where the two differ).
- **A named person is a topic of the place's people** (owner, chat, 2026-12-06, reading the directions of MN03 to MN05): "When you've been given a specific person's name in a quest and told they're in a place (e.g. Helstrom), we should make it so that most people in that place have that person's name as one of their general topics and will tell you what they know about them and give you directions to them (or something could also say they don't know, if we would expect that [person] not to know, but generally most should, to help you find them)." The rule: When a stage sends the player to a named person at a place, most of that place's talkers have that person's name as a topic while the stage holds, each telling what they would know of them and the way to them inside the place, in their own words; a few, where it fits who they are, say they do not know; unnamed crowd people give the shortest pointing answer in the place's voice; checked by count per place and the building and way told existing.
- **Routes pieced together; a minor place by its major place** (owner, chat, 2026-12-06, reading the directions of MN03 to MN05): "'No road and no boat or rootworm link the whole way' - that rings alarm bells for me. It shouldn't only have options for 'fast travel whole way', 'road whole way', or off road walk. It should be able to piece together directions from a combination of things. E.g. road south to x, then from there a boat to y, then a boat to z, then ask around (or then walk east until you hit a river, then follow the river south, etc) that sort of thing, whatever combination makes most sense. When going to minor places near more major places (e.g. a cave near a city, a ruin near a town) I'd expect generally they'd direct you to the more major place and tell you to ask around (and we'd then need to make it so people in that place can give you directions). [...] we want variety with this remember, like sometimes you should have to speech/bribe people to get local directions, etc. I guess that's part of quest authoring." The rule: Routes are pieced together from whatever makes most sense: roads, boats, rootworms, rivers or coasts to follow, and walks between; a minor place near a major one is reached by sending the player to the major place and asking around there, where its people give the last stretch; some local directions need Speech or a bribe, varied across a quest line by the author.
- **No paces; a compass point is a broad brushstroke** (owner, chat, 2026-12-06): "I overruled that paces thing, we don't actually want paces anywhere I don't think, pretty sure Morrowind never did. Compass directions are ok as broad brushstroke but rarely the whole set of directions (can be if close, like the hide west of the Weir for that quest, and broadly if far, e.g. 'it lies far to the north west of here' as long as there are then proper directions too)." The rule: No paces anywhere. A compass point is a broad brushstroke: alone only for something close by (the hide west of the weir), or as the opening of a far way ('it lies far to the north-west of here') followed by proper directions.
- **Directions are checked by agents, not a tool** (owner, chat, 2026-12-06): "We shouldn't have an automated tool checking against the world anyway, it won't be able to get the nuance, just have agents check against the world themselves." The rule: Directions are checked by agents against the world, never by an automated tool judging the prose: the author walks each journey on the world's data and writes from it; a fresh reviewer follows the written directions and journal alone, leg by leg, and says where a player would go wrong. Tools only lay out what a walker meets.
- **Undrafted places may be landmarks** (owner, chat, 2026-12-06): "Also they can reference places that haven't been built yet as well, if they will be genuinely good landmarks/way points, as we will come on to build them later." The rule: A place not yet drafted may be named as a landmark or waypoint where it will be a good one; each use is listed for that place (promised as a landmark by the quest, seen from where) so its draft carries the promise.
- **The next places in main-quest order** (owner, chat, 2026-12-06): "For the next slice of places, record in the plan that we want them to be done in the order you would get to them through the main quest following the directions (walking or fast travel or a combination), including if you were just passing through." The rule: The next slice of places is drafted in the order a player reaches or passes them through the main quest following its directions, on foot, by travel or both.
- **A way out is told so it can be picked out** (owner, chat, 2026-12-06, on Heem-Jasa's line): "Should say which road the Ushaan Camp road is as well - is it north, east, south, west? How will I know which one it is? Is there a sign? Consider this for all such directions." The rule: a road, gate, path or street is told with the side of the place it leaves from or the landmark beside it, and its signpost; a road relied on with no sign there is a signpost owed.
- **One way out per route** (owner, chat, 2026-12-06): "That sentence doesn't make sense to me. Do we have others like it too? Need rules about this. (on "Leave by the walks off the north road and follow the road south")" The rule: A route leaves by one way out, told so the player can pick it out; never a second road named by compass as a waypoint in the same leg. Each leg is one road, walk or path, from what he sees to what he reaches.
- **Signs and roads do not act** (owner, chat, 2026-12-06): "'the signpost's arm for Teel-Fen Weir shows the way' breaks the personification rule." The rule: A sign, signpost, arm, banner, road, street, lane or walk never acts (shows, points, leads, brings, takes you): the player takes the arm marked Teel-Fen Weir, walks the lane to the square. Lint B01.
- **No tag by negation** (owner, chat, 2026-12-06): "'You will go by the rootworm and no other way' - 'and no other way' is sort of annoying here for some reason, and I think I would find that shape of followup annoying everywhere so figure out a rule against it in the writing rules." The rule: No emphatic tag by negation after a statement ("and no other way", "and nothing else", "and no one else", "and not before"): say the thing once. Lint B29.
- **A street is pointed out, not named** (owner, chat, 2026-12-06): "Directions in Helstrom - how would the player know which one market street is, or which way is 'up'? Same for 'climb the main street to its very head'. Same for asking about keel-ra, player wouldn't know which one market street is or hist road." The rule: A street's name is never the instruction: say what the player sees where he stands (what stands at its mouth, whether it climbs, what it runs toward, left or right at a junction he is walking through); the name may follow once it is pointed out; up, head or top only with uphill or downhill said where the slope is plain.
- **Keep stays capped in directions too** (owner, chat, 2026-12-06): "'Nesh-Deeka keeps the city's runners' - breaks the 'overuse of keeps' rule, check the rules." The rule: The cap on keep for running or occupying a place holds in directions and find-person lines too: say what the person does there (sends the runners, runs the lodge, works the stall); Nesh-Deeka's title, keeper of the city's runners, is used sparingly.
- **Left or right when the way climbs** (owner, chat, 2026-12-06): "'and follow it uphill' wouldn't hurt to say if you're turning right or left to do this." The rule: Where a line turns the player onto a way uphill or downhill, it says whether he turns left or right to do it, from the way he is walking.
- **A response is a line or two on screen** (owner, chat, 2026-12-06): "Remember with all of these in the dialogue display they should be split so there's only ever a couple of lines on screen at once, like Skyrim does." The rule: Every response shows as a line or two on screen: no sentence over 150 characters, and sentences packed into responses no longer than Skyrim's usual (median 64, nine in ten under 120); a long sentence is split by the writer, since the builder cuts only at sentence ends.
- **What a giver mentions can be asked about** (owner, chat, 2026-12-06): "she should then have a dialogue topic added for you to ask about what the rootworm is, and she should tell you (and she gives 25 gold for the fare at that point)" The rule: A giver who mentions a thing the player cannot yet know (the rootworm) gets a topic to ask what it is, answered by her; a giver who sends the player by a paid travel gives its fare. MN04: Vosh-Leera's How do I get to Helstrom? becomes What is the rootworm?, and she gives 25 gold for the fare (the hundred for the work stays).
- **Street name signs case by case** (owner, chat, 2026-12-06): "Actually no to street signs in helstrom ... I don't think it fits the vibe of Helstrom, which is more organic and mysterious. We could have them in the more 'organised' cities like Gideon and Archon; place drafters should decide case by case based on what their place is supposed to feel like." The rule: Street name signs inside a place are the drafter's call by what the place should feel like: none in Helstrom (organic, mysterious); they may stand in ordered cities such as Gideon and Archon. Junction signposts on the world's roads are not affected.
- **Helstrom's local map shows door names** (owner, chat, 2026-12-06): "Yes to checking that the game's local map works in Helstrom as Skyrim's does (door markers show each trader's and hall's name). No written guide to the city: that's corny." The rule: Helstrom's in-game list carries a check that the local map shows each trader's and hall's door marker by name, as Skyrim's cities do; no written guide to a city is made.
- **Keeps for a charge, in the lint** (owner, chat, 2026-12-06): "'Keeps' overuse should have already been in the rules, check it." The rule: Keeps, keeper and minds for a person's charge or trade are capped as keep for a place: say what the person does; keeper of the city's runners stands as Nesh-Deeka's cover, used sparingly. Lint B31.
- **A term is explained the first time** (owner, chat, 2026-12-06): "Nesh-Deeka is in charge of the city's runners, who carry the elders' word out to the towns. (approved rewrite)" The rule: The first telling of a term the player cannot know (the city's runners, the Owing, root-herald, Sedge-Wardens) explains it in a clause.
- **Responses packed to Skyrim's measure** (owner, chat, 2026-12-06): "count how Skyrim does it. Yours looks a little shorter than necessary. Presumably we will have some automated tool for this when doing it properly." The rule: The builder packs whole sentences into responses within 120 characters (Skyrim's 90th percentile of 44,470 responses), never cuts a sentence; one sentence may run to 150 (its 99th percentile); the writer writes plain sentences, never breaks by hand.
- **MN04's rootworm text approved** (owner, chat, 2026-12-06): "With the above sorted, approve, and update all relevant skills accordingly" The rule: MN04: Vosh-Leera's Helstrom report and her What is the rootworm? answer are the owner's approved text, applied as written; she gives the hundred and twenty-five more for the fare.
- **Keep only literally** (owner, chat, 2026-12-06): "That 'keeps' rule is too narrow then. It should ban any figurative use of 'keeps' like that. For me, I'd only really ever use it for things like 'he keeps his wine in the cellar', like that quite literal use of it. Or 'she keeps her dagger close by'. That meaning. No others." The rule: Keep, keeps, kept, keeping and keeper only for literally storing or holding a thing somewhere; every other use is out (a charge or trade, keeper of, keeps watch, keeps to, keep on past, keep east). Nesh-Deeka is in charge of the city's runners. Lint B31 flags every use; the writer or reader passes the literal ones. Our documents' prose too.
- **Hold only literally** (owner, chat, 2026-12-06): "Same for the 'holds'/'hold' rule, as a verb only use 'hold' in literal contexts. Perhaps very occasionally things like 'hold the line' are ok, or established idioms like 'hold your tongue' or 'hold yourself back' or whatever, but never as a general purpose figurative use like 'a crocodile holds the eastern shore' or any of that nonsense." The rule: Hold, holds, held, holding as a verb only for literally holding a thing (hand, container) or a set idiom used rarely; never occupying, ruling, believing, containing in the abstract or lasting. Lint B32 flags every use; the writer or reader passes the literal ones and the idioms. Our documents' prose too.
- **Burn down the known work; a failed cure is the same work** (owner, chat, 2026-12-06 and 2026-12-07): "Like 50 or 60 items of new work turned up in the last few hours, according to the graph. Let's stop finding new faults and focus on burning down the known ones. If a 'fix'/cure is delivered but then it hasn't worked in game, that's not new work, it's the same work as before."

"Add no *new* work unless it is something that stops a player going on or looks very visually broken (on the same level of 'broken' as e.g. doors not attached to buildings, things substantially sunk in the ground or hovering in the air when they're not supposed to, people clipping through each other or walking through walls, obvious visual artefacts/bugs like the earlier 'screen blocking charcoal grey planes' issue). A fix that fails in the game is not new work, it reopens its own item - this includes if a fix has technically been delivered but the goal of the original item still has not been met (e.g. for an item like 'can't get into building', if you added a door but the door was found to be in the wrong place or badly seated then that should reopen the item not be new work, as the intent of the original item was to have a correctly implemented entrance to the building). Feed each walk's lessons into the skills, obeying the rules about updating skills per Claude.md. When doing so, decide whether it will be most sensible/efficient to add to an existing skill or to break a skill into >1 sub-skills, per our skills network/system approach." (owner, /goal, chat, 2026-12-07) Work burns down the known pile: walks prove owed items and do not hunt for new faults; a cure that fails in game reopens its own pile item (`work_status.py reopen <id> --evidence <why>`, with --redo when the cure must be made again; `faults add` reopens the ledger's own row), never a new item; an ask that is the same work as an earlier one is merged into it (`work_status.py merge`). A walk adds a new item only for something that stops a player going on or is plainly visually broken (a door not attached to its building, a thing sunk in the ground or hovering, people clipping through each other or walking through walls, an obvious artefact such as the grey planes that blocked the screen). A cure that fails in game, or was delivered but leaves the original item's intent unmet (a door added but in the wrong place or badly seated, for an item about getting into a building), reopens its own item and is never new work: the item is judged by its intent. Each walk's lessons go into the skill that owns the step; when a skill has grown past one job it is split into sub-skills the map routes to, instead of appended to.
- **Directions are never walked in the game** (owner, chat, 2026-12-07): "I'm not sure about getting an agent to walk the directions that people give you in-game. I just think that harness will be too buggy in itself. I'm happy with the on-paper checks we've already done ... checking the directions against the world data. That is the case for everything to do with directions going forward. Don't make an agent walk them." The check of directions is the paper one: the author follows each way against the world's data and a fresh quest-reviewer follows it leg by leg. Written into quest-write, quest-review, quest-build, dialogue-write, talk-write and quests-on-a-world.
- **The quest walk is the block proof; a station only narrows down a fault** (owner, chat, 2026-12-07, asked; the lead's decision on his lean): "if we're walking quests in the game anyway, then do we really need the proving ground at all? Aren't we kind of duplicating if we're testing something in the proving ground and then testing it on the actual quest as well? Why not just test it on the quest?" A proving-ground station is made only to narrow down a fault a quest walk found and could not explain. A shape counts as proven when a station or a quest walk has passed using it (`proven --quest-walk`); nothing refuses a quest for a shape no station has walked. The open station items left the work pile (`work_status.py drop`); station pg24 folds into quest MN04's walk. This ends the 2026-12-05 rule that the proving-ground walk is the block proof, for every station but one made to narrow down a fault.
- **Messages are a few words** (owner, chat, 2026-12-07): "Literally just put one or two tokens as a placeholder. I'm not reading these. Apply this rule to all subagents as well. It should override all other rules about message styles." The lead's and every subagent's return is a few words: verdict, item, sha or path; a shortfall is the word SHORT and its item; details live in ledgers and files. Text the owner does read (issue posts, owner checks) stays full plain English.
- **Whether a way exists on foot is never judged in the game** (owner, chat, 2026-12-07): "Beware of this shape of thing going forward (walk agents claiming something is unreachable on foot just because they can't find a way to it), they are not reliable sources of evidence for that kind of check and other tools should be used instead. That's why I want them to mostly move around by console. Make this hold going forward." Also: "I explicitly do not want these 'walk' agents to actually do more than a few steps of walking around as they are notoriously bad at route finding." The rule: an agent in the game moves by console to beside the thing and does only the last few steps and the act itself (E, talk, pick, fight) by play; whether a way exists on foot is settled by the place's walking mesh and the collision floor under it (`python -m tools.places reach`, probe --mesh, playwalk); a fault of the kind "cannot reach / blocked / no way to" is recorded, and a place changed for it, only with that measurement (`faults add --route-evidence`). Stands in CLAUDE.md, the agent definitions, place-walk and its pointers, tick.md and lead-guidance.md.
- **A quest walk goes through the whole quest, forcing past blocks** (owner, chat, 2026-12-07): "I think they should be trying to go through the whole quest, and if they come to a non-blocking fault, record it on a list. If they come to a blocking fault, then unblock it by doing set stage or something with the console else or whatever, so that they can move past the block and get the quest to the state that it needs to be for the next bit, and then continue from there, so that they can go through the whole thing or as much of it as possible and write down all the faults, blocking and non-blocking, that they find, then get those fixed, then rewalk, then repeat." Every quest walk runs start to end: a fault that does not block is listed and the walk goes on; a block is listed, passed by console (setstage, startquest, additem, moveto) with each forcing written down and the state it set (walkfilm forced), and the walk goes on from that state; the hand-back is one list of every fault, blocking or not, and of what was forced; the faults are fixed and the quest walked again, until a walk reaches its end with nothing forced (walkfilm result). A forced walk proves nothing it forced past.
- **Each quest is walked alone, with its seam** (owner, chat, 2026-12-07): "We should be testing each quest one at a time, including that there's seams between them, i.e. that it starts the next one. We don't need something to walk through all of them sequentially, because ... when we're then testing the final quest, it's going to have to run through the whole 50-hour game." A quest is walked alone: a new game, the console sets the state it starts from (tools.questform.startstate: the earlier quests' stages that start it, the things it expects held), the walk runs from its first stage to its end and stops once the next quest is seen started; a walk after a cure goes by console straight to the cured stage; never one walk through several quests.
- **Only owed quests are walked** (owner, chat, 2026-12-07): "don't order walks that aren't owed. So if 3 and 4 are owed, fine, run 3 and 4 back-to-back, but don't run 1, 2, 3, and 4. Or if just 4 is owed, just run 4." Only owed quests are walked; owed quests that follow one another may be walked back to back by one walker in one game; an earlier quest is never walked to reach a later one: the console sets the start state.
- **Search thoroughly before calling anything absent** (owner, chat, 2026-12-07): "always do the thorough search version, especially important if you are looking to rule something out/decide if something is there. This could have cost us a lot of duplication." Before saying something is missing or ruling it out, search thoroughly: plan_find read to its end, then a find agent over the whole repo, data, skills, rulings, git log and past sessions with synonyms; never a quick grep. The demographics design (story/design/world/92-demographics.md) was called absent after a quick search and found by the thorough one.
- **Each place's people are cast to a race mix worked out from the lore** (owner, chat, 2026-12-07): "In our place records, data, place drafting skills (and any other relevant skills), do we have anything about logically deriving/estimating local demographics (from lore, lore extrapolation, and any other sensible sources) and using that to plan who the NPCs should be and their races? ... I want this to be intentionally designed and delivered place by place when we get to each of them. Current places are fine so far. Across our province in total we should have all 10 races represented, in sensible proportions for each region and each place." And, on the province tally: "This is ok as a safety net but I'd prefer for us to focus more on getting the bottom-up approach right so that we get the diversity in naturally, then the tally is just a count afterwards for reporting." And: "how are their source characters chosen, surely that's relevant?" Who lives in a place, by race, is designed bottom-up and place by place: each region's shares of the ten races are reasoned from the lore and its places (newworld/sources/demographics/regions.json); each place's record carries its demographics, written when it is researched (counts summing to its population, a reason for every race but the Argonians, from its region's shares scaled by its kind and then its own facts); its people are cast to them when it is drafted, race and sex first, and each person's source actor is found for the race and sex cast (draft.people_from; demographics actors); the draft check fails a race more than a whole person off its count without a recorded stray. The province tally is a count for reporting; no check fails on it and no race is put into a place to fill a count. The places drafted before 2026-12-07 stand as built, counted (basis as-built). The method is story/design/world/92-demographics.md; the recipes are place-research (write it), place-plan (a source whose people can serve it) and place-people (cast to it).
- **A place walk forces past its blocks** (owner, chat, 2026-12-07): "With the place checks, a bit like with the quest check walks... if an agent hits a blocker, then it stops checking the things behind the blocker there and moves on... I would expect it to use the console to get in and complete its checks of that place, rather than wait until the door is fixed to then go do them. That way we will gather more of the things that need fixing at once, and then be able to fix them as a batch... This is not restricted narrowly to just this door situation. It's anything of this shape where checking a bunch of stuff about an area or a building or a location or people or whatever inside a place has an in-game blocker at some point. It shouldn't stop there. It should use the console to overcome the blocker if it can, and then test the rest of things about that specific location and continue with its checks. Basically doing as much of what is owed as is possible, using the console to overcome blockers where necessary, if it can." A place walk's blocker is a fault row, passed by console with the command written on the row (faults add --forced); everything owed behind it is checked in the same turn; a forced look is never a row's seen; the rows are cured as one batch (place-walk, "A block on the way").
- **The time-left chart counts only what agents do and check; a made fix counts as fixed, ready to check** (owner, chat, 2026-12-07): "We're only testing things that we've shipped/fixed right? So either they don't need to be looked at, in which case you can take them out of the pile, or they are checks of something we've built/fixed, in which case they should be counted in the 'fixed, ready to check' pile." and "this chart should only be for things agents are doing and checking for me." The rule: an open piece of work whose every step before the look in the game is done (an ask finished in the shared copy, a place's dialogue made into game files, a quest made with every fault of its walk cured, a cured fault row, an owner item whose fault rows are all cured or whose fix is recorded) counts as fixed, ready to check; one with a fix still owed is the gap, listed by name under the chart ("No fix started yet", `tooling/projection.py --gap`); the owner's own confirmations are not counted anywhere on the page. All derived from the ledgers (tooling/projection.py, tooling/work_pile.json `check` and `faults`).
- **Nothing known sits with nobody on it; parallel work is as much as the machine sensibly bears, measured** (owner, chat, 2026-12-07): "'About 20 were real fixes nobody was working on' - don't allow this going forward, actively manage what we're doing in parallel and do as much as you *sensibly* can at once, managing memory and CPU actively as relevant, considering any sequencing/dependency issues, and anything else you think you should manage as the delivery lead. Do not use arbitrary caps (e.g. for how many things happen at once for memory reasons)." The rule: at every tick the lead runs `python3 tooling/projection.py --gap` and starts an agent on every item with no fix started and no agent, unless a stated dependency or a resource limit measured then (`free -g`, `uptime`, `python3 -m tools.places.heavy_lock status`) stops it; no fixed count of agents or jobs anywhere: heavy steps and the look daemon are admitted by measured memory (tools/places/heavy_lock.py, tooling/heavy), test runs and headless renders by measured processor room (tools/cpu_room.py).
- **One play machine, for good** (owner, chat, 2026-12-07): "We will only ever have one play machine, close that." The rule: there is one play machine; a second one is never proposed, planned or costed, and the question is closed.
- **Every travel route goes both ways for the same fare** (owner, chat, 2026-12-07): "all fast travel routes (including but not only rootworms) should be two-way, so there needs to be a person in Helstrom who can send you back again for the same fare. Like with morrowind's silt striders." The rule: every boat, coach and rootworm route is a pair, with an operator at each end who sends the player back for the same fare, as Morrowind's silt striders do; a ride comes up at the destination's stop beside its operator (its `<place>.ARRIVAL<MODE>` heading marker), as Skyrim's carriages land beside the stables. The network fails a route with no return (tools/newworld/travel.py) and the place build a stop with nobody serving it.
- **Agent walks in first person** (owner, chat, 2026-12-07): "agent walks should largely be in first person though just to make the camera clearer, but they can switch to third and back for judging certain things if they want to." Agent walks are taken in first person (walk_ready.sh sets it once the game is loaded, whatever the game's default view); third person only to judge something that needs it (the player's body or gear, a door, a tight room), then back (place-walk, "The camera").
- **One session checks everything** (owner, chat, 2026-12-07): "can't a single walk generally check pretty much everything on the 'waiting to be checked' list all in one walk? I don't really see why not, unless there are any things in it that require a fresh new game, but that could still be done by the single agent as part of its hand-driving work rather than having to keep starting new sessions/walks?" One session on the play machine checks every card whose fix is in its game files, from one list (python3 -m tools.ingame.walklist): cards needing a fresh new game first, together, in one new game; then place by place; then each quest whole, start to end, from its own start state. No separate walks or starts per place or quest; each card is marked seen or reopened as judged.
- **The walker judges its stands and its order; one film cut by place** (owner, chat, 2026-12-07): "Agent hand-driven walks - the agent should also reason about their 'stands' as they go, and adjust/move/change coordinates etc if the initial stand doesn't quite capture/frame what they need it to, then take the stills from where they judge to be the best position(s). Don't restrict them too much, give them guidance but also freedom to make judgements for themselves about how to drive. Also, make sensible decisions about the order to check the cards in on the walks, to maximise efficiency. Film the whole thing and cut it by place for the purposes of the video files on the artifact." A recorded or planned stand is a starting suggestion, never a constraint: the walker moves, turns, steps back or goes round until the thing is framed and takes the still where it judges best; the still it judges by is what the row records, and no check ties a still to a stand's coordinates. The list's order is a suggestion the walker changes as it goes. The session is filmed whole and cut by place and by quest (a chapter at each walklist begin or walkfilm mark); each place's and quest's film on the pages is made from its chapters.
- **The play machine is off until a full update is ready** (owner, chat, 2026-12-07): "after that walk of 11, you can shut down the play machine until a full update is ready for it (I.e. the other 38 plus anything reopened from the 11). This saves me money on play machine uptime. Focus on getting everything fixed, then all of it on the play machine correctly (you must root cause and deal with any test issues slowing or preventing that step), then all of it walked and tickets either kept open or marked done; then repeat. That's the loop from here, with the play machine off when it's not needed to save money. Then when everything is confirmed done, then you do the final closing tickets (Lod etc)" The loop: everything fixed; then all of it put on the play machine correctly (any test or tool fault slowing or stopping that step found at its root and cured); then all of it walked in one session and each card kept open or marked done; then again. The play machine is off between; nothing starts it for part of a batch. The lead is woken once, when nothing is being fixed and main is ready ('a full update is ready: N cards'). When everything is confirmed done, the closing steps follow (LOD last).
- **People always hostile need no dialogue and no talk check** (owner, chat, 2026-12-07): "people designed to always be hostile … don't need dialogue and don't need it checked." A person built to be hostile always (people.jsonl aggression aggressive, with no way to turn friendly) needs no dialogue, and the walk's talk cards and talk checks leave them out by the records; one hostile by default who turns friendly on joining a faction (a person row's friendly_on_join) has dialogue for the friendly state and is checked in that state only.
- **The AWS figure is a target while this work finishes** (owner, chat, 2026-12-07): "AWS budget - 150 was just a target - keep going until this work is completed. After it is, I will consider what we can do to work more cheaply going forward." The $150 a month AWS figure is a target, not a stop: work on #118/#119 carries on past it until complete; machines are still stopped when idle and the month-to-date is still reported; cheaper ways of working are the owner's to consider afterwards.
- **The build machine stays its size** (owner, chat, 2026-12-07): "I will not increase the size of the build machine" The build VM stays the size it is; never propose resizing it again; throughput is won by ordering work, measured admission and removing waste.
- **A place feels like it belongs to whoever runs it** (owner, chat, 2026-12-07): "All relevant skills need to be updated to make it so that each place will 'feel' like it belongs to the faction that runs/owns it (if there is a faction that runs/owns it, that is, there isn't always, and sometimes there are multiple, who each have more or less influence in different areas of a city) - in terms of banners, dialogue, what guards say, how faction members treat you (depending on your faction membership and facitonal rivalries and friendships), possibly *some* of (or a selection of) the local quest hooks (for when we come back later to build minor quests) and in any other major ways that skyrim does the same thing. I think we already have some stuff covered like regional and local gear tables and so on." Added the same day: (a) "'talk about the ruler' should be logically derived from/linked to who the speaker is. In any given place, there will be a range of people with different feelings about the rulers, just like in Morrowind and Skyrim, which should fit with each individual person's faction (if they have one), backstory, trade, personality, and lot in life. Get this in the relevant skill(s) too." (b) "ways in which the place feels owned by the faction - this must include who the NPCs are too. Does Helstrom actually *have* members/officials of the Xeech-Leel there? It is their main seat after all, so do we have their leaders and senior to mid-ranking officials there? I'm pretty sure our story and possible place records already roughly records where each faction is represented and how strongly; place drafters and NPC implementation should use this (through relevant skills) to author, design and implement appropriate faction members in the place they are building." (c) "only rework Helstrom and Jal-Veesa, the other places are small enough for it to not really be required (I don't think skyrim has much in the way of place ownership and banners etc for small places does it?). Rework them in whatever the lightest touch way is that will achieve the outcome I want." (d), of who owns and may enter what, and service by membership: "those should be fairly minor faction-based perks, rather than a city-wide thing, otherwise that will be very frustrating (and several factions like the Xeech-Leel can't be joined anyway). Pretty sure we already discussed that somewhere when designing the factions." The rule: A place feels like it belongs to whoever runs it, sized to its kind: a city or a town shows its runner (none, one, or several bodies each stronger in its own quarter or hall) by its banners, its guards and what they say, its people (the runner's members and officials in the rank and number its strength there calls for), how members greet the player by the player's membership and the factions' friendships and rivalries, what people say of the runner (a spread of stances, each from the speaker's own faction, backstory, trade, wealth and lot, never one line dealt to all), a selection of its quest hooks, and Skyrim's other ways; a camp or an outpost needs little or none. Membership brings small perks at a faction's own hall (a bed, a chest, a trainer, a members' door), never a city's services or streets barred by faction. The runner is recorded once, as the place's influences (place_influence); place-design owns how a player can tell.
- **Who runs a place is decided case by case** (owner, chat, 2026-12-07, adding to the ruling above): "for the skills, many places are not actually owned by a faction so we shouldn't force ownership *everywhere*, it should be decided sensibly case by case. Naga camps are independent, as one small example (place drafters already dressed Karsh Naal nicely for a Naga feel, for example). Place drafters should check records case by case and decide for themselves if anyone owns it, who owns it, what level of ownership dressing is appropriate for the place, and what that means for all the other types of 'feels owned' implications we've discussed here." The rule: Who runs a place, and how much it shows, is the drafter's call made case by case from the records and written in the place's design with its reason (nobody; a tribe or people whose feel is cultural, not a faction's marks; one faction; several by area; and how strongly); everything else follows from that written call. The check tests only that the call is recorded and that what the drafter said follows from it is there; it never demands a banner, a member or a line where the drafter recorded none or light. No quotas.
- **A city's guard belongs to whoever rules it** (owner, chat, 2026-12-07, of Helstrom's levy): "they should belong to whoever rules the city". The rule: A place's guards belong to whoever rules it, by the drafter's written call: their faction and crime faction, their banner, their lines and whom they answer to follow from it; a guard body other than the ruler's only where the records give the reason (hired guards at a camp).
- **Banners and signs only for what they were made for; the ruler's banner at the ways in, the seat and the civic buildings** (owner, chat, 2026-12-07): "Helstrom also has loads of these banners everywhere. Weren't these for a specific faction (maybe our argonian magic faction)? Does Helstrom (or the locations within it where these banners hang) 'belong' to this faction? Place building and editing agents must not quietly repurpose faction-specific banners! Banners must only be used for what they were authored for, same for signs. If we need new banners for our places - e.g. if we need one for the Xeech-Leel who, I think (?) rule from Helstrom in our lore-extrapolation, then fine, make them, in the same way we made these ones (have an agent find the transcript for it, it wasn't long ago, we did it with Fal, and turn the final approach into a Skill recipe to follow)." Then, on the verdicts (chat, 2026-12-07): "I think they should [carry the state's banner at the city's ways in]. I quite like the look of having banners around, they should just be the right ones. Agree with sense checking against skyrim for where within a place the banners should be hung too (there may be too many within helstrom's boundaries, I guess I'd expect to see state banners on the ways in/flanking the gates, and at the major seat of power (the Xanmeer I think?, the councile house) and other important civic buildings)." And: "I'm not saying that a place's owners have to be the *only* banners there - sometimes others will be appropriate to be there too, e.g. for another faction/guild's building/location (like the Sise-Xul place in Helstrom) and also sometimes for trades - we have some banners that are used like trade signs in some types of places." On the Chainbreakers banner inside the safe house: "yes that is good". The rule: Banners are used only for what they were made for, never repurposed. The faction that runs a place (its record's holder) flies its banner on the ways in, flanking the gates, at its seat of power and at the place's important civic buildings, in about the numbers and spots Skyrim uses for a hold capital, a town and a fort (measured, not a cap); another faction's banner hangs on that faction's own building or locale; a trade banner or sign on a building or stall of that trade. Where several factions share a place, each area flies whoever runs it. A state's banner is a faction's banner; no town has a banner of its own. Every banner and sign in faction-banners.json, sign-palette.json and trade-marks.json says what it was made for, shown in the piece index; the draft check fails a hung one tied to none of these (tools/places/owners.py). Within that, where and how many stay the drafter's judgement (narrows 2026-12-01). A banner the records need is made by the skill banner-make. Skyrim's measure (Skyrim.esm): the ruler's banner hangs on the ruler's hall outside and in, its barracks, jail and guard house, flanking the gate and along the approach road; shops, homes and inns carry none; a guild or temple flies its own on its own hall only.
- **Banners and signs only for what they were made for; the ruler's banner at the ways in, the seat and the civic buildings** (owner, chat, 2026-12-07): "Helstrom also has loads of these banners everywhere. Weren't these for a specific faction (maybe our argonian magic faction)? Does Helstrom (or the locations within it where these banners hang) 'belong' to this faction? Place building and editing agents must not quietly repurpose faction-specific banners! Banners must only be used for what they were authored for, same for signs. If we need new banners for our places - e.g. if we need one for the Xeech-Leel who, I think (?) rule from Helstrom in our lore-extrapolation, then fine, make them, in the same way we made these ones (have an agent find the transcript for it, it wasn't long ago, we did it with Fal, and turn the final approach into a Skill recipe to follow)." Then, on the verdicts (chat, 2026-12-07): "I think they should [carry the state's banner at the city's ways in]. I quite like the look of having banners around, they should just be the right ones. Agree with sense checking against skyrim for where within a place the banners should be hung too (there may be too many within helstrom's boundaries, I guess I'd expect to see state banners on the ways in/flanking the gates, and at the major seat of power (the Xanmeer I think?, the councile house) and other important civic buildings)." And: "I'm not saying that a place's owners have to be the *only* banners there - sometimes others will be appropriate to be there too, e.g. for another faction/guild's building/location (like the Sise-Xul place in Helstrom) and also sometimes for trades - we have some banners that are used like trade signs in some types of places." On the Chainbreakers banner inside the safe house: "yes that is good". The rule: Banners are used only for what they were made for, never repurposed. The faction that runs a place (its record's holder) flies its banner on the ways in, flanking the gates, at its seat of power and at the place's important civic buildings, in about the numbers and spots Skyrim uses for a hold capital, a town and a fort (measured, not a cap); another faction's banner hangs on that faction's own building or locale; a trade banner or sign on a building or stall of that trade. Where several factions share a place, each area flies whoever runs it. A state's banner is a faction's banner; no town has a banner of its own. Every banner and sign in faction-banners.json, sign-palette.json and trade-marks.json says what it was made for, shown in the piece index; the draft check fails a hung one tied to none of these (tools/places/owners.py). Within that, where and how many stay the drafter's judgement (narrows 2026-12-01). A banner the records need is made by the skill banner-make. Skyrim's measure (Skyrim.esm): the ruler's banner hangs on the ruler's hall outside and in, its barracks, jail and guard house, flanking the gate and along the approach road; shops, homes and inns carry none; a guild or temple flies its own on its own hall only.- **Every banner and sign names itself under the crosshair** (owner, chat, 2026-12-07): "always, when you point the crosshair at a banner, it should say what it is (e.g. 'The Xeech-Leel' for a Xeech-Leel banner, or 'General trader' for one of those trader banners), without the 'Activate' bit of the popup. Check we've got this in the skill(s)." Then: "'Banner of the Xeech-Leel' is better actually". The rule: Every banner and sign hung in a place shows its name alone under the crosshair, never 'Activate': a faction's banner 'Banner of <the faction>' ('Banner of the Xeech-Leel'), a trade's banner or sign its trade ('General trader'), any other palette banner or sign its row's shown_name ('Elders' house'). Held pieces are placed as named activators of ours over their own model; ArgoniaSignNames lists every such model; the owners check fails a hung one the crosshair would not name.
- **Banners and signs only for what they were made for; the ruler's banner at the ways in, the seat and the civic buildings** (owner, chat, 2026-12-07): "Helstrom also has loads of these banners everywhere. Weren't these for a specific faction (maybe our argonian magic faction)? Does Helstrom (or the locations within it where these banners hang) 'belong' to this faction? Place building and editing agents must not quietly repurpose faction-specific banners! Banners must only be used for what they were authored for, same for signs. If we need new banners for our places - e.g. if we need one for the Xeech-Leel who, I think (?) rule from Helstrom in our lore-extrapolation, then fine, make them, in the same way we made these ones (have an agent find the transcript for it, it wasn't long ago, we did it with Fal, and turn the final approach into a Skill recipe to follow)." Then, on the verdicts (chat, 2026-12-07): "I think they should [carry the state's banner at the city's ways in]. I quite like the look of having banners around, they should just be the right ones. Agree with sense checking against skyrim for where within a place the banners should be hung too (there may be too many within helstrom's boundaries, I guess I'd expect to see state banners on the ways in/flanking the gates, and at the major seat of power (the Xanmeer I think?, the councile house) and other important civic buildings)." And: "I'm not saying that a place's owners have to be the *only* banners there - sometimes others will be appropriate to be there too, e.g. for another faction/guild's building/location (like the Sise-Xul place in Helstrom) and also sometimes for trades - we have some banners that are used like trade signs in some types of places." On the Chainbreakers banner inside the safe house: "yes that is good". The rule: Banners are used only for what they were made for, never repurposed. The faction that runs a place (its record's holder) flies its banner on the ways in, flanking the gates, at its seat of power and at the place's important civic buildings, in about the numbers and spots Skyrim uses for a hold capital, a town and a fort (measured, not a cap); another faction's banner hangs on that faction's own building or locale; a trade banner or sign on a building or stall of that trade. Where several factions share a place, each area flies whoever runs it. A state's banner is a faction's banner; no town has a banner of its own. Every banner and sign in faction-banners.json, sign-palette.json and trade-marks.json says what it was made for, shown in the piece index; the draft check fails a hung one tied to none of these (tools/places/owners.py). Within that, where and how many stay the drafter's judgement (narrows 2026-12-01). A banner the records need is made by the skill banner-make. Skyrim's measure (Skyrim.esm): the ruler's banner hangs on the ruler's hall outside and in, its barracks, jail and guard house, flanking the gate and along the approach road; shops, homes and inns carry none; a guild or temple flies its own on its own hall only.
- **Every banner and sign names itself under the crosshair** (owner, chat, 2026-12-07): "always, when you point the crosshair at a banner, it should say what it is (e.g. 'The Xeech-Leel' for a Xeech-Leel banner, or 'General trader' for one of those trader banners), without the 'Activate' bit of the popup. Check we've got this in the skill(s)." Then: "'Banner of the Xeech-Leel' is better actually". The rule: Every banner and sign hung in a place shows its name alone under the crosshair, never 'Activate': a faction's banner 'Banner of <the faction>' ('Banner of the Xeech-Leel'), a trade's banner or sign its trade ('General trader'), any other palette banner or sign its row's shown_name ('Elders' house'). Held pieces are placed as named activators of ours over their own model; ArgoniaSignNames lists every such model; the owners check fails a hung one the crosshair would not name.
- **A mod's banner becomes our own; a city's guard flies its ruler's banner; the clawed hide banner is the hunters'** (owner, chat, 2026-12-07): "'the Stew Pot's inn board' we are dropping anyway aren't we, and replacing with our own inn sign? Banners taken from mods should generally be replaced with our own versions of them - e.g. the Xanmeer banners in Helstrom should be edited to carry our Xeech-Leel design. Clawed hide banner can be repurposed for something we need. Tapestries at the outposts - I'm not sure what these are, they're probably fine, they should have an appropriate label written for them though and put on when you point the crosshair at them (decide what they should be based on their context)." And, on giving the clawed hide banner to a city's levy: "'city levy' - no - they should belong to whoever rules the city". The rule: A banner carried from a mod is in general replaced by our own version: the held model kept, our cloth carrying the mark of whoever it hangs for (made by banner-make; Helstrom's Xanmeer banners carry the Xeech-Leel's mark). A city's levy or guard belongs to whoever rules the city and flies that ruler's banner; it has no banner of its own. The clawed hide banner is no longer the elders' house sign: it is the hunters' and trappers' trade banner ('Hunter and trapper'). The black-and-gold Saxhleel tapestry at the weir-wardens' outposts is the Veesa-Teeleel's weaving, their banner where they run the place ('Weaving of the Veesa-Teeleel'). This ends the 2026-12-01 use of the clawed hide banner as the elders' house sign.
- **The Xeech-Leel's mark approved; a ruling power's banner may carry gold trim** (owner, chat, 2026-12-07): "Happy with your choice on the xeech-leel mark. If easy to do and looks good, as they're the ruling party perhaps their banner could have some additional gold embroidery type decoration on it? Not on the mar[k] itself. Think the mod Xanmeer banners had a bit like that." The rule: The Xeech-Leel's mark is the planted nut and shoot (candidate c2). A ruling power's banner may carry a gold-thread trim, never on the mark: worked into the cloth as stitching (emblem.py trim: the held Xanmeer cloth's own zigzag re-threaded in gold; a zigzag border down both long sides of a plain cloth), kept only if it reads as embroidery at walking distance and not as a flat line.
- **A banner on a mod's cloth is judged full size beside the original** (owner, chat, 2026-12-07): "Xeech-Leel banner looks great. The Xanmeer banner less so. You'll need to render it full size not just the snippet of it, and do a loop with visual checks in each iteration, the original Xanmeer banner side by side as the quality bar and general stylistic bar." The rule: The Xeech-Leel's pole banner is approved as made (trim included). A banner made over a mod's cloth is judged whole, at full size on its mesh, beside the mod's original at the same size and light, in a loop: render the pair, write what falls short of the original (weave, wear, dye depth, how mark and trim sit in the cloth, edges, scale, resolution), change, render again, until it stands as the same hand; a reader with no brief picks the original on the last round (tools/newart/flatview.py; banner-make, Look).
- **Hall music and tavern music, and the reed flute rested** (owner, chat, 2026-12-07): "Skyrim's hall music is to its local area/city's music as *what* is to helstrom's music? Then use Fal to create the 'what' and implement it in the Xanmeer." Then: "Sounds like we should have tavern music too! Analyse skyrim's (the actual file) and design our own equivalent. Think about what an Argonian culture would have for it's tavern-equivalent music. We've got overuse of the high floaty reed flute across ours so far - it's fine but avoid it going forward, for variety." The rule: a seat of rule gets hall music and a lodge or inn tavern music, each made from Skyrim's measured relationship to its town's music when the place is drafted (docs/design/music.md); every new piece of music avoids the high floaty reed flute and varies its lead instrument.
- **The ruling party and its secret order, place by place** (owner, chat, 2026-12-07): "as they're the ruling party for the whole province, please also put something into the place draft skills so that, place by place, for relevant non hostile places types, the place drafter thinks through that location's relation to the Xeech-Leel and what that means for the place in terms of local people's views towards them, local politics, what NPCs should be there (if any) representing or working for the Xeech-Leel, if so then what jobs should they be doing, how do local people and other factions in the place treat them, local quest hooks around them, etc. same for the secretive Toh-Reel-Ka, what representatives should they have locally, what are their cover stories, how do you interact with them if you are/aren't in the Toh-Reel-Ka faction through the main quest (and how far through you are/your rank). And when each agent does this, it should first read all the other place records to see how all of this has been done everywhere else so that it doesn't duplicate (that will inevitably happen otherwise), and when it's done it's design, it should record in its place record. Everything should be logically linked to and grounded in the place's identity and purpose and lore etc, and in the story and the identities we've written for each faction, not made up independently. Get this in the relevant skills now to be used going forward. Otherwise it will feel like a 'ruling party' who don't really rule and barely exist outside of Helstrom, and a secret blades-type faction with no reach." The rule: Every place that is not hostile gets two short written entries in its record (`the_state`): the Xeech-Leel here (its relation to the party, a spread of local views, local politics, who if anyone is here for the party and in what job of the offices the lore gives, how locals and other factions treat them, hooks) and the Toh-Reel-Ka here (whether the order has anyone here, each one's cover, what a player meets by their standing and rank in the main quest, by conditions on lines), each grounded in the place's record, the lore and the factions' written identities, written after reading every other place's entries (`python -m tools.places state --all`) so nothing is repeated and the province adds up; 'none here, because...' is an entry; the people named are cast in the people source with the trade and household the entry gives (`state --check`).
- **Halls and places do not act; "hold" for belief is out; place prose reviewed** (owner, chat, 2026-12-07): "'Stormhold's trading halls pay them in kind' fails the personification rule in our text rules. 'The tribe holds those ruins to be sick ground' fails the writing rule about figurative use of the word 'holds', this should be 'believes' here. If these things came from the place record or any player- or owner-facing text, have a cheap agent review all of our place record prose and flag where rules are broken, then an opus agent rewrite those sections whole." The rule: a hall, building, town or place, by its noun or its name, never does a person's act, and is never the doer of a passive ("paid in kind by Stormhold's trading halls"); a body of people (the elders, a council, the Legion) may. Hold for believing becomes "believe". All place, region and culture record prose was read by cheap reader agents and every flagged section rewritten whole by Opus writers, facts unchanged. In story/design/owner-bar.md (Writing), story/design/text/style-guide.md rule 1 and style-core item 7.
- **Text is reviewed by cheap reader agents; code only for the very basic things** (owner, chat, 2026-12-07): "i have ruled before I am pretty sure about how we do text review, we do it using cheap reader agents, no? code checker is fine for very basic things but most stuff needs an agent. skills and agent definitions should reflect this". The rule: prose is reviewed by cheap `reader` agents, each given the writing rules whole and a slice, reading every sentence as an editor, never by the writer; the prose linter only catches mechanical faults (a banned word, a non-ASCII mark, "you" in a record) and points readers where to look first, never judging personification, figurative keep or hold or any rule that needs reading; an Opus writer rewrites each flagged section whole. The earlier ruling it restates: a writer cannot catch its own register, so review is a separate agent, always (owner, 2026-09-01; story/design/text/review-process.md). In the text-review skill, place-research, place-people, dialogue-write, talk-write and the reader, trawl and dialogue-writer agents.

- **A building keeps the doors that ship with it; one door skill, one door check** (owner, chat, 2026-12-07): "I'm also seeing a lot of doors that have a shape that doesn't match their arches/frames in the building. Why so much door trouble??? Surely buildings should be using whatever doors ship with them? This really shouldn't be this hard. Do we have a door specific skill? sort of feels like we should have one, and something should review all the door work we've done and bring it up to scratch (obeying the skill editing rules)" A building keeps the doors that ship with it: the source's own leaf in its own frame, at the source's offset, turn and scale ratio; a door given a new room is re-pointed, never replaced; a frame and its leaf move, sink and scale only together, with their unit; a leaf is swapped only when plainly of another culture, for one made for the same frame shape (or frame and leaf together); an added door is fitted to its opening from both meshes' triangles. One skill owns every door rule (place-doors) and one check enforces it in the draft check (tools/places/draft/doors.py, step 14d): a leaf crossing its frame, smaller than or of another shape from its opening, in thin air, proud, floating or sunk, ground in its doorway, no standing room, a frame its sources fill standing empty, both ends of every pair, outside and in.
- **Doors are set by hand; the measuring verbs are instruments** (owner, chat, 2026-12-07): "For doors, I do want agents to keep hand building places, but they can decide as they go to use measurement tools, which feels like they will be important for doors (for seating - gaps around edges, whether they're sunk or too high or too far forward or back or the wrong size or shape for the frame/arch, etc)." A door is set by hand in the studio scene, door by door, and judged by eye from the street and from inside; the measuring verbs (`look <place> doors <door>`: the gap at each edge, the sill against the floor or ground, forward or back of the wall's plane, the leaf's size and shape against its opening) are the agent's instruments, reached for as it works; `seatdoor` and `restoredoor` are hand tools used on one door with a look after each, never a pass over a place; the door check is the net behind the hand work.
- **Comma and "and"; a stock line said differently by each** (owner, chat, 2026-12-07): "'That is 25 gold, and you do not have it' breaks the 'overuse of comma + and' rule (that should be in the writing rules). Fix it. Different rootworm operators should have slight variants on something like 'it's 25 gold for the ride. Come back when you've got it', or 'The fare is 25 drakes. Come back when you can afford it', or 'You have 25 gold for the fare? No? Then you'd better have a good pair of boots for the walk'. Don't reuse any specifically, and the more idiomatic ones must only be used once (e.g. the pair of boots one). The point is, have a variety, and avoid the comma + and construction." The rule: two clauses joined by a comma and "and" are split or recast (owner-bar Writing, style guide 2.6b, lint_prose's comma-and). A stock line of a service, such as a fare the player cannot pay, is written per person in that person's voice; no two say it alike, none copies his examples word for word, and an idiomatic turn is used by one person only (a check fails two operators sharing a fare-short line).
- **His fare examples may be used; the comma rule is one rule** (owner, chat, 2026-12-07): "You can use my fare short examples word for word once each where appropriate." and "Check the writing rules, it may be down as ', and' as well." The rule: each of his three fare-short examples may be used once, word for word, where it fits an operator; the comma rule is the style guide's long-standing ", and" rule (1.2), now findable under both wordings and enforced by lint_prose's comma-and, never a second rule.
- **Everyone is named but a short list, guards among them** (owner, chat, 2026-12-07): "I thought I had ruled before to overrule an earlier ruling and say that guards can just be called generic things like "guard" or "City levy guard" or whatever, like how Skyrim does (doesn't it)? If they're not a guard then fine but check this generally." Then: "'only captains, services and people a quest names keep their names' - err no! Also lots of other types of people keep their names. There was a small list that shouldn't, guards among them, not a small list that should. This may be more named people than Skyrim, that's fine. Also find any earlier rulings about names, be thorough, and leave us in a place where rulings and skills are not contradictory with each other." The rule: Everyone is named, but for a short list the owner leaves unnamed: guards, shown as "<Place> Guard" in a town or city (as Skyrim's "Whiterun Guard") and by who they are at a camp, outpost or smaller ("Unbound Guard", "Weir-Watcher"); a guard who leads the watch and anyone a quest names keep their names (owner, 2026-12-02 and 2026-12-07). No other kind is on the list until his words put it there. It overrules every earlier rule sentence of ours that named only captains, trades, services or quest people.
- **A number is said as people say it** (owner, chat, 2026-12-07): "'No 25 gold, no raft' sounds kind of dumb, no one would say 'no 25 gold' like that. It would be more like 'no gold, no raft' then specify the 25 as part of the next sentence." The rule: a figure goes where a speaker would put it; a set phrase keeps its plain words ("No gold, no raft.") and the figure follows in its own sentence ("The fare is 25 gold.").
- **A place's name on its guards only in towns and above** (owner, chat, 2026-12-07): "I don't think camp sized places get place name guards, like 'Karsh-Naal Camp Guard'. Doesn't do it in Skyrim, shouldn't in ours. Think only for towns and above. Smaller places should have different names based on who they are, like Naga bandit or Naga guard (or Unbound Guard if they are Unbound)." The rule: "<Place> Guard" only in towns and cities; at camps, outposts and smaller a guard is shown by who they are ("Unbound Guard", "Naga guard"), as Skyrim shows "Bandit" or "Forsworn".
- **Dialogue is reviewed off the game; the game proves each shape once** (owner, chat, 2026-12-07): "Re: hearing dialogue in game… I am pretty sure you shouldn't need to do an in-game walk to test this, you can have something review lines against their speaker, location, context etc off-game. In-game we only really need to prove each dialogue 'shape' once (which we have now done), then get that in the skills and use them to deliver the dialogue for everyone, then I guess do any fast checks we can (e.g. code checks of the built files or plugins or whatever) and no need to test through walks." The rule: Dialogue is proven in the game once per shape; every person's lines are then reviewed off the game: what the built plugin deals each person (our lines by their conditions and any vanilla line whose conditions they meet) is read against who they are, where they stand and what the player knows, by reader agents and by code checks (talk_check --place, the vanilla-talk check in questcheck); no walk hears a person's talk.
- **Always-hostile people get no dialogue** (owner, chat, 2026-12-07): "people designed to always be hostile (I.e. we have no plans for them ever to be friendly, some are hostile by default but friendly when you've joined a faction I think) don't need dialogue and don't need it checked." The rule: People the records make always hostile (a place whose danger row's disposition is hostile, with no faction that turns them friendly) get no talkers row, no lines and no talk check or talk card; people hostile by default but friendly once the player joins a faction keep dialogue for the friendly state.
- **Helstrom's dwelling entrances take the Cipactli hut door on the vestibule's back wall** (decided by the lead for the owner to confirm, 2026-12-08): Helstrom's 38 dwelling entrances (Black Marsh's mud vestibule arch, ArgoniaMudDwellingEntrance) take Curse of Cipactli's village hut door at 1.0 on the vestibule's back wall, as Black Marsh's own mod sets its leaf there (about 220 units behind the timber doorway), fitted by hand with fitleaf; no house rescaled. The lead's call on the owner's behalf (he said to decide), reversible. Measured against the others: Skyrim's Hearthfire door HHDoor02 fills the timber doorway but is a carved door with Nordic knotwork (refused on the look); OldImpDoorInt01 and the hut door at 0.78 in the 108 by 144 doorway leave corners 13 to 14 open and stand under a door's height. Still: /home/ubuntu/.argonia/wt/door-hh/out/places/look/2c04b4c6/helstrom/061736616-0001-at-1Z5V73MWGV0Y3KDG5R2WM6QV-stand.png
- **No status comments on his issues** (owner, chat, 2026-12-08): "Don't do these. Didn't ask for them, don't want them, not reading them." The rule: only confirmations of his items, checks and calls are posted on his issues; the four-hourly status and the reminder that asked for it are removed from `owner_inbox.py`, the tick and CLAUDE.md.
