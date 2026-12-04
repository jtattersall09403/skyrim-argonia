# Karsh-Naal Camp (tribal-camp-m2-m68): state

**What it is.** A camp of tribeless Naga in the Valley of Storms, held for the Unbound, who pay the Naga to guard the
sap their crews draw. Its record's disposition is **hostile** ("a camp whose own people attack"). MN04 (The Sap Camp)
is set here: Sesk is caged at the west edge, and the key is on Jeeta-Sakka at the longhouse fire. Its source is
Ree-An-Wo (King of the Murkmire), carried whole; the longhouse and its cellar come from Dushnikh Yal. It has no
native law.

**Owner.** Notes n1 and n2 answered 2026-11-29. Populations ruling 2026-12-04 applied (c885c5089): six occupants.
- Jeeta-Sakka (day, 9-21) and Mazh-Teel (night, 21-9, sleeps in the longhouse by day; shown as "Guard") patrol the
  fire, built as bandits that challenge at range (aggro radius 2048/1024/512). Quest guard-1 is MN04's to set.
- Hesseth and Vuxalt are paid Naga who do not fight (`fights` false: Unaggressive, Cowardly, HelpsNobody, no crime).
- Sesk stays caged. Druuz (no service, no give), Ozhi-Rak, Nakhoo and Sileeth went, with beds, stock, talk, p10/12/14/16.
- Owed: `tools.newworld.refresh`, to drop the four from the story DB. Blocked by Helstrom's items Skyrim.esm:01B276 and
  01AFC6 missing from items.json, so draft check shows 11 "unsaid" rows for the four until the refresh runs.

**For the quest lane (not this place's files):**
- Jeeta-Sakka is the place's own person, cast as MN04's hostile Jeeta-Sakka.
- Every hostile here is built as Skyrim's bandits; the quest compiler gives MN04's three the town faction.

**Signs and banners (2026-12-01, #108 item 37).** The carried sources hang none (Ree-An-Wo 0, Dushnikh Yal 0,
measured by `signs-count`). Decided: one piece, a Naga bone chime (Mud Mother Grove's, scale 0.5) hung on one tie
under the longhouse door's timber arch (`SIGNDOORCHIMECHIME`, `SIGNDOORCHIMETIE`), bones at the threshold of the
Orc-built house that holds the pay. Not hung, and why: the band is tribeless (no tribe's colours; the clawed hide
banner is the Veesa-Teeleel's); the Unbound are secret and have no banner (Sesk names them only once freed); nothing
is sold to strangers (hostile camp), so no trade mark; bunting, tapestries and feathered baskets belong to a
settled tribe or a festival. Bone already marks the camp at every scale (trophy pole, totem, shrine).

**Walk 3 (2026-12-04), cure-then-see on the play machine.** Plugin hash proven at each bench; benches 2-4 recorded in
walks.jsonl. Seen: F002 913, F007 920 (bench 2); F010 927, F011 930, F013 929 (bench 3); F006 950 (bench 4: the ramp is
SOMRPlatformRamp, the same planks with no rail or post). Not faults: F004, F008 (SKSE door text), F009.
Open: F012, the rapids water in the channel under the platform (951): it is not the place's (no ref, no ground water);
raising the hollow about 60 did not clear it. Still owed: a true-build still for F001, F003 and F005.
Aggro reading: not in combat at 2600, 1800 and 900; in combat at 400.
Bench limit: no navmesh, so Jeeta-Sakka cannot leave the longhouse for her day patrol on the bench.
**Walk 1 pass (2026-12-04).** Ledger F001-F006 answered: F004 not a fault (the cage's hinged front panel is its
door, on the ground); F001-F003, F005, F006 cured (notes in walk-faults.jsonl). Tools fixed: hostile rows built as
Skyrim's bandits; a hostile place's rooms unowned; names never from a template; look --stand ignores trees. Record:
combat-foes 5; the pay chest no one's. Hand work: trophy pole a head on a pike, shrine an Argonian totem, fire a
stone-ringed campfire, north rock slab removed, moss cliff sunk, banks by the cage rounded, a burner at the
longhouse door, stair fern removed, draft bare run. Next: the re-walk retakes (faults retakes).
**Walk 2 pass (2026-12-04, lead's cold read).** Fire set (LOOK008 hearth, LOOK009 light, LOOK025 embers, bare
row) moved 1.8 m south to (-43700,127560), 3.4 m clear of the shrub tree's roots, ring all round; its warm-hands
and sitting markers with it; guard-1 to (-43790,127560); path.04 rounds the fire camp's north side so the paths are
one network; the landing cook pot moved onto its burner. Stair ferns: gone since walk 1 (FSXFS785 deleted, a plant
ref, not paint). Moss cliff HDSGW1: the game draws solid rock (stills 699, 700): a studio drawing fault, no change.
Creek-bank vertex (4,23) of cell -12,31 lifted to 30 (it dipped 5 under the water, a lone pit). draft check PASS.
