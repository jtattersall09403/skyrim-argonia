# Karsh-Naal Camp (tribal-camp-m2-m68): state

**What it is.** A camp of tribeless Naga in the Valley of Storms, held for the Unbound, who pay the Naga to guard the
sap their crews draw. Its record's disposition is **hostile** ("a camp whose own people attack"). MN04 (The Sap Camp)
is set here: Sesk is caged at the west edge, and the key is on Jeeta-Sakka at the longhouse fire. Its source is
Ree-An-Wo (King of the Murkmire), carried whole; the longhouse and its cellar come from Dushnikh Yal. It has no
native law.

**Owner.** Notes n1 and n2 answered 2026-11-29; no autosave of his for this place (checked 2026-11-30).
**Decisions (2026-11-30, the change for issue #108):**
- The guards' question is case (a): a hostile-held camp. MN04's three guards (hostile, enabled from the start) belong
  among the camp's people. `spacing` reads `place_danger.disposition_id` and does not judge a hostile-held place's
  quest hostiles or what they guard. `draft.plan.hostiles` says person by person who each of the eight is.
- On a hut camp's indoors rule, four residents work at their spots by the fire camp 8 to 12 and Druuz and Nakhoo 12 to 16; otherwise they keep to the
  longhouse (Hesseth in the cellar with the pay). That puts 67% of their day indoors. Sileeth and Vuxalt spend the
  late evening at the fire camp, the other four at home. No law chest.
- The promises p13 and p19 point at the reworded MN03 and MN04 lines.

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

**Pass 2026-12-02 (#118).** Cage LOOK017PLACE: ground levelled at 133 (land patch), cage held `free` at 248
(MetalCage01's origin is 115 over its floor; the `above` seat had buried the floor 60 to 120); thing.mn04.cage and
Sesk raised with it (quest.edit). Fire LOOK008PLACE and its light LOOK009PLACE: ground levelled at 228, both lowered
45 (the logs stood 14 to 45 over it). Rocks: six had underside rims out of the ground and were sunk until every rim is
in it (north edge Y4RB.., creek-side LOOK021, GW05, 6AXF, 3FRC, XC80); looked at from the water and the north at
eye height: no underside shows. arrival.json: south edge, facing the fire. Banners: none (no authored banner for
the Unbound; a gap in our banner set).
**Pass 2026-12-03 (#118).** Vuxalt and Hesseth work 8 to 12 at the fire's warm-hands marker (DNHP..); Sileeth's
skulls (three deer skulls) at the bone shrine's foot and the trophy pole's. Life 0 faults. Cellar sacks accepted
(parity, 4); point sounds by use; approaches.json (light: the longhouse, the camp's own south path).
**Last verdicts (lvl-refresh4 2026-12-03, level with the rebuilt world).** 19/19. Druuz's boat LOOK007 moved 4.2 m
north along the bank off the cell line y 126976 (its deck's mesh could not be joined across it). Nothing open.

**Walk 1 pass (2026-12-04).** Ledger F001-F006 answered: F004 not a fault (the cage's hinged front panel is its
door, on the ground); F001-F003, F005, F006 cured (notes in walk-faults.jsonl). Tools fixed: hostile rows built as
Skyrim's bandits; a hostile place's rooms unowned; names never from a template; look --stand ignores trees. Record:
combat-foes 5; the pay chest no one's. Hand work: trophy pole a head on a pike, shrine an Argonian totem, fire a
stone-ringed campfire, north rock slab removed, moss cliff sunk, banks by the cage rounded, a burner at the
longhouse door, stair fern removed, draft bare run. Next: the re-walk retakes (faults retakes).
