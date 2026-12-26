# Thorn: state
**Bar (the owner, 25 Dec):** the built place (outside, inside, dressing, furnishing) at 90; everything else at 100 with no known gap; main's findings at none; the ledger settled. Worked to by this lane without returning short of it.

**What it is.** The saltrice city, built whole by the city kit: outside at kit 4939d1f4 (export 59e752d5), 87 rooms at kit
90025c62 (export 7271143a). Water 0. Fort Thornmoth is a kit and a place of its own; the ground cells 46,41 46,42 47,42 and
47,43 are the fort's.

**Done.** The outside with water in its four basins; every street door paired with its room; the ground up to the walls, its
banks at 0 cliffs and 0 crests; the toll road painted up to the world's road; 155 people with homes, days and beds, all dressed
apart; the watch of 38; quest 7's boatman and bench; the one Hist with its sap pool; the Owing by the south paddies; the goods
and small things of 33 streets, courts and quays; 87 rooms furnished, the furnisher's batches 1 to 7 on the closing shells.

**One model of the kit is cut here.** `ARGThoDress_m2_m2a.nif`: jars stood on the ritual pool's water. The kit's own source
is cured (b8f0bc56), but its export is not made again: a new `kit_intake data` from 59e752d5 brings the jars back.

**Checks, 25 Dec.** Whole draft check 17:44Z: 69 problems; 65 cured since, each by its own rule (saltrice, beds, the way, the
tavern's seats, sixteen things on edge, three door arrivals, the palace's lights, the let room's bed). Four are left for the
furnisher: Canal13_1, HideStore, SaintRoris and SaintRorisReturn1 show nothing of their owners.

**Next.** Cure the built check of 23:01Z in parts (rooms' walks joined with `kit walk --join`, two islands of stilt houses, beds, feet of
the paddies), then the streets.

**Streets are dressed here, not by the kit's cloud session** (decided 25 Dec, 23:20Z): the 58 spaces' lists are written
(`outdoors.json`, branch thorn-streets) and are being placed; the session's dressing would need its build, an export and an intake first, and two
dressings would lie on each other. So a later kit export of the outside is taken without its street dressing.

**Decisions.** `design.md`. The kit's 35 street lights are its own, so `kit_lights --outside --write` is not run here.
Beds stand where the kit poses them, moved only to clear a wall, a stair or a walk. The room Hloris Dravel lets is the floor over her own (Canal11_1); the Gallery House is the
home for sale, its beds free on purpose. No stew pot stands away from a fire. Seven guards stand their posts at all hours, with no bed.

**Tool fault, for a tool lane.** The studio and `look` load a neighbour's land heights (`neighbour_land`) but none of its paint, so where Thorn's ground meets the fort's (196608,167936) the picture has a hard line the game file has not.

**Kit exports waiting (21:55Z), taken after the landing:** rooms `aa85b62e` (kit e8addbaf, 2 new house lists, 105 models; the fort's four rooms are the fort export's), outside `77324882` (kit 2d736e6e, 197 models only, no pose changed; it ends the cut of ARGThoDress_m2_m2a).
