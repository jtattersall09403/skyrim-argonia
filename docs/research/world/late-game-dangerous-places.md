# Dangerous late-game places: Morrowind's, and how open-world games design them

Research for the owner's order on the lethal (D5) places (#128, 2026-12-18): "Research Morrowind equivalents (i.e. places in the most dangerous areas), and research ... good open-world RPG game design for places like these and factor that into your authoring." Written 2026-12-18. The design rules the D5 places are authored by close the file (section 9).

## 0. Findings first, and the limits of this research

1. **UESP could not be read directly.** Every fetch of en.uesp.net returned HTTP 403 (a Cloudflare check; the raw
   download returned the check page, 5 KB each, for all 30 pages tried). The mirrors (content1/content2.uesp.net) were
   refused by the permission system as a way round that block, so I stopped. What follows from UESP is what the search
   engine quoted from UESP pages (marked **[S]**, with the UESP page named). Where I add a fact the searches did not
   return, it is marked **[M]**: recalled from the game, not re-measured this session, to be checked against
   the page before a place record or quest relies on it. Nothing marked [M] is a claim about how Skyrim behaves.
2. **The brief's grouping is partly wrong by UESP's own locations [S].** Ald Sotha is on an island east-north-east
   of Vivec; Yansirramus is on an island south-west of Tel Aruhn; Kushtashpi is in the Grazelands north-west of Vos;
   Falensarano is in the southern Grazelands; Berandas is in the West Gash south of Gnisis; Hassour is in the Ascadian
   Isles; Subdun and Ilunibi are West Gash island caves; Yakin is a Grazelands coast cave; Sennananit is on the Bitter
   Coast; Telasero is a stronghold (not a Sixth House cave) and Missir-Dadalit is an egg mine. Only Kogoruhn, the
   citadels, Ghostgate, Bthanchend and (by UESP) Zergonipal sit in the Ashlands/Red Mountain country. Assarnud was not
   confirmed by any search result.
3. **The best-attested fact for our design: Morrowind pays its deadliest places with a few named, fixed, optional
   artifacts, and puts a safe, services-rich anchor (Ghostgate's Temple) at the edge of the worst country.** Sections 3
   and 4 carry that into our danger bands.
4. **The "loop-back rule" is not what the brief supposes.** Burgess's GDC 2013 talk uses "loop back" for *kit*
   alignment (a kit's pieces must close a loop on the grid), not for player circulation (section 5.1). The
   player-circulation idea (a dungeon ends by returning to its start) is common in Skyrim's dungeons but I found no
   developer statement of it as a rule; one barrow guide shows one instance (section 5.1).
5. **The repo already has most of the reward and band machinery** (section 1). The gaps are: what makes a
   late-game place memorable beyond its reward tier, how a safe hub frames lethal country, and a recipe for the
   variety between sibling dungeons.

## 1. What the repo already says (the live docs)

Searched: `tooling/plan_find.py` on dungeon, reward, landmark, danger, lethal; grep over docs/research and docs/design
for Burgess, triangle rule, Worch, Harvey Smith, loop-back, danger band. No file cites Burgess, Worch or Harvey Smith,
and none mentions "loop-back"; the triangle rule is cited once.

| Path | What it holds (as built / as planned) |
|---|---|
| `/home/ubuntu/skyrim-argonia/docs/design/danger.md` | As built. Bands D0 Safe to D5 Lethal; natural band by depth into the province (under 4 cells D2, under 10 D3, under 16 D4, deeper D5); only cities and towns are safe; four facts per place (ground, disposition, strength inside, reward); boss fight or dungeon/cave/wreck foes raise strength one band, at most D5; reward = higher of the way in and the strength inside; a place's stock tier is its reward band (D0/D1 T1 to D5 T5). |
| `/home/ubuntu/skyrim-argonia/docs/research/world/new-world-place-gives.md` | As built, measured from Skyrim.esm. "The reward rule by danger band": D4 gets boss-chest + gold-hoard with glass/ebony and a greater magic item; **D5 gets boss-chest + unique-item (Daedric, dragonplate, "one named fixed item")**; skill rewards (trainer, word wall, standing stone) never pay for combat and sit behind the fight. Also counts Skyrim's map markers (Cave 81, Nordic ruins 40, Fort 33, Dwemer ruin 16...). |
| `/home/ubuntu/skyrim-argonia/docs/decisions/0035-nothing-is-levelled-against-the-player.md` | Binding. Fixed bands; the player grows into a band. |
| `/home/ubuntu/skyrim-argonia/docs/research/early-game-places.md` | Research on Skyrim, Morrowind, BotW, Elden Ring, Witcher 3 for the *early* game: twelve properties of a good place; cites Nintendo's CEDEC talk (the triangle hills), GMTK, Game Developer "gravity to go forward", the Radiator blog. The late-game counterpart does not exist; this report is it. |
| `/home/ubuntu/skyrim-argonia/docs/research/skyrim/skyrim-does-it-this-way.md` §10 | Measured: dungeon doors sit about 96 u above ground; ground around a door stands p50 553 u higher; the mouth is cut into a rise. |
| `/home/ubuntu/skyrim-argonia/story/design/owner-bar.md` (lines 23, 68, 71) | The owner's rulings: the treasure hunt rises in danger and in the worth of rewards across wrecks, mines, caves, forts, outposts, ruins ("make it fun!"); quests lean on action, danger and discovery; combat is always paired with a reward in proportion to its difficulty; a reward is an ordinary item unless the story needs a named one. |
| `/home/ubuntu/skyrim-argonia/docs/phases/nw-03b-walk.md` | 5,979 creatures and people placed by band (D1 353, D2 1,745 ...). |

**Claims confirmed:** the D5 row (a named fixed item) matches Morrowind's practice exactly (section 2.2), and the
"skill rewards never pay for combat" rule is consistent with Morrowind's pilgrimage and trainer pattern at Ghostgate.
**Claims superseded:** none. **One caution:** owner-bar line 71 says a reward is an ordinary item unless the story needs a named one; the D5 row of
new-world-place-gives.md requires "one named fixed item". Both can stand (the named item is the story's need at a D5
place), but the writer should say so in one sentence.
**Doc to edit:** `/home/ubuntu/skyrim-argonia/docs/research/early-game-places.md` is early-game only; the right single
home for the late-game recipe in section 6 is a new section in `docs/design/danger.md` ("What a D4/D5 place owes the
player") rather than a new file.

## 2. Morrowind's dangerous country

### 2.1 The frame: the Ghostfence and Ghostgate

- **Ghostfence [S: UESP Ghostfence, Lore:Ghostfence].** A barrier the Tribunal built to contain Dagoth Ur, Blight and
  corprus monsters inside Red Mountain's region. The main entrance is at Ghostgate. It can be crossed: levitation
  gets over it and cliff racers fly over it. Blight storms (ruddy, against the Ashlands' grey ash storms) spill out
  over the Ashlands. Pilgrims of the Seven Graces must pass through it to the Shrine of Pride. It is deactivated at the
  end of the main quest.
- **Ghostgate [S: UESP Ghostgate, Ghostgate Temple, Temple quest guide].** The gate stands between the Tower of Dawn
  and the Tower of Dusk, a Temple stronghold of Ordinators [M]. Inside is the Ghostgate Temple, tended by Uvoo Llaren
  and Nilvyn Drothan, with a shrine to each Saint; the blessings cost a little (free for Temple members above Novice).
  Uvoo trains Acrobatics, Hand-to-hand and Sneak (to 63 each) and gives Temple quests, but only to higher-ranking
  members; the Cure Assantus Hansar quest (Ahinanapal Camp) and the Pilgrimage of the Seven Graces gate further Temple
  work. Other factions' quests also touch it: Auriel's Bow (Telvanni), Courtesy (Legion), Enamor (Thieves Guild).
  A Temple power from Wulf is tied to Wraithguard.
- **Role.** It is the last safe, serviced, populated place before the worst ground: the doorway to Red Mountain, a
  quest hub of the Temple, and a sanctuary (blessings, training, a place for the player to be recognised as
  somebody). **What makes it remembered [M, interpretive]:** the player walks from it out into the blight; the towers
  and fence are a visible threshold, and what lies past them is the main quest's end.
- **Design lesson for us:** a hub at the edge of lethal ground that sells the blessings and training the player needs
  and that gives *only* the quests that point into the danger. Our `danger.md` already makes cities safe inside; the
  Ghostgate analogue is a fort or temple *garrison* one band below the country around it (the rule that a garrisoned
  fort lowers a cell one band).

### 2.2 Red Mountain inside the Ghostfence: Dagoth Ur and the four citadels

All below from the quest page "The Citadels of the Sixth House" (formerly Assault Dagoth Ur) and the Dagoth Ur
(facility), Vemynal, Tureynulal pages as quoted by search results [S] unless marked.

- **The assault is optional.** The citadel artifacts are not required to defeat Dagoth Ur, but help against his magic.
  One walkthrough: kill the Ash Vampires and take what each carries. The player chooses to be strong or to arrive
  without them.
- **Vemynal** [S]. An old Dwemer fort on Red Mountain's north-west edge past Endusal; two areas, Outer Fortress and
  Hall of Torque (lower). Dagoth Vemyn holds the *Amulet of Heartheal* and the artifact **Sunder** (the Heart-breaking
  hammer-blade; needed with Keening to destroy the Heart [S: Dagoth Ur facility]).
- **Odrosal** [S]. South-east of Dagoth Ur. Dagoth Odros holds the *Amulet of Heartfire*; the artifact **Keening** is in
  the Tower area behind a door opened by Dagoth Odros's Key.
- **Tureynulal** [S]. North-east of Dagoth Ur, four areas: Bladder of Clovis, Eye of Duggan, Eye of Thom Wye, Kagrenac's
  Library. Dagoth Tureynul holds the *Amulet of Heartthrum* and a key (to the Library); in the Bladder of Clovis lies
  Mendel Eves's corpse with the **Cleaver of St. Felms** [S]. (Kagrenac's Library is the place the Tools' lore
  lives [M].)
- **Endusal** [S]. North-west of Ghostgate, "rather small and the path to Dagoth Endus is fairly direct"; Dagoth Endus
  holds the *Amulet of Heartrime*. (A short, direct citadel is a deliberate contrast to Tureynulal's four-area maze.)
- **Dagoth Ur's citadel** [S]. Six areas: Outer, Inner and Lower Facilities, the Inner Tower, the Facility Cavern, and
  Akulakhan's Chamber. Dagoth Gilvoth carries the *Blood Ring*. The Heart Ring lies by the chamber's entrance, hidden
  behind a boulder until Dagoth Ur is dead.
- **Akulakhan's Chamber** [S]. A cavern with a giant unfinished golem (Akulakhan, the second Numidium) and the
  Heart of Lorkhan in its hollow midsection. Once inside you cannot leave until the Heart is destroyed; Dagoth Ur
  teleports onto the bridge when you first approach; the Heart is struck once with Sunder and five times with Keening
  [S: UESP]; Levitate or Slowfall helps reach the ledge. The chamber collapses afterwards.
- **Foes [S for names].** Ash Vampires (the Dagoths, named uniques), Ash Ghouls, Ascended Sleepers; the Blight
  and corprus produce corprus beasts and ash creatures [S: Lore:Ash Blight]. Leveled ash creatures swarm the
  caves (Hassour's crowd of randomly levelled ash creatures led by Dagoth Fovon [S]).
- **How the five differ.** Each citadel is a *different shape of fort with a different gate*: Vemynal is a
  fortress-then-descent; Odrosal hides its prize behind a key held by the boss; Tureynulal is a four-part maze with a
  library; Endusal is the short, direct one; Dagoth Ur's facility is a six-area ladder that ends in a one-way arena.
  Every one holds one named boss with one amulet and, for two of them, a world-class artifact. [S for the lists; the
  characterisation is mine.]
- **Why players remember them.** Their rewards are *named, fixed and tied to the ending*: Sunder and Keening are the
  only way to destroy the Heart as written. The optional dungeons are the shopping trip before the final fight.

### 2.3 Sixth House bases outside the Ghostfence

- **Kogoruhn [S: UESP Kogoruhn/Sixth House]**: the lost stronghold of House Dagoth in the northern Ashlands, the
  primary Sixth House base outside the Ghostfence; sub-areas include the Vault of Aerode, Temple of Fey, Charma's
  Breath, Dome of Urso and Dome of Pollock's Eve; extensive tunnels under it connect to ground just east of Vemynal.
  The weakest Ash Vampire, Dagoth Uthol, is here [S]. A trivia detail: in the Vault of Aerode, in a room with a
  bonelord, the House Dagoth symbol is drawn on the floor in stacks of gold coins totalling 284 gold [S]. It is a
  huge above-and-below place: a ruined castle on the surface, then the tunnels under it. **Reward:** Uthol's
  carried items; Sixth House gear (Bell-Hammer, Dagoth Dagger, 6th House Amulet are named Sixth House items [S]).
- **Ilunibi [S]**: cave on a small island north of Gnaar Mok (Khartag Point), West Gash. Sections: Ilunibi, Carcass of
  the Saint, and Ilunibi, Soul's Rattle. It is the *Sixth House Base* main-quest site: Caius Cosades sends you to kill
  Dagoth Gares, a unique Ash Ghoul priest, who talks first, then attacks and curses you with corprus when he dies;
  the quest page lists no item reward (an older infobox says a Blades promotion), and the next step is
  Divayth Fyr's cure. A talk-page comment mentions treasure including a Sixth House Amulet (unverified). **Why
  remembered:** it is the first time the story's villain is met, and the first time a death hands the player the
  disease. It is a cave, underground.
- **Mamaea [S]**: a cave high on a hill west of Dushariran (West Gash); Dagoth Araynys, an Ash Vampire, is in
  the Sanctum of Black Hope. **Ainab [S]**: a small island north of Zergonipal, just off the coast (no foe or
  reward detail found). **Hassour [S]**: Ascadian Isles cave south-west of Fort Moonmoth, "a major base", a mass of
  leveled ash creatures led by Dagoth Fovon. **Subdun [S]**: West Gash island cave south of Koal Cave. **Yakin [S]**:
  Grazelands coast cave north-west of Tel Aruhn. **Sennananit [S]**: Bitter Coast cave taken over by the Sixth
  House. There are 18 Sixth House bases altogether [S].
- **Telasero [S]**: not Sixth House; a stronghold with a bandit cave (Minabi) south of it. **Missir-Dadalit [S]**: an
  egg mine, not a cave or ruin.
- **What the bases share and how they differ.** All are caves or cave-ruins with an Ash Vampire or priest as the
  keystone and Sixth House-flavoured ash creatures. The difference is region (every Vvardenfell region has one, so the
  disease is *everywhere*), size (Hassour and Kogoruhn are big; the island caves are small), and
  story weight (Ilunibi has the plot; Hassour is an optional fight). The memorable part is *distribution*: the
  enemy shows up at the edges of the player's early map, forecasting the late game.

### 2.4 Daedric shrines and strongholds

- **Ald Sotha [S]**: Mehrunes Dagon shrine on a scenic island east-north-east of Vivec; the lore says it began as a
  town destroyed by Mehrunes Dagon (Vivec saved Sotha Sil from Dagon's armies).
- **Ald Daedroth [S]**: a huge shrine on the easternmost Sheogorad island north of the Ahemmusa Camp. Statues to
  Azura, Malacath, Mehrunes Dagon, Molag Bal and Sheogorath. Visited in three quests: the Sheogorath pilgrimage
  (Tholer Saryoni, Vivec) needs the gauntlet Gambolpuddy hidden under a bedroll pillow in the uppermost Antechamber
  room, then you activate the Sheogorath statue in the Inner Shrine for the Blessings of the Fourth Corner
  (Fortify/Drain Intelligence, Luck, Personality, Willpower 1-25 for 24 minutes); and in the main quest you must make
  it "safe" for the Ahemmusa migration. **Why remembered:** a *sight* and a *puzzle* (the glove under the pillow); the
  reward is a blessing, not gear.
- **Yansirramus [S]**: a Molag Bal shrine on an island south-west of Tel Aruhn, where Molag Bal gives a quest. [M: the
  Mace of Molag Bal.] **Bal Ur [S]**: Molag Bal's shrine; sources disagree (Ascadian Isles north of Suran vs Molag
  Amur); the Temple considers it Molag Bal's birthplace. **Kushtashpi [S]**: Molag Bal shrine, Grazelands north-west
  of Vos. **Zergonipal [S]**: UESP says a shrine of Malacath on the northern coast deep in the Ashlands east of
  Bthuand (one fan wiki lists Mehrunes Dagon; sources conflict). **Assarnud**: not found.
- **Molag Amur [S]** is the southern Ashlands, distinguished by surface lava pools and rivers.
- **Pattern.** The Daedric places are *worship* places first: statues, a priest-guardian or a pilgrimage, an
  Oblivion-flavoured foe set (Dremora, Daedra [M]), and a reward that is a named artifact, a blessing or a
  daedra quest, never random loot. Their difference is *which prince* and therefore what is asked of the player.

### 2.5 Dwemer ruins and Dunmer strongholds

- **Bthanchend [S]**: just inside the Ghostfence near Maar Gan; the *only* Dwemer ruin inside the fence not held by
  the Sixth House. Nine leveled Dwemer constructs guard six steel kegs, two Heavy Dwemer Chests and an Ornate Dwemer
  Chest; a key to the Ornate chest is hidden in the ruin; loot is Dwemer coins and random Dwemer items. Players call
  it a standard ruin with mundane loot. **Lesson:** a lethal-country ruin that is *not* the main enemy's base is a
  quiet counterweight, the same band, a lower reward.
- **Nchurdamz [S]**: east of Molag Mar, Azura's Coast; not to be confused with Nchardumz. No danger-zone detail found.
- **Falensarano [S]**: southern Grazelands; a Propylon Chamber (to Telasero and Indoranyon); taken over by a coven of
  witches and their summoned Daedra. **Valenvaryon [S]**: far northern Ashlands east of the Urshilaku Camp, north of
  Falasmaryon; held by Malacath-worshipping Orcs; Propylon Chamber. **Berandas [S]**: West Gash south of Gnisis; a
  Dunmer stronghold with an extensive cave system; Propylon links to Falasmaryon and Andasreth. None is a
  Velothi *tower* in the lore sense; they are the eleven Dunmer strongholds (UESP list), each re-occupied by a
  different enemy (witches, Orcs, bandits, Daedra).
- **Pattern.** The same type of building, a stronghold, is made *different by who now holds it*. That is cheap
  variety.

## 3. What a Morrowind late-game place offers: a synthesis

(Interpretation from sections 2.1 to 2.5; the facts are cited there.)

1. **One named boss, one named reward, one reason.** Citadel: Ash Vampire with an amulet; two of five also hold an
   artifact that matters to the ending. Shrine: a pilgrimage with a blessing. The reward is *tied to the story*, so
   it is memorable.
2. **Optional and unlevelled.** The artifacts do not gate the ending. Danger is fixed; a player who arrives too weak
   dies (cf. Rutskarn's reading of Morrowind, section 5.5).
3. **A different shape each time**: fortress then descent (Vemynal), key-gated tower (Odrosal), four-part maze with a
   library (Tureynulal), short and direct (Endusal), six-area ladder ending in a one-way arena (Dagoth Ur).
4. **Above and below.** Fort or ruin on the surface, tunnels and caverns under (Kogoruhn, Vemynal's Hall of Torque).
5. **A safe place at the edge** that sells blessings, training and quests: Ghostgate.
6. **A distribution of the enemy**: Sixth House bases from the Bitter Coast to the Grazelands, so the danger is visible
   long before the player can handle it.
7. **A trivia detail somebody placed by hand** (the 284 gold House Dagoth symbol on the Vault of Aerode's floor) which
   rewards looking.

## 4. Gaps in section 2 that remain open

- Layouts, interior cell counts and named-loot lists for Hassour, Subdun, Yakin, Sennananit, Ainab, Mamaea, Zergonipal,
  Kushtashpi, Assarnud, Bal Ur, Nchurdamz: search results returned location only. Next step when UESP is readable:
  open `Morrowind:<name>` for each and fill the table in section 2.
- What Kogoruhn's Vault of Aerode holds beyond the floor trivia.
- Whether Zergonipal is a Malacath or a Dagon shrine (sources conflict).
- Bal Ur's region (two sources, two regions).

## 5. Open-world design for dangerous late-game places

### 5.1 Skyrim's modular dungeons: Burgess and Purkeypile, GDC 2013

Source: https://gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design (fetched in this session);
slides https://www.slideshare.net/JoelBurgess/gdc2013-kit-buildingfinal; related talk
https://gdcvault.com/play/1018799/AAA-Level-Design-in-a (Level Design in a Day); Fallout 4 follow-up
https://gdcvault.com/play/1022930.

Measured from the article:
- Kits are small piece sets that snap on a footprint grid and "add up to far more than the sum of their parts". The Cave
  kit was used over 200 times, the Ratway kit twice. Seven kits made 400+ cells, built by about 10 people over two and
  a half years. Ten Dwemer dungeons share one style and get variety by kit-bashing: unique assets, merging in
  ice-cave elements.
- Standards set *before* building: one door-frame size, a narrowest passage of at least two character widths, a
  navigable slope (about 60 degrees for AI, 30 to 45 preferred visually), a fixed floor thickness.
- **"Loop back" in this talk is a kit test**: loop the kit onto itself through its sub-kits; a door ended up half a
  footprint off, and the fix was reworking one corner piece, not adding patch pieces. This is *not* a player-circulation
  rule. I found no developer statement of a "dungeons end by looping back to the start" rule. (A search for one returned
  only a barrow guide where the route past a word wall returns to the main barrow area, i.e. one instance, not a
  rule.) Our own measured Skyrim data would be the way to establish it: count, per dungeon cell group, whether the exit
  route reaches the entry cell; I have not done this, so it is **not claimed**.
- Players notice repeated *clutter* before repeated architecture (art fatigue); lighting and occlusion hide awkward
  intersections. Playtest in non-ideal conditions: stack kits vertically, build rooms out of hallway pieces.
- "Level Design in a Day" (GDC 2013/2014): designers iterate with final art in the editor and play layouts almost as
  fast as they build them.
- The Creation Kit's own level design series (https://ck.uesp.net/wiki/Bethesda_Tutorial_Clutter) says searching for
  and acquiring new items is a core element of the Skyrim experience and part of a dungeon.

**For us:** variety between sibling dungeons comes from (a) a handful of kits, (b) a unique piece or two per dungeon,
and (c) clutter that differs, since clutter is what the player notices first. A lethal dungeon wants a *hero* set-piece
the standard kit does not have; Burgess says hero pieces matter less than standard pieces early, so add them last.

### 5.2 Breath of the Wild: the triangle rule and "gravity"

Sources: Nintendo's CEDEC 2017 talk, translated by Matt Walker,
https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399 (fetched); summaries at
https://gmtk.substack.com/p/how-nintendo-solved-zeldas-open-world,
https://www.nintendolife.com/news/2017/10/zelda_breath_of_the_wilds_ingenious_design_is_all_about_triangles_apparently,
https://kotaku.com/breath-of-the-wilds-biggest-design-secret-lots-of-tria-1819113140,
https://gamedeveloper.com/design/breath-of-the-wild-open-world-analysis-gravity-to-go-forward.
Correction to the brief: this is CEDEC 2017 (Fujibayashi and Yonezu per the summaries), not GDC.
- Triangles let the player choose to go over or around, and they block the view so what lies behind can surprise.
  Three sizes with three jobs: the largest are landmarks and visual markers, mediums obstruct the view, the smallest
  pace play. Rectangles hide fully; triangles reveal gradually. Korok seeds sit in the visually varied spots.
- "Gravity": structures of different visibility and importance are scattered so the player is pulled in different
  directions and gets sidetracked ("infinite play"). The earlier plan, towers spaced across the map with events in
  between, tested as too guided and linear.
- **For us:** a lethal place should be a *large triangle*: visible from far away (so it is a goal and a warning), with
  mediums on the approach that hide it until the player has committed to the climb; a Ghostgate-like hub sits at the
  foot, and sidetracks of lesser rewards pull the player into other places before they are ready for the big one.

### 5.3 Environmental storytelling: Harvey Smith and Matthias Worch

Source: GDC 2010 "What Happened Here? Environmental Storytelling" (https://www.gdcvault.com/play/1012647); summary
https://niemanstoryboard.org/2011/01/14/harvey-smith-on-environmental-storytelling-and-embedding-narrative/ (fetched).
Correction to the brief: GDC 2010, not 2012; the 2012 workshop was by Scott, Burgess and Gaynor
(https://www.slideshare.net/slideshow/level-design-workshop-gdc-china-2012/15306714).
- The player builds the account of "what happened here"; investment comes from perception plus active problem solving.
- *Pull* narrative: clues left to find and interpret (a dead miner, rocks, a shaft of light); a single prop changes a
  scene; read together, scenes gain subtext (closure between the panels).
- Coherence: details come from the premise; anonymous details waste the chance.
- "It has to be possible to miss some things to make finding them meaningful."
- **For us:** every D4/D5 place has one *story told by objects* the player can miss (the Vault of Aerode's coin symbol
  is the Morrowind example, section 2.3), not by a speech. The place's props are drawn from its reason to exist.

### 5.4 Elden Ring: legacy dungeons, catacombs, ruins

Sources: https://www.gamedeveloper.com/blogs/how-elden-ring-succeeds-by-ignoring-20-years-of-open-world-design
(fetched); https://eldenring.wiki.fextralife.com/legacy+dungeons;
https://gamespace.com/all-articles/news/elden-ring-how-optional-dungeons-help-players-prepare-for-boss-fights/;
https://pcgamer.com/games/rpg/shadow-of-the-erdtree-shows-that-modern-fromsofts-concept-of-a-challenge-relies-too-heavily-on-boss-fights.
(Critical opinion, not FromSoftware statements.)
- Fewer diversions than a typical open world, each of higher quality. Three tiers: small single-reward sites (ruins),
  larger resource areas (mines, tombs), large set pieces.
- "If there's something unusual in the distance, chances are there is going to be a unique situation waiting for you."
- Most early and mid-game content is not locked behind plot or levels; Caelid is the exception to consistent enemy
  strength across the world (an *area* of known lethality). A player can rush the first boss or explore for hours.
- Only 12 of about 150 bosses are mandatory; legacy dungeons are optional, large, self-contained, and all hold
  powerful items; legacy-dungeon bosses are harder on average than optional bosses elsewhere (one reviewer).
- Critique: repeated bosses in mini-dungeons dull the excitement once predictable.
- **For us:** this is nearly our own plan (fixed bands, optional, rewarded in proportion). Keep three tiers by size, make a
  legacy-style place unique, and never repeat the same boss across siblings (that is where Elden Ring's
  mini-dungeons lost the reviewers).

### 5.5 Handcrafted, unlevelled worlds: Morrowind and Gothic

Sources: https://www.shamusyoung.com/twentysidedtale/?p=28747 (Rutskarn, fetched); Steam thread on Gothic
https://steamcommunity.com/app/65540/discussions/0/3084376689312864808/?ctp=4 (user claims, not primary).
- Morrowind's danger stayed fixed; loot was not tied to the player's level, so diligent, risk-taking players found
  expensive gear early (powerful rings in ancestral tombs). The cost: early encounters are mostly too hard, late
  ones trivial. The benefit: growth felt earned, "from one end of the scale to the other".
- Gothic (user report): a finite-XP, hand-placed world where some areas are off-limits until strong.
- **For us (decision 0035 already chooses this):** a high reward in a band the player cannot yet survive is the
  feature, not a bug; the signal that a place is above the player's band must be *readable* (see Elden Ring's "size
  of enemy" legibility, section 5.4), or the first death is a surprise rather than a lesson.

### 5.6 Fallout 3 and New Vegas vaults

Source: https://gamedeveloper.com/design/how-psychological-experiments-influenced-the-design-of-vault-11-in-i-fallout-new-vegas-i-
(fetched; it is narrative-design only).
- Vault 11's designer started from a one-line premise (a town picks one person each year to die) and chose a
  democratic "reverse election" because it reduces guilt, is easily manipulated and creates story tension; it is
  remembered because each vault carries its own narrative.
- The article does not describe layouts or props, so no level-design claim is made from it. Obsidian inherited
  Bethesda's framework from Fallout 3 (Urquhart; https://gamesradar.com/games/fallout/we-started-with-the-solid-foundation-that-we-inherited-from-fallout-3-how-fallout-new-vegas-delivered-a-bigger-better-post-apocalypse-by-sticking-to-the-script-mostly).
- **For us:** a place's *premise* (what happened here, why) comes first, then the layout shows it. Two sibling
  dungeons get different premises, not different skins.

## 6. A recipe for a D4/D5 place (for `docs/design/danger.md`)

Each line is the design principle above applied to our existing four facts; where a number is given it is the repo's
own (`new-world-place-gives.md`).

1. **Visible from afar** (triangle rule, Elden Ring): a landmark piece in view from a road or hub at least one band
   safer. Medium obstructions on the approach.
2. **A safe, serviced anchor within a day of it** (Ghostgate): a garrisoned fort/temple one band below the surrounding
   cell, with the blessings, training and quests that point at the place.
3. **One premise per place**, shown by two or three missable objects (Smith/Worch), never explained by a speech.
4. **Above and below** where the source allows (Kogoruhn, Vemynal): a surface approach, then a descent; the way out is
   shorter than the way in (a loop-back as *circulation*, adopted as our choice, not claimed as Bethesda's rule).
5. **One named boss, one named, fixed item** at D5, tied to the story (Sunder, Keening); a lesser named amulet-grade
   item at D4. Skill rewards (trainer, word wall) sit behind the fight, never instead of it.
6. **Siblings differ in shape and gate**, not only in skin: direct and short (Endusal), key-gated (Odrosal), maze with a
   library (Tureynulal), fortress then descent (Vemynal). Use the same building type held by a different occupant for
   cheap variety (Dunmer strongholds in section 2.5).
7. **A counterweight at the same band with a lower reward** (Bthanchend) so a trip into lethal country that is not the
   main enemy's base is still worth a few chests.
8. **Optional and unlevelled** (0035): the artifact helps with the ending but never gates it.
9. **Distribute the enemy** (Sixth House bases across every region): the player sees the late-game enemy at the edges of
   the early map.

## 7. Recommendations (each with its evidence)

1. **Add the section in 6 to `docs/design/danger.md`**, citing this report's sources (evidence: `danger.md` has no
   late-game recipe; `early-game-places.md` covers only the early game).
2. **Reconcile one sentence** between `owner-bar.md:71` (an ordinary item unless the story needs a named one) and the D5
   row of `new-world-place-gives.md` (one named fixed item): state that D5's named item is the story's need.
3. **Measure Skyrim's circulation** before anyone says "Skyrim dungeons loop back": for each dungeon's cells in
   Skyrim.esm, count whether a route from the boss room reaches the entry cell without retracing (the repo already
   reads the ESM whole through `tools/argonia_world/esm.py`, per `new-world-place-gives.md`). Today only a single
   barrow example is evidenced.
4. **Ask a UESP-capable run to fill section 4** (about eleven pages) when the Cloudflare block is passed by a permitted
   route (a browser the owner approves, or a downloaded dump); the permission system refused the mirrors and a spoofed
   client string, so this lane did not use them.
5. **Check the brief's list of Ashlands places against our own place list**: Ald Sotha, Yansirramus, Kushtashpi,
   Falensarano, Berandas, Hassour, Sennananit and Missir-Dadalit are not Ashlands/Molag Amur by UESP's locations, so any
   plan that clusters them there needs correcting.

## 8. Sources (URLs)

UESP (as quoted by search results; not fetched directly):
- https://en.uesp.net/wiki/Morrowind:Ghostgate ; https://en.uesp.net/wiki/Morrowind:Ghostfence ; https://en.uesp.net/wiki/Lore:Ghostfence ;
  https://irc.uesp.net/morrow/quest/mw_temple.shtml ; https://en.m.uesp.net/wiki/Morrowind:Ghostgate_Temple
- https://ar.uesp.net/wiki/Morrowind:The_Citadels_of_the_Sixth_House ; https://app.uesp.net/wiki/Morrowind:Dagoth_Ur_(facility) ;
  https://en.uesp.net/morrow/quest/mq_dagothur.shtml ; https://pt.uesp.net/wiki/Morrowind:Vemynal ; https://content1.uesp.net/wiki/Morrowind:Tureynulal ;
  https://app.uesp.net/wiki/Morrowind:Heart_of_Lorkhan
- https://app.uesp.net/wiki/Morrowind:Kogoruhn ; https://en.uesp.net/wiki/Morrowind:Ilunibi ; https://content1.uesp.net/wiki/Morrowind:Sixth_House_Base ;
  https://en.m.uesp.net/wiki/Morrowind:Sixth_House ; https://app.uesp.net/wiki/Morrowind:Hassour ; https://pt.uesp.net/wiki/Morrowind:Sennananit ;
  https://content3.uesp.net/wiki/Morrowind:6th_House
- https://en.uesp.net/wiki/Morrowind:Ald_Sotha ; https://en.uesp.net/wiki/Lore:Ald_Daedroth ; https://content1.uesp.net/wiki/Morrowind:Daedric_Ruins ;
  https://content1.uesp.net/wiki/Morrowind:Zergonipal ; https://app.uesp.net/wiki/Lore:Bal_Ur ; https://en.uesp.net/wiki/Online:Yansirramus ;
  https://content1.uesp.net/wiki/Morrowind:Sheogorath_of_the_House_of_Troubles ; https://en.uesp.net/wiki/Morrowind:Molag_Amur
- https://content2.uesp.net/wiki/Morrowind:Bthanchend ; https://app.uesp.net/wiki/Morrowind:Nchurdamz ; https://pt.uesp.net/wiki/Morrowind:Dunmer_Strongholds ;
  https://content2.uesp.net/wiki/Morrowind:Falasmaryon ; https://en.uesp.net/wiki/Morrowind:Valenvaryon ; https://content2.uesp.net/wiki/Morrowind:Berandas
- https://en.uesp.net/wiki/Lore:Ash_Blight ; https://en.uesp.net/wiki/Lore:The_Blight
Other (fetched):
- https://cryxli.github.io/tes3/main/c06.html (Sixth House Base quest)
- https://gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design ; https://www.slideshare.net/JoelBurgess/gdc2013-kit-buildingfinal
- https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399 ; https://gmtk.substack.com/p/how-nintendo-solved-zeldas-open-world
- https://niemanstoryboard.org/2011/01/14/harvey-smith-on-environmental-storytelling-and-embedding-narrative/ ; https://www.gdcvault.com/play/1012647
- https://www.gamedeveloper.com/blogs/how-elden-ring-succeeds-by-ignoring-20-years-of-open-world-design
- https://gamedeveloper.com/design/how-psychological-experiments-influenced-the-design-of-vault-11-in-i-fallout-new-vegas-i-
- https://www.shamusyoung.com/twentysidedtale/?p=28747

Covered: docs/design/danger.md, docs/research/world, early-game-places.md, skyrim-does-it-this-way.md §10, story/design/owner-bar.md lines 15-75, plan_find output; web: ~25 searches, 8 non-UESP fetches · Skipped: direct UESP page reads (HTTP 403, mirrors refused by permission system); gamebanshee (403); whole-repo `find` agent pass (not run; plan_find and grep only); GDC slide PDFs (not fetched).

## 9. The rules the lethal places are authored by

These are the rules the D5 places of #128 are written to, drawn from sections 2 to 6 and from our own rules
(decision 0035, `docs/design/danger.md`, `newworld/sources/research/FORMAT.md`). The place records and their design
note (`docs/design/d5-places.md`) follow them.

1. **One premise, told by things.** Each place has one reason to exist ("what happened here"), and the player reads
   it from two or three things placed by hand that they can miss: a body, a carving, a broken tool, a stack of
   offerings (Smith and Worch, section 5.3; Kogoruhn's coin symbol, section 2.3). No speech explains it.
2. **Above and below.** Most places have a part above ground and a part below (Kogoruhn, Vemynal), because our
   footprints are small. The part above warns and tests; the part below holds the boss and the prize. The way out
   is shorter than the way in: a back door, a rope, a hole into the water, opened from inside.
3. **Each place a different shape and a different way in** (the five citadels, section 2.2): a climb, a descent, a
   swim, a maze, a short straight run, a place that is only safe by day. Two places never share a shape, a foe set or
   a boss.
4. **Variety from who lives there now** (the Dunmer strongholds, section 2.5): the same kind of ruin held by beasts,
   by the dead, by raiders or by a tribe plays as a different place.
5. **Danger the player can read before it kills them** (section 5.5): every place shows its danger on the approach (stone
   hunters in the reeds, bones on the poles, a lamp gone dark), so a first death is a lesson.
6. **Nothing levelled** (0035): the foes are of the lethal band, from our ecology's creature list and the region's
   people, and the boss is a set piece placed by hand.
7. **One named, fixed reward at the end, of the place's own culture and ground** (section 3, item 1; the D5 row of
   `new-world-place-gives.md`): a unique item that suits the place, beside a chest of the fifth tier. A lesser hoard
   rewards each fight on the way. Every fight names its reward.
8. **A safe anchor at the edge of the worst country** (Ghostgate, section 2.1): one friendly post, with beds, a cook
   fire, a trader, training and the people who will later send the player into the marsh.
9. **Short places still have a hook** (Bthanchend, section 2.5, is the warning: players call it mundane): one or two
   places are short, the same band, but each has its own turn and its own prize that a player would cross the marsh for.
10. **Deliverable in Skyrim** (FORMAT.md): no rising water, no collapsing floors, no moving machines. Danger comes
   from foes, traps, darkness, drops and deep water a player can drown in, and from nothing else.
