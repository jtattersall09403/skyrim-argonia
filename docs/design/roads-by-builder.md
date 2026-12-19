# Roads by their builder (owner #131 items 37 to 39)

The owner's ruling (#131, 2026-12-19): Imperial roads and bridges are made with the Gideon kit's road and bridge
pieces, aged, mossy, slightly ruined and muddier where sensible, changing smoothly; Dunmer roads with the Dunmer road
and bridge pieces of our mods; every other main road with Skyrim's own road meshes in the marsh-mud skin, with King
of the Murkmire's boardwalks, the mud-hut jetties and plank bridges where a road crosses water or wet ground; small
trails stay painted. Everywhere, no trial.

## 1. Who built each road

`newworld/sources/roads/builders.jsonl`: one row per road of the database (381), with builder, class, ends, region,
reason and the lore line it rests on (or "ours" and why). The rules, in order:

| region | Imperial | Dunmer | other | the rest |
|---|---|---|---|---|
| Blackwood, Kotherra, Nha-Enasa | main roads; any road to Gideon, Fort Silvermoth, Slough Point, Giovesse, Olvani, Hixinoag (gideon.md:12; roads-and-routes-4e201.md:31) | | | native |
| Barsaebica, Valley of Storms | to Slough Point, Fort Rustmoth (settlement-register.md:221) | other main roads; to Stormhold, Ashgate Landing (stormhold.md:42) | to Causeway-Head Post: the old stone causeway (shadowfen.md:27) | native |
| Arnesian Jungle, Hatandros Bight | to a fort | to Thorn and its camps and mine (thorn.md:21) | | native |
| Cape Percar, Topal Bay, Banujha, Sea of Mists | main roads; to Soulrest and its quarries, Chasepoint, Acra-Tiin, Fort Shellmoth (soulrest.md:43) | | | native |
| Tulmek Washes | main roads; to Blackrose, its prison, Mir-Xal, the ferry (blackrose.md:14) | | | native |
| Althii Archipelago | main roads; to Lilmoth, forts, estates, farms (lilmoth.md:7) | | | native |
| Nushara Bayou | to a fort | to Archon (archon.md:6) | | native |
| Aphon, Skeith | | | Bramman's Brethren tracks (ours) | |
| elsewhere | to a fort or Blackrose Prison | | | native (middle-argonia.md:93) |

Class: the database's major road is a main road, its minor road a trail; a minor road an Imperial, Dunmer or other
builder made to a city, town, fort or prison is a main road. Counts: Imperial 71 main, 10 trail; Dunmer 11 main, 2
trail; other 3 main, 7 trail; native 1 main, 276 trail.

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

- **Native and other main roads**: Skyrim's Road* pieces by section 2's rules, their surface slot swapped to
  `Road01MarshMud02` and the skirt to the marsh dirt (alternate textures in `bases.json`, Tropical Skyrim's version
  where it has one).
- **Wet runs** (a vertex `on_water`, or ground the landcover calls marsh or shallows): King of the Murkmire walkways
  and docks, a plank (stockade) bridge for a gap the longest span covers with a footing on dry land at each end, the
  mud-hut jetties for a run of four or less.
- **Imperial**: the Gideon kit, through the gideon lane's route only (`newworld/sources/own/kit_statics.json`, meshes
  under `~/.argonia/derived`). The kit lays a ground road per route in 24 m chunks and stock Causeway and Viaduct
  pieces; it has no road wear control yet. Owed to the kit (asked of the gideon lane): a road wear key (moss, mud,
  loss) per chunk, set from the distance to the nearest living Imperial place and blended over neighbouring chunks.
  The roads the Gideon draft already lays are left to it.
- **Dunmer**: no held mod has a Dunmer ground road (searched: every installed mod's files and the vanilla archives);
  the held Dunmer pieces are docks and bridges (Journey to Baan Malur's Dagon Fel docks and Velothi bridge, the
  Hlaalu bridges and docks). Wet runs and bridges use them; the ground runs use Skyrim's pieces in a dry dirt skin
  (call 2).
- **Trails**: painted as now.

The paint under and beside a piece stays as `road-paint` lays it. Signposts, fences and verge plants stand clear of
the pieces (the stage's check). The stage's check measures every piece against the land's real triangles under its
footprint: no corner more than 0.6 m in the air, none of its surface under the land.

## 4. What goes stale

The new stage, then `navmesh` (it reads the new shards' collision), `esm`, `border`, `markers`, `readback`, `upload`.
No base stage, no flora placement, no paint. The plan `rebuild.sh` prints goes to the lead before any run.

## 5. Calls, with my leaning

1. The world navmesh treats every placed piece as something in the way. A ground piece stays under the climb and is
   left whole, but a deck or bridge would cut it. Leaning: the navmesh takes the decks' top faces as floor (a
   heightfield span of their own in ArgoniaNav, vertices kept on the deck), a change to the navmesh tool proved on
   the small world.
2. Dunmer ground roads: Skyrim's pieces in a dry dirt skin, Dunmer docks and bridges on the wet runs. Leaning: yes.
3. Imperial roads wait on the kit's wear key from the gideon lane; until it lands they are laid with Skyrim's pieces
   in the marsh-mud skin so no road is left bare. Leaning: lay them now, swap when the kit's pieces come.
