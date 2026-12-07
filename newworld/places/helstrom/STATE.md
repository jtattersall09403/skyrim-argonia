# Helstrom: state (current truth)

- Helstrom is the capital of the Root-Folk, the Argonian tribes of Black Marsh's interior, and it is built round the Hist, their sacred tree. The place is the Helstrom of the earlier Black Marsh & Valenwood mod, carried over whole and built as a city to the design in newworld/places/helstrom/design.md (issue #118).
  The walk after the places deploy 7f0d780c4 is being done in the worktree ~/.argonia/wt/helstrom-walk3, on the branch lane/helstrom-walk3.
## Staffing (2026-12-06, #118: every place done with its people)
- Landed aa3b5e3b4: working day of the 20 trade buildings (hand-set round scene stops), 10 traders with written
  lists, trainers Ishaxa Archery, Tzalun One-handed, Meshu-Ka Smithing (Journeyman), Causeway Watch kept in turn,
  the Pilgrims' Rest's mat to rent (LOOK106PLACE); shop keys with every hand (doors.py); promises p199-p212.
- Shops lock when their people are out (Adept, lock list); workshops and inns stay open; Egg House Expert, no key.
- Lane helstrom-talk: talk revised for the 13 whose work changed; the balm hearing (Wujeel, Ajum-Teel, 13:00).
- Gaps: no bone or feather charm item (the jeweller sells silver and gold); the Egg House key and reward are the
  parked communion quest's.
## Walk (last helstrom-4, 2026-12-06)
- Owed at the next slot: XSGMEE and 11GR3E from inside, 8G52S8, the Whiterun save-name control, Dragonsreach's
  music, the Xanmeer hearing, three Tally chests, the road in for grass, F060, F015; and from staffing one still
  per quarter at a working hour, the three trainers' menus and one trader's by E, the balm hearing at 13; a night
  still (20 to 23 h) at the city Hist and its sap pool for the torchbugs (LOOK108, LOOK109).
## Houses at 1.02 (landed 898c7e67f, Feather Exchange after)
- Every tower unit (dome, entrance, door, frame) at 1.02, doors seated: open 135 x 188, headroom 184-185, sill 0
  (Stew Pot leaf 119; Causeway Watch 183). Sap House set to the common door offset; Feather Exchange raised 17.
- Council moved 360 east whole (back door had come out into the Hist's root); walks re-laid from both landings,
  door guards' spot, a patrol point, the yards' paint; frames keep their entrance carrier.
- Dressing round each grown house moved out with it (unshrink.py in scratch); lanterns back on posts; lookout and
  boat clear; plants cleared again. Sill doors seated (6); doorfit owed: 4 left, the source's own load doors
  (JE5874 Lilmoth-scale door 320, XSGMEE ship hatch, 8G52S8 the Xanmeer's great door, 11GR3E door in a mud mound).
- Runners' Room: ledgers swapped for letters and parcels; chest A named "Runners' Chest" (MN05).
- F014: the glow sits by a scale-8 source mud rock (cave rock model, 1 of 19); a matte pile swap was tried and is
  the wrong shape; judged in game first. F007: the source's moss-post stockade; reads as built in the studio, judged
  in game. F019: a palm behind a roof, judged in game.
## Level over the rebuilt world (2026-12-06)
- Cause of the 171 reds: ground unchanged (land key 20261111T100156Z; old world plants sit on today's ground);
  the rebuild re-laid the world flora and the first refresh died before the clearance. Proper refresh: 171 to 8.
- Hand: 8 far-west source plants seated; 6 world trees and the source's great tree out of the A4 lines; the east
  street bent north of the Causeway Watch (kept at 1.02) on the mesh; west road bent south round two mesh holes.
## City design on the Atlas (2026-12-06)
- The city's design lives in design.md here (moved from docs/design/places/helstrom-city.md), current as built, story
  parked; the Atlas shows any place's design.md. Owed by it: staffing of 20 trade buildings, 10 traders, 3 trainers.
- Way to the Xanmeer as built: Market Street from the Hist Road; the West Road from the west lanes (design, streets, mn05 lines agree). Every talker has a sheet; Levy's Post is by the Hist Square, not the gate.
## Decisions
- Every tower unit is at an absolute 1.02, not 0.72 x 1.02: at 0.72 a door mouth is about 133 against a person's 128 (lead, 2026-12-06); where a street clashes, the street gives way.
- The 2 Dec shrink answered owner item 118.36 (doors two or three times the player's height), F056: no return to 1.3.
- The load-order theory for F059 was measured wrong: foreign bases are copied into the places plugin.
- Before landing a change to stops, walks or exterior pieces: build the tree and run `check helstrom --only people,streets` (the lane check's draft check has no built mesh; F060's rocks and the Smokehouse stops passed it red).
- End the time log pass before every landing: the landing's own build logs to it while a pass is open.
- A look call with negative coordinates puts its options first and its positionals after `--`.

## Hand checks owed at the next walk
- Nesh-Deeka's topics told two ways (the block in docs/design/blocks.md): in the Runners' Room ask "The Runners' Room" (the cover answer); `help ARG_F_faction_toh_reel_ka_contact 4`, `player.addfac <id> 0`, ask again (neither answer); `help ARG_F_faction_toh_reel_ka 4`, `player.addfac <id> 0`, ask again (the order's answer only); `player.removefac` both, ask again (the cover answer).
- Ah-Meesei's own kit (MN05, at the Boatmen's Lodge): woven clothes and a bamboo hat, an Argonian hunting bow and bone dagger; no Dark Brotherhood armour.
- Xanmeer hall at a hearing's hour (the built scene's hour, set by console): one hearing watched through, every line read; speaker, courier and Meeja-Tsoi at their posts, a greeting and two topics each (talk:helstrom:seen); the three Tally chests. Stills each (#119 items 4, 5).
## Judged in game (owner, 2026-12-06)
- Local map: open it in Helstrom; every trader's door and every hall the quests send the player to shows its name
  on its door marker, as in Whiterun. No street name signs in Helstrom and no written guide to the city.

## Signs and banners (2026-12-07, lane helstrom-signs; verdicts ~/.argonia/state/banners-owner/helstrom-verdicts.md)
- No street name signs. The draft check reads every sign's fixing, headroom and cloth sweep from the meshes: 0 open.
- Banners: 15 of the Xeech-Leel's (00D019) on poles: the three ways in, the waymark, the Xanmeer's door, the
  Council House's two doors, the Levy's Post, the Wardens' Quarters; 4 on the Xanmeer inside its hall (00D01A, the
  Xanmeer cloth with the Xeech-Leel's mark); 2 Sisei-Xul at the Tree-Minders' Hall; each pole banner on a rod fitted
  to its cloth. Down: Hist Square, Causeway Watch, the bend stall, the West Road fork, stray lodging marks. Owed: the
  4 Xanmeer hall banners still hang on short 0.4 rods (ties past the rod's ends; the check reads the exterior only).
- Trade signs: the Stew Pot's general trader's disc on its own post (it lets no beds; the Skyrim board gone); the
  clawed hide banner, now the hunters' and trappers', on a pole at the Hide House's door (down from the Xanmeer,
  the Hide House's disc gone); the sap seller's beam let into its porch; the smith's disc on its porch wall; the
  spell seller's banner on its rod.
- Owed, discs of the wrong trade: "General trader" at the Offering House, Carvers' Hall, Smokehouse, Feather
  Exchange and Trappers' Hut; each wants the disc of its own trade (the Trappers' Hut may take the hide banner).
- Door names on the local map: every one of the 52 rooms with a way in from outside has one load door, none hidden
  from the map, and each shows its room's name. The two rooms reached from inside (Council Strongroom, Ruusa-Wan's
  House behind the Market Cave) show theirs on the inner door.
- Owed, door names that disagree with design.md's names on the door: "Helstrom Xanmeer" should read "The Xanmeer";
  "Market Cave", "Tree-Minders' Hall" and "Boatmen's Lodge" should read "The Market Cave", "The Tree-Minders' Hall"
  and "The Boatmen's Lodge", like every other hall and trade of the city. Each is the `name` of its
  spaces/*/space.json (HelstromXanmeer, 01cellDUPLICATE002, 01BlackRoseJail, 01Ship).
