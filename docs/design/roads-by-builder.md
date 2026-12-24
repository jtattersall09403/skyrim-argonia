# Roads by their builder (owner #131 items 37 to 39)

The owner's ruling (#131, 2026-12-19): Imperial roads and bridges are made with the Gideon kit's road and bridge
pieces, aged, mossy, slightly ruined and muddier where sensible, changing smoothly; Dunmer roads with the Dunmer road
and bridge pieces of our mods; every other main road with Skyrim's own road meshes in the marsh-mud skin, with King
of the Murkmire's boardwalks, the mud-hut jetties and plank bridges where a road crosses water or wet ground; small
trails stay painted. Everywhere, no trial.

## 1. Who built each road

`newworld/sources/roads/builders.jsonl`: one row per road of the database (387), with builder, class, ends, region,
reason and the lore line it rests on (or "ours" and why). The rules, in order:

| region | Imperial | Dunmer | other | the rest |
|---|---|---|---|---|
| Blackwood, Kotherra, Nha-Enasa | main roads; any road to Gideon, Fort Silvermoth, Slough Point, Giovesse, Olvani, Hixinoag (gideon.md:12; roads-and-routes-4e201.md:31) | | | native |
| Barsaebica, Valley of Storms | to Slough Point, Fort Rustmoth (settlement-register.md:221) | other main roads; to Stormhold, Ashgate Landing (stormhold.md:42) | to the Smallest Gate: the old stone causeway (shadowfen.md:27) | native |
| Arnesian Jungle, Hatandros Bight | to a fort | to Thorn and its camps and mine (thorn.md:21) | | native |
| Cape Percar, Topal Bay, Banujha, Sea of Mists | main roads; to Soulrest and its quarries, Chasepoint, Acra-Tiin, Fort Shellmoth (soulrest.md:43) | | | native |
| Tulmek Washes | main roads; to Blackrose, its prison, Mir-Xal, the ferry (blackrose.md:14) | | | native |
| Althii Archipelago | main roads; to Lilmoth, forts, estates, farms (lilmoth.md:7) | | | native |
| Nushara Bayou | to a fort | to Archon (archon.md:6) | | native |
| Aphon, Skeith | | | Bramman's Brethren tracks (ours) | |
| elsewhere | to a fort or Blackrose Prison | | | native (middle-argonia.md:93) |

Class: the database's major road is a main road, its minor road a trail; a minor road an Imperial, Dunmer or other
builder made to a city, town, fort or prison is a main road. Counts: Imperial 73 main, 10 trail; Dunmer 11 main, 2
trail, 2 place; other 3 main, 7 trail; native 3 main, 276 trail. Class `place`: a road between two places laid whole
on their own ground by their builds (the toll road from Fort Thornmoth to Thorn), where the road stages lay nothing.
`ends.jsonl` beside it stops a world road where a kit place's own road takes over (roads 346 and 335 at Thorn).

## 2. How the pieces are laid (measured: docs/research/skyrim/roads.md sections 2, 10, 12)

- Straights centre to centre at the piece length (gap median +0.17 m, 42% overlap), turning 5.4 degrees a piece,
  wobbling 0.9 m sideways; scale 0.90 to 1.10.
- Each piece pitched to the land's slope along its own axis, its surface 0.3 to 0.36 m over the land at its centre;
  the ramp pieces on slopes over 4 degrees (Ramp01 4 to 10, Ramp02 8 to 20), pitch less their built-in angle.
- A corner is several curves in a row: RoadCurve90R01 and RoadCurveLong45R01 each turn about 40 degrees; a left turn
  is the same piece turned round.
- A junction is Road3way01 with its origin on the through road where the branch leaves, the branch's next piece 0 to
  1.5 m past its arm's end.
- 7 to 17 chunks and 4 to 10 body pieces per 100 m; chunk centres 0.5 to 2.2 m off the centre line, any heading.
- No road piece has distant LOD in Skyrim (6,095 references, no flag, no LOD model): the far view is the paint.
- King of the Murkmire's docks: 3.66 m squares one module apart, equal deck height, piles in the mesh; walkways 4.6
  m wide, deck 0.91 m over the origin, 0.2 m gaps; stairs 5.9 m up over 10 m to the land. Mud-hut docks overlap
  0.5 m, at most 4 in a run.

## 3. How each kind enters the build

One new patch stage, `road-pieces` (`tools/newworld/roadpieces.py`), after `signposts` and before `navmesh`, writes
`out/newworld/plugin/refs/roads/` (shards and `bases.json`), read by the world file's writer as every producer is.
Pieces carry no form id of their own (the counted range, as signs and mist). It reads the road vertices, the
builders file, the patched land, the water and wetness, the places' footprints and the signposts and fences.

- **Native, other and Dunmer main roads, levelled by the kit**: each route's level line is the kit's own
  `roadway.settle` run whole on the route (`tools/newworld/roadpieces_kit.py` in the kit's venv, through
  `roadpieces.kit_level`), with our own stock put into `roadway.STOCK` first, every fact measured from the meshes'
  real triangles (`roadpieces.stock`): the dock module's pitch (0.9 of its 3.66 m, so bays lap), its deck top, its
  legs' foot and the piling under them. Settle's grade limit is the kit's own, 8%, held station to station on the
  finished line. A crossing is scheduled across the body's whole width (nine samples across 6.9 m): where any is
  under the water or the land falls more than 1 m under the centre, the road crosses. Each deck stands at its lower
  bank's land plus the lift; each landing moves out to the bank's lip (where the land reaches the deck less the lift)
  and one bay further, so the end module lies on the bank, and the span takes the bays. A route the kit refuses is
  listed, never forced.
- **The pieces on the settled line**: Skyrim's Road* bodies (marsh-mud skin; Dragonborn's ash skin for Dunmer; a skin's skirt is always the ground its stones are set in, as the
  records pair them, since the model cuts its stone surface stone by stone with no blend: ash stones on volcanic ash)
  centre to centre on the settled line, lifted by any sag over a crest, the run's length shared out among them within
  Skyrim's own laps and gaps (docs/research/skyrim/roads.md A2); a body is laid only where its whole rim,
  skirt included, has land under it: beside a landing it moves onto the bank up to one bay; a body no length fits is
  listed in `owed`. Edge chunks in slots along each side, each wholly inside its run, a slot the land cannot take listed in `unmet`.
- **Crossings**: a plank (stockade) bridge where one spans the chord with a footing on each bank; otherwise a dock
  module a bay at the deck level, and under each leg whose foot stands over the bed a piling (MurkmirePlatformPillar02,
  8.4 m, never scaled) lapping the leg 0.15 m and sunk into the bed's triangles, never ending in water; Dunmer
  crossings take the Dagon Fel docks and, over a long gap, the Velothi bulwark bridge.
- **The land under them** (`roadkit.route_asks`, the generated ground-patch layer): under the carriageway the land is
  cut to the level less 0.2 m; beside a road of held pieces it comes up 0.05 m past the skirt's rim, cut to the
  highest level within a ground vertex, so no rim stands over the land; no vertex under the water is raised, so a
  crossing's water line never moves. Every patch is a row of the layer, listed per route.
- **Imperial**: the Gideon kit's own roadway (its `lanes`/`roadway` generator and export), run in a local copy of the
  kit's clone apart from the gideon lane's, with a road site made by our script from `builders.jsonl` and the road
  vertices on the patched land, one route at a time, resumable; the made statics enter by the gideon lane's route
  (`python -m tools.places.kit_intake statics <ProjectDraft> --namespace roads`, `newworld/sources/own/kit_statics/<namespace>.json`).
  Wear (loss of edges and setts) is the kit's own `Loss` stamps, made per piece from a seed and graded by the distance
  to the nearest living Imperial place, smoothed over neighbouring pieces; moss and mud are the kit's oldstone, worn
  and silt materials, graded the same way. Bridges are the kit's Causeway, Viaduct and Abutment. The roads the Gideon
  draft already lays (Castle Road, Giovesse way, East Bridge and East Road, South Road, Watch Track, six outbound
  ways) are left to it. Laid by a `road-kit` stage of its own.
- **Dunmer**: no held mod and nothing on Nexus has a Dunmer ground road (searched: every installed mod's files, the
  vanilla and Dragonborn archives, about 40 Nexus searches). Raven Rock's own road is Skyrim's road pieces in
  Dragonborn's ash skin (`DLC2Road01Ash01`), so Dunmer main roads are Skyrim's pieces in that skin, with Dragonborn's
  own ash chunks; wet runs are Journey to Baan Malur's Dagon Fel docks in their ash finish, and a long gap the Velothi
  bulwark bridge.
- **Trails**: painted as now.

The paint under and beside a piece stays as `road-paint` lays it. Signposts, fences and verge plants stand clear of
the pieces (the stage's check). The stage's check measures every piece against the land's real triangles under its
footprint: no corner more than 0.6 m in the air, none of its surface under the land.

## 4. What goes stale

- A change of a route's settle input (its line, the land, our STOCK rows, `roadpieces_kit.py`): that route's level
  line (`newworld/sources/roads/levels/p<id>.json`), then `ground-patch` only in the cells that route's patches touch
  (asks keyed per route by its level line and the code of `route_asks`), then `road-pieces` for that route.
- A change of the kit's `settle` or `spans` code: only the routes whose builds run it (the road-kit shim key per
  route: an edit inside settle redoes 0 of the 61 kit routes, one inside the spans hook 11).
- After `road-pieces`: `road-paint` (quadrants by laid chunks), `navmesh` (road cells), `esm`, `border`, `markers`,
  `readback`, `upload`. No base stage, no flora placement.

## 5. Calls, as ruled by the lead (2026-12-19)

1. Decks are navmesh floor, as Skyrim's are (measured: docs/research/world/nw-02-walk5-navmesh.md, Decks).
2. Dunmer ground roads: Skyrim's pieces in Dragonborn's ash skin (no Dunmer ground road piece exists).
3. Imperial roads: the kit's own roadway, never a stand-in; proved on one short route end to end before the rest.

## 6. As built

See the roads ledger (`~/.argonia/state/roads-131.md`) for each route's crossings, steepest grade, hanging rim points
(0 is the check) and owed and unmet spots.
