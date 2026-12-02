# Helstrom: state (current truth)

- Place: the Root-Folk's capital. Source: BMV Helstrom, carried whole. Plan of the city: streets.md. Owner walk
  2026-12-02 (#118) answered in this pass (branch worktree-agent-a27dd905b93ea3da7).

## Done (committed on the branch, #118)
- Doors and scale:
  - 37 over-scaled stronghold houses shrunk whole about their door's foot, so the door leaves are about 178 units tall.
  - 20 shut static doors stand in the doorless entrances (SHUTDOOR01 to 21; 15 is gone, it was buried).
  - The 15 Cipactli stand-in load doors and 4 roomless or stray load doors removed.
  - 25 doors lead to rooms (17 homes and 8 services). Nothing starts disabled.
- Stone swap: the smithy, the Levy's Post and the Wardens' Quarters are now the city's dome with a mud entrance. The
  council house (Dragonthorn Manor) is the larger tower with a Velothi entrance, with a second entrance for its back
  door. Each keeps its door, room and arrival.
- Banners of ours, hung by signhang:
  - the Sisei-Xul banner on cypress poles at the 3 ways in (GATE*);
  - the council house, both doors (COUNCIL1-2, COUNCILW1-2);
  - the Levy's Post and the Wardens' Quarters (LEVY1, WARDENS1);
  - the Xanmeer's door (XANMEER1-2) and the Hist Square's way in (SQUARE1-2);
  - the landing's Boatmen's Lodge banner (LANDING1) and the hall's spells banner (HALLSPELLS1).
  - The banner's `where` text in faction-banners.json is updated to match.
- The skull: the untextured Black Marsh cobraskull is swapped for Skyrim's dragon skull (SKULLSWAP), seated on
  its mound. The waterfall spray over it is removed.
- Arrival: arrival.json is at the South Gate, (-76030, 54740), facing north. Marker row: helstrom.ARRIVALSOUTHGATE.
- People: 35 sleeping mats in 13 houses are now the town's bare rustic beds, in the same spot with the same owner.
  The safe house keeps its mats.
- Parity faults in the rooms are mended (see git log). Floating plants left on old roofs removed.
- Tool fixes, each with a test:
  - edits: the bundle's struct key;
  - teleports test: no longer reads the real place;
  - look: `--flag=value`, so negative `--stand` values work.

## Last checks
- probe --all (21:40): 9 floats (7 plants, now deleted; the lantern LOOK180SWAP and the light 9G2W, to accept).
  39 "stands in a walk", all source pieces as before.
- Not yet run on this pass: the build, the checks, parity and life. Held by the lead's ruling until the integration
  lands on main.

## Next
- When the lead says the integration has landed:
  - rebase on main;
  - build and check, including parity and life;
  - accept with reasons: the hall's cave-mouth doors BEYD and MT324, the Xanmeer door TP78 at the pyramid face,
    9G2W and LOOK180SWAP;
  - idle markers and seats to life's floors (R33: 0 markers and 68 seats for 96 people), using the life tool's
    proposals;
  - then the hand-over captures.
- Ways in, gate surrounds, the main street and the street to the Xanmeer: wait for the design lane's design. My
  notes for it are in ~/.argonia/state/helstrom-approach-notes.md.

## Decisions
- The Sisei-Xul banner stands for the city's assembly, because the tree-minders sit in it and their mother hall is
  here; the assembly has no banner of its own. The Archwardens are not used, because no invader rules Helstrom.
- The claw hide banner (00GV_Banner01) hangs askew on a rod (its cloth is rigged diagonally), so it is not used.
- Weighs-Every-Coin trades in the Market Cave. The levy keep the Levy's Post and the Wardens' Quarters by day.
