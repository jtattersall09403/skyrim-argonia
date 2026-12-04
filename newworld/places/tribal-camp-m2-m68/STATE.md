# Karsh-Naal Camp (tribal-camp-m2-m68): state

**What it is.** A camp of tribeless Naga in the Valley of Storms, held for the Unbound, who pay the Naga to guard the
sap their crews draw. Its record's disposition is **hostile** ("a camp whose own people attack"). MN04 (The Sap Camp)
is set here: Sesk is caged at the west edge, and the key is on Jeeta-Sakka at the longhouse fire. Its source is
Ree-An-Wo (King of the Murkmire), carried whole; the longhouse and its cellar come from Dushnikh Yal. It has no
native law.

**Owner.** Notes n1 and n2 answered 2026-11-29. Populations ruling 2026-12-04 applied and landed (0e09bc140): six.
- Jeeta-Sakka (day, 9-21) and Mazh-Teel (night, 21-9, sleeps in the longhouse by day; shown as "Guard") patrol the
  fire's south side, built as bandits that challenge at range (aggro radius 2048/1024/512). MN04 has guard-1 only.
- Hesseth and Vuxalt are paid Naga who do not fight (`fights` false: Unaggressive, Cowardly, HelpsNobody, no crime).
- Sesk stays caged. Druuz, Ozhi-Rak, Nakhoo and Sileeth went with beds, stock, talk and p10/12/14/16; story DB refreshed.
- Every stand by a fire keeps 0.8 m clear of its stones (`fires.stand_faults`, in draft check).

**For the quest lane (not this place's files):**
- Jeeta-Sakka is the place's own person, cast as MN04's hostile Jeeta-Sakka.
- Every hostile here is built as Skyrim's bandits; the quest compiler gives MN04's guard-1 the town faction.

**Signs and banners (2026-12-01, #108 item 37).** The carried sources hang none (Ree-An-Wo 0, Dushnikh Yal 0,
measured by `signs-count`). Decided: one piece, a Naga bone chime (Mud Mother Grove's, scale 0.5) hung on one tie
under the longhouse door's timber arch (`SIGNDOORCHIMECHIME`, `SIGNDOORCHIMETIE`), bones at the threshold of the
Orc-built house that holds the pay. Not hung, and why: the band is tribeless (no tribe's colours; the clawed hide
banner is the Veesa-Teeleel's); the Unbound are secret and have no banner (Sesk names them only once freed); nothing
is sold to strangers (hostile camp), so no trade mark; bunting, tapestries and feathered baskets belong to a
settled tribe or a festival. Bone already marks the camp at every scale (trophy pole, totem, shrine).

**Walks 1-3 (2026-12-04), done.** Every ledger row seen or not-a-fault (walk-faults.jsonl, walks.jsonl). Mossy rock
caps read as moss, not water, in bench 5 stills 1187-1195. Bench limit: no navmesh, so the day patrol is not shown.
**Pass 2026-12-04 evening (#118 items 28, 29; lead's adds).**
- People: the record's 6 is 4 own + 2 quest people (guard-1, Sesk), as `populations` counts; the consistency rule
  now counts them too (test). Hesseth and Vuxalt sit at the landing fire 20-23 (the arrival scene's speakers; scenes
  check 0 faults); Mazh-Teel patrols 20-8, overlapping Jeeta-Sakka 20-21. Outdoors by day 2.9 (hostile camp, 3).
- Cage (28): the only piece is the place's MetalCage01 (LOOK017PLACE); its hinged front panel with the chain is part
  of the mesh (still 701). MN04 is not built, so no MetalCageDoor is in the game. Cage z 236 (was 156 at the owner's
  look, 242 since 12-02): every corner leg in the ground. Quest rows (cage door, Sesk) lowered 6 with it. For the
  quest lane: when MN04 builds its MetalCageDoor01, check it against the mesh's own panel.
- Rocks (29): north rock and four bank rocks sunk; eight closed mossy boulders set into the creek bank, top at the
  lip (LOOK028-035). Every north and bank rock's bottom rim at or under ground or water (measured by triangles).
- Boat: the one boat (LOOK007PLACE, ALPABoat02) lies flat on the water; no upright boat here.
**Stand list for the post-deploy stills** (item | spot | facing):
- 28 cage | -45150,127636 | W; -45518,127250 | N; -45850,127950 | SE
- 29 north rock | -45900,129100 (water) | E; -44300,129100 (camp) | W
- 29 bank | -46400,128900 | E; -46700,128900 | E; -47000,128300 | NE; -46950,127000 | NE
- 29 south bank | -44900,123500 | NE; -44950,124924 | SW
- scene | -44137,125685 landing fire, hour 21 | Hesseth and Vuxalt there
- boat | -46868,127456 | from above
