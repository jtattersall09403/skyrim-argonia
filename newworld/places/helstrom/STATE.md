# Helstrom: state (current truth)

- Helstrom is the capital of the Root-Folk, the Argonian tribes of Black Marsh's interior, and it is built round the Hist, their sacred tree. The place is the Helstrom of the earlier Black Marsh & Valenwood mod, carried over whole and built as a city to the design in newworld/places/helstrom/design.md (issue #118).
  The walk after the places deploy 7f0d780c4 is being done in the worktree ~/.argonia/wt/helstrom-walk3, on the branch lane/helstrom-walk3.
## Walk (2026-12-05)
- Walks helstrom-3 and 3b: F001 F005 F013 F002 F022 F059 seen cured; Xanmeer doors and offering stand read right.
- Walk helstrom-4 (2026-12-06, deploy with 1.02 houses, council move, Runners' Room, F059 cure): tower door
  headroom good; council front and back doors open from their landings; Runners' Room door named, Adept, both
  sides; F059 seen; F014 F007 F019 not faults; F050 not seen from 40 m (a near world cypress). Session wedged
  after the door tool pressed E on a locked door (lockpicking; HUD and activation gone after ESC): XSGMEE
  (Boatmen's Lodge), 8G52S8, 11GR3E inside, Whiterun save control, Dragonsreach music still owed.
## Done this lane
- F059: the place writer dropped copied rooms' portal links (XPOD, XMBO, linked rooms): Write.cs RoomsAndPortals;
  tools/places/portals.py in the place check (deployed plugin: 6 bad, Helstrom 3, Dushnikh Yal cellar 3; now 0).
- Xanmeer music: space.json music "place" (Write.RoomMusic honours music: place | dungeon).
- Spare mat: people row owns_beds; Nesh-Deeka owns NESHSPAREMAT.
- faults: owed ratchet files no longer set stills aside.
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
- 13 town scenes whose pairs never met at the spot cured by routine stops; scenes check now tests nearness.
## Decisions
- Every tower unit is at an absolute 1.02, not 0.72 x 1.02: at 0.72 a door mouth is about 133 against a person's 128 (lead, 2026-12-06); where a street clashes, the street gives way.
- The 2 Dec shrink answered owner item 118.36 (doors two or three times the player's height), F056: no return to 1.3.
- The load-order theory for F059 was measured wrong: foreign bases are copied into the places plugin.
- End the time log pass before every landing: the landing's own build logs to it while a pass is open.
- A look call with negative coordinates puts its options first and its positionals after `--`.

## Hand checks owed at the next walk
- Nesh-Deeka's topics told two ways (the block in docs/design/blocks.md): in the Runners' Room ask "The Runners' Room" (the cover answer); `help ARG_F_faction_toh_reel_ka_contact 4`, `player.addfac <id> 0`, ask again (neither answer); `help ARG_F_faction_toh_reel_ka 4`, `player.addfac <id> 0`, ask again (the order's answer only); `player.removefac` both, ask again (the cover answer).
- Ah-Meesei's own kit (MN05, at the Boatmen's Lodge): woven clothes and a bamboo hat, an Argonian hunting bow and bone dagger; no Dark Brotherhood armour.
- Xanmeer hall at a hearing's hour (the built scene's hour, set by console): one hearing watched through, every line read; speaker, courier and Meeja-Tsoi at their posts, a greeting and two topics each (talk:helstrom:seen); the three Tally chests. Stills each (#119 items 4, 5).
