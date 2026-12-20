# Castle Giovesse: state

**What it is.** A ruined Imperial castle on a marsh hill south of Gideon, built whole by the owner's city kit: the
keep, the wards, the curtain wall and the ducal gate, the Giovesse stair, the reed court ("the common") with three
lean-reed huts, and the Gaol under the yard hatch. Three people live there: the keykeeper Neetra-Lai (MN06), her
lodger Gratian Muro, and Meeka-Sul, who sells at Gideon's Castle Gate in the morning.

**Done.**
- Taken in from the kit, its doors and hatch exactly as built; the doors show "Guest Hut" and "Giovesse Gaol".
- Rooms dressed for their households; stock done (promises 0 open); the gaoler's chest is nobody's (a ruin's store).
- Castle Road from Gideon's Castle Gate is the way in (approaches.json, measured by reach); its bare edges dressed by hand.
- Seams by the edge verb, at 1 m: the common 27% bare, the huts 2/13/3%, the ducal gate 56% (its foot against the kit's stair seats).
- Ground: the settled kit ground (13 cells), our pieces reseated on it. The Gaol is lit as AbandonedPrison01, the Skyrim cell it copies.
- Talk: the three people and the shared answers, read by a reader, talk_check, echoes, gimmicks and lengths 0;
  scenes built, read-back 0, talkreach 0. Everyone is in the town faction (fact:town).
- GG01's two Restless Shades have spots in the Gaol (remand cell, records vault), on the mesh by reach; p04 built.

**Last checks (2026-12-20 17:20).** Draft check fast phase 0 problems, from 65: GRAS reeds swapped to the held
cattail (00GV_TreeCattail at 0.5); 10 clashing pieces removed; lamp posts at scale 1 accepted (at 1.86 they cut the
huts' eaves); the scree's back foot met by a land patch; the land graded up along the reed court's, 0BSBCM's and the
hut packing's walked edges only (48 bed, 96 shoulder, clear of the gate stair's foot); 4 ferns off the way road.
seams PASS, probe --all 0, lanecheck PASS. The draft check's build phase needs gideon's plan in the worktree.

**Decisions.**
- The kit's pieces stay where the kit built them. A finding about one is answered with a reason and a still, never by
  moving the piece.
- The ground stays as on main until South Watch's agent settles the shared ground.

**Room plans (place-interiors 1-5).** In ~/.argonia/state/giovesse-room-plans/: _whole.md (haunted ruin),
Outshut1-3.md and Gaol.md with study-read Design sections; layout files as relations (14, 15, 15, 31 things), every
base in the catalogue. No lacks: the catalogue holds shackles, bones, broken furniture, cobwebs (generic FX, not
Nordic), ImpBrazier01, a satchel and the Murkmire fish basket.

**Gaol furnishing (the placing tool's second room).** In the look session, uncommitted until the lead reads it:
12 things clear (vault, remand cell with the shackled skeleton, hall bench, sluice crate); stills in rounds/.
The rest waits on tool faults sent to af021cacfb6fa10fe: no floor on the lower faces, hung refused "wall not flat",
flat scatter crash, shackle axis, plan drawing clipped, op silently applying a non-session ops.json.

**Next.** Gaol round 2 on the tool's word; then Outshut1-3 from their layout files.
