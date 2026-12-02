# Karsh-Naal Camp (tribal-camp-m2-m68): state

**What it is.** A camp of tribeless Naga in the Valley of Storms, held for the Unbound, who pay the Naga to guard the
sap their crews draw. Its record's disposition is **hostile** ("a camp whose own people attack"). MN04 (The Sap Camp)
is set here: Sesk is caged at the west edge, and the key is on Jeeta-Sakka at the longhouse fire. Its source is
Ree-An-Wo (King of the Murkmire), carried whole; the longhouse and its cellar come from Dushnikh Yal. It has no
native law.

**Owner.** Notes n1 (the ruin top's hollow corner) and n2 (a hollow-backed cliff rock by the river) were answered on
2026-11-29. Nothing is held in his browsers and he has no autosave for this place (checked 2026-11-30).

**Decisions (2026-11-30, the change for issue #108):**
- The guards' question is case (a): a hostile-held camp. MN04's three guards (hostile, enabled from the start) belong
  among the camp's people. `spacing` reads `place_danger.disposition_id` and does not judge a hostile-held place's
  quest hostiles or what they guard. `draft.plan.hostiles` says person by person who each of the eight is.
- On a hut camp's indoors rule, four residents work at their spots by the fire camp 8 to 12 and Druuz and Nakhoo 12 to 16; otherwise they keep to the
  longhouse (Hesseth in the cellar with the pay). That puts 67% of their day indoors. Sileeth and Vuxalt spend the
  late evening at the fire camp, the other four at home. No law chest.
- The promises p13 and p19 now point at today's reworded MN03 and MN04 lines. The stale overlap entry (the sleeping
  mat on the rug) is deleted.

**For the quest lane (not this place's files):**
- Jeeta-Sakka is the place's own person, cast as MN04's hostile Jeeta-Sakka.
- The guards are built VeryAggressive and share no faction with the camp's people.

**Last check (2026-11-30).**
- Build and check on origin/main 74d943b8a: 17 of 17 green, with 5 accepted overlaps. The built check is current. Jeeta-Sakka now stands beside the longhouse fire at (-43570, 127760), not on its centre.
- `spacing`: 0 failing.
- `draft people` (fixed stage): 6 kept as hand-set; indoors at 13:00 67% (measure 64%), at 21:00 67% (measure 65%).
- `handover`: clean.

**Signs and banners (2026-12-01, #108 item 37).** The carried sources hang none (Ree-An-Wo 0, Dushnikh Yal 0,
measured by `signs-count`). Decided: one piece, a Naga bone chime (Mud Mother Grove's, scale 0.5) hung on one tie
under the longhouse door's timber arch (`SIGNDOORCHIMECHIME`, `SIGNDOORCHIMETIE`), bones at the threshold of the
Orc-built house that holds the pay. Not hung, and why: the band is tribeless (no tribe's colours; the clawed hide
banner is the Veesa-Teeleel's); the Unbound are secret and have no banner (Sesk names them only once freed); nothing
is sold to strangers (hostile camp), so no trade mark; bunting, tapestries and feathered baskets belong to a
settled tribe or a festival. Bone already marks the camp at every scale (trophy pole, totem, shrine).
Captures: `out/places/signs/tribal-camp-m2-m68/`. Tool fixed: world-file copies of foreign bases resolve in the
draft bundle and draft check (the two Cipactli totems were stand-ins).

**Pass 2026-12-02 (#118).** Cage LOOK017PLACE: ground levelled at 133 (land patch), cage held `free` at 248
(MetalCage01's origin is 115 over its floor; the `above` seat had buried the floor 60 to 120); thing.mn04.cage and
Sesk raised with it (quest.edit). Fire LOOK008PLACE and its light LOOK009PLACE: ground levelled at 228, both lowered
45 (the logs stood 14 to 45 over it). Rocks: six had underside rims out of the ground and were sunk until every rim is
in it (north edge Y4RB.. 141-201 over; creek-side LOOK021 138; GW05, 6AXF, 3FRC, XC80 37-87); a fern on XC80
lowered with it. Why the n2 fix did not hold: it added LOOK021/022 judged from above, and LOOK021's own rim stood
138 out. Looked at from the water and the north at eye height: no underside shows. ground-check PASS. seat 3 moved
(LOOK001 steps to the new ground). arrival.json: south edge, facing the fire. Banners: none (no authored banner for
the Unbound; a gap in our banner set). Parity: 4 cellar sacks at Dushnikh Yal's own scales (0.44-0.71) to accept
once the check lands; the seat-free findings are the check's origin rule (tool lane).
**Next.** Build and check after the integration lands (lead's ruling); draft check --no-build PASS.
