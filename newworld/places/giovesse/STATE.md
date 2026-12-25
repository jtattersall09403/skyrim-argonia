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

**Last checks.** 2026-12-20: draft check 0 problems, seams PASS, probe --all 0, lanecheck PASS. The draft check's build
phase needs gideon's plan in the worktree. 2026-12-23: the checks named below only; the whole draft check was stopped
unfinished after 15 minutes.

**Decision.** The kit's pieces stay where the kit built them; a finding about one is answered with a reason and a still.

**Room plans (place-interiors 1-5).** In ~/.argonia/state/giovesse-room-plans/: _whole.md (haunted ruin),
Outshut1-3.md and Gaol.md with study-read Design sections; layout files as relations (14, 15, 15, 31 things), every
base in the catalogue. No lacks: the catalogue holds shackles, bones, broken furniture, cobwebs (generic FX, not
Nordic), ImpBrazier01, a satchel and the Murkmire fish basket.

**Read against what is built, 2026-12-23.** Nothing that places no thing is owed:
- People: 3, with beds, days, work spots, households and the town faction; identities, services, talk, personality
  and echoes checks 0.
- Quest people: Neetra-Lai is at her desk in Outshut2 every waking hour; both Restless Shades have spots in the Gaol.
- No trader and no stock list: the kit built no stall here, no quest needs one and the record promises none. Meeka-Sul
  sells at Gideon's Castle Gate in the morning.
- Stock rows flagged 0, promises PASS. LOD: every kit model placed here that has a LOD mesh is in lod_models.json;
  the five creeper and ivy models have none.

**Furnishing: 90 per cent.** The Gaol is dressed by its layout and stays sparse on purpose: its plan is a prison emptied
by scavengers centuries ago, so it is not held to the fullness of a guard room in use. The three outshuts are furnished to
their keepers (2026-12-25): food, water and work along the walls, herbs hung to dry from the roof on cords, the built
benches and shelves filled. Every station is reached on foot, every container has its stock row, nothing made to hang
stands loose (`placing hangs giovesse` 0). Left out: the frost mirriam beside the elves ear (a kit view's eye is there).
Beyond 90:
1. Seats, idle markers and three point sounds in the outshuts.
2. The stair, the ward and the ducal gate dressed; the seams looked at again.
3. Small life: a day insect or bird spawner within 20.5 m of the arrival and of the road's threshold (-235308,3278),
   and along 15 of 96 walk points; set by hand or laid by the world's next ecology patch. No calm animals.
4. The gate leaf of Tavia's cell (p08): the kit designs it and ships no mesh.
5. The refresh with every built check, then the walk of the fewest new shapes.