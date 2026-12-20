# Castle Giovesse: state

**What it is.** A ruined Imperial castle on a marsh hill south of Gideon, built whole by the owner's city kit: the
keep, the wards, the curtain wall and the ducal gate, the Giovesse stair, the reed court ("the common") with three
lean-reed huts, and the Gaol under the yard hatch. Three people live there: the keykeeper Neetra-Lai (MN06), her
lodger Gratian Muro, and Meeka-Sul, who sells at Gideon's Castle Gate in the morning.

**Done.**
- Taken in from the kit, its doors and hatch exactly as built; the doors show "Guest Hut" and "Giovesse Gaol".
- Rooms dressed for their households; stock done (promises 0 open); the gaoler's chest is nobody's (a ruin's store).
- Castle Road from Gideon's Castle Gate is the way in (approaches.json, measured by reach); its bare edges dressed by hand.
- Seams: 888 of 1,469 m bare before, 103 m (7%) after, at 2 m reach. Densify with the `look edge` verb when it lands.
- Talk: the three people and the shared answers, read by a reader, talk_check, echoes, gimmicks and lengths 0;
  scenes built, read-back 0, talkreach 0. Everyone is in the town faction (fact:town).
- GG01's two Restless Shades have spots in the Gaol (remand cell, records vault), on the mesh by reach; p04 built.

**Last checks (refresh giov-refresh2, then fixes).**
- Answered by looking: streets (the common way runs onto the reed court, 5 kit ruin pieces over the road paint),
  footing (8 kit ivies on the walls, stills), parity (the gaol hatch); the stale doors entry removed.
- stock: the boss-chest rule fixed in the tool with a test; the basket's gold cut to 5.
- people: Meeka-Sul's morning stop is on Gideon's ground. This plugin has no Gideon walking mesh. On Gideon's own
  lane build it is on the mesh, 25.1 m from Castle Road's start (reach). It passes once Gideon is built beside it.

**Decisions.**
- The kit's pieces stay where the kit built them. A finding about one is answered with a reason and a still, never by
  moving the piece.
- The ground stays as on main until South Watch's agent settles the shared ground.

**Next.** p08 (the Gaol's inner gate leaves), the ground settlement, densifying the seams with the edge verb, and the
GG01 ghost trial in the game.
