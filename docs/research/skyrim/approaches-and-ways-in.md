# How Bethesda designs the way into a settlement (decision 0034)

Studied 2 December 2026 for the owner's words on #118: the ways into Helstrom "really didn't feel intentionally
designed ... nothing like the quality of Bethesda's. Do more study on that ... really properly think it through like
you're a designer." This is the evidence for [town-approaches](../../design/town-approaches.md) (the rules and the
method) and for [Helstrom's design](../../design/places/helstrom-approaches.md).

## Method

- **Skyrim from its own records.** `python -m tools.places approach-study extract` reads Skyrim.esm, Update.esm and the
  three DLC masters (no mod) with the project's extractor: for each settlement the location's cells, then every cell
  within 370 m of them (placed references in 3D, the land's heights and texture layers), and a walled city's own
  worldspace round its gate. `approach-study measure` then reads, per settlement: the threshold (a walled city's door
  into its worldspace; a town's first building fronting each road walking in), each road leaving it (traced as the
  cheapest walk over the land from the threshold, painted road cheap and solid things shut, out to 400 m), what flanks
  each road within 25 m by kind and by distance band, the landmark (the highest roof of a real building within 300 m)
  and whether it is in sight at eye height (1.7 m) from 300, 150, 60, 20 m out and at the threshold, through the real
  meshes of every piece and the canopy (`tools/places/sightfield.py`, built from each piece's triangles, never its
  box), the fast-travel map marker's distance and facing, the carriage, the guards within 40 m, and inside a walled
  city the first lamp, door, banner and sign ahead of the arrival and the lamps within 60 m. Outputs:
  `out/places/approach-study/<settlement>.json`.
- **Morrowind** is not held on this machine as data (no Morrowind.esm); it is cited from what is published.
- **Published sources** were read where they could be fetched (listed at the end with what each gave); several
  well-known talks and pages could not be fetched and are not cited.
- **No one walked in game** (owner's ruling): the eye-height strips (`look strip`) stand in for the walk.

## Measurements

### The walled cities (threshold: the gate, the door into the city's worldspace)

| City | Fast-travel arrival to gate | Carriage to gate | Guards within 40 m of the gate | Landmark (highest roof of the city's own kit within 300 m) | Landmark in sight at 300 / 150 / 60 / 20 m / gate, per road | Inside: first lamp, door, sign or banner ahead | Lamps within 60 m inside (median spacing) |
|---|---|---|---|---|---|---|---|
| Whiterun | 49 m (stables marker), facing the gate within 17 degrees | 75 m | 0 (they stand on the road and the bridge, 150 to 400 m out) | a castle tower over the wall | both roads: yes / no / no / no / no; first seen 383 and 386 m out | brazier 14 m, door 14 m, lamp 15 m | 12 (3.5 m) |
| Riften | 24 m (stables marker) | 14 m | 2 | the Temple of Mara | one road: seen at 150 m only; the others never at eye height | lamp 1 m, door 18 m, banner 55 m | 26 (2.0 m) |
| Solitude | 165 m (stables marker, below the arch), facing the gate within 15 degrees | 124 m | 0 | (the road climbs on the arch's own deck, which the tracer does not walk: no road traced) | - | door 18 m, lamp 19 m, banner 52 m | 14 |
| Markarth | (nearest marker is Salvius farm's) | 60 m | 0 | a Dwemer tower | 300 / 60 m yes on one road, 60 m on the other; never at the gate | lamp 1 m, door 10 m, brazier 18 m, sign 19 m | 26 (4.1 m) |
| Windhelm | (nearest marker is Brandy-Mug farm's) | 148 m (over the bridge) | 0 | the Palace of the Kings | 60 and 20 m yes; first seen 240 m out | brazier 12 m, lamp 20 m, door 24 m | 61 (2.0 m) |

What the table says, plainly: the arrival is outside, on the road, 24 to 165 m short of the gate; a carriage stands
14 to 148 m out; the landmark is given far out (240 to 386 m) and then taken away under the walls, so that no city
shows its landmark at its own gate; and the first view inside is lit at once (a lamp or brazier within 1 to 19 m)
with doors within 10 to 24 m.

### The towns and villages (threshold: where the first building fronts each road, walking in)

| Town | Roads traced | Landmark first seen walking in | Guards within 40 m of the map marker | Map marker |
|---|---|---|---|---|
| Riverwood | 2 | 218 m on one road | 0 | on the main road in the middle of the town |
| Falkreath | 2 | not measured (no building tall enough under the rule) | 0 | the same |
| Morthal | 3 | 91 and 132 m on two roads | 0 | the same |
| Dawnstar | 2 | not measured | 19 (the barracks by the marker) | the same |
| Ivarstead | 1 | never at eye height | 8 | the same |
| Rorikstead | 1 | not measured | 4 | the same |
| Raven Rock | 1 | not measured | 6 | the same |
| Skaal Village, Tel Mithryn | 0 (paths of snow and of mushroom roots, not painted roads) | - | 0 | the same |

A town's marker stands on its main road at its middle, so fast travel lands a traveller in the street, not at an
edge. Its landmark is nearer and lower than a city's: seen 90 to 220 m out where it is seen at all.

### Limits of these numbers

- The road tracer follows the land's road paint and steps round solid things; where a road runs on a mesh (Solitude's
  arch, Windhelm's bridge, Morthal's boardwalks) or through stilted houses it is less sure, and those roads' flank
  counts are left out of the reasoning. Walking the settlements' own navmesh would be exact; that is the next
  improvement to the study tool, not done here.
- The eye-height strips of Bethesda's settlements could not be made faithfully in our studio: Tamriel holds each
  walled city's distant shells (the terrain and wall models the game shows only from far off), which our scene draws
  close to and which fill the lens; and where the traced road crosses a stilted house the stand falls inside it. The
  strip tool works on our places (Helstrom's below); for Bethesda's, the record measurements above stand in.
- Guards' talk is in localized strings the tools never read (decision 0003), so what guards say is cited from
  knowledge of the game, not measured.
- Sound and music at the threshold were not measured.

### Helstrom today, by the same tools

The South Gate's strip as it stands (stills at 150, 60 and 20 m out, the threshold and the first view inside):
`out/places/approach-strips/helstrom-south-gate-today.png`, made with `look helstrom strip <road 266's last 300 m>`.
It shows a forest road with nothing of the city until two Xanmeer banners and two totems stand either side of open
ground at the threshold, and nothing beyond them reads as a street: the owner's walk in one sheet.

## What Bethesda is doing, read as a designer

**The approach is a sequence of withheld and given views.** At Whiterun the city is seen from far out on the plain,
Dragonsreach and the Skyforge high over the walls; then the road bends up the hill, past the farms and the stables,
under the walls, and the city drops out of sight behind its own wall and the barbican until the gate. The design
gives the goal early (so the walker knows where they are going and why the walk matters), takes it away (so the walk
has tension and the outskirts get the walker's attention), and gives it back at the threshold (the reward). Riften
does the same at smaller scale: its wall and towers are seen across the lake and the fields, then lost behind the
stables and the farm while the road runs alongside the wall to the gate. Totten describes the same thing at the
Parthenon: seen from a corner, entered only after circling it, "more theatrical than a head-on approach".

**The outskirts tell you what the town is before you reach it.** Every city's last 150 to 300 m is lined with work:
Whiterun's farms and stables, Riften's stables and fish hatchery, Markarth's stables and the Salvius farm under the
cliffs, Windhelm's stables across the bridge, Solitude's farm and stables below the arch, Morthal's fields and mill
along the water. The first building fronts the road. The threshold then confirms what the outskirts promised.

**The fast-travel arrival is outside the gate, with the gate in view.** Skyrim lands a traveller at the stables
(Whiterun 49 m, Riften 24 m, Solitude 165 m from the gate; the carriages stand 14 to 148 m out), never inside the city and
never at an edge with nothing to see. The first frame is the city's face and the first act is to walk to its gate:
fast travel still gives the player the threshold experience. A town's map marker stands on its main road in the
middle of the town.

**The threshold is a pause.** A gate in a wall (Whiterun, Riften, Markarth, Windhelm, Solitude), a bridge
(Windhelm's long bridge, Morthal's bridge over the river, Riverwood's bridge over the White River), a pair of posts or
a fence's end (Rorikstead, Ivarstead's bridge): each narrows the way, carries banners and a light, and has someone at
it. The guards' lines at the gate are the first speech a visitor hears, and they tell the visitor what the city is
(Whiterun's guards on the dragon, Riften's on the "visitor's tax").

**The first view inside is composed.** Inside every walled city's gate a lamp or brazier stands within 1 to 19 m,
the first doors within 10 to 24 m, a banner or a sign within 19 to 55 m, and 12 to 61 lamps within 60 m. The street
runs on toward something worth walking to: Whiterun's market and the stair to the Gildergreen, Riften's canal bridge
and market, Markarth's stair up toward the keep, Solitude's avenue under the arch to the Blue Palace.

**Level is used for districts and for reveal.** Whiterun's three tiers (Plains, Wind, Cloud) put the most important
place highest and make each climb a reveal; Markarth is built up its cliff so the keep and the Dwemer works stand over
the walker; Riften's canal puts a second, lower city under the first. A visitor reads importance from height.

**Where the cities differ, the differences serve each city's idea.** Whiterun is open, on a hill on a plain, seen
from everywhere: a crossroads city. Riften is closed, wet and inward, its wall and gate taxed: a city of thieves.
Markarth is carved into rock, its gate a cleft: a city of stone and old power. Windhelm is reached over a long bridge
above the river: old, cold and defended. Solitude is approached under its own arch from the docks and the stables
below, then the avenue: a capital showing its wealth. The approach is the city's idea told as a walk.

**Marsh and water towns.** Morthal has no wall: its edge is the marsh and the river, its ways in are the roads that
cross its bridges and its boardwalks, and its threshold is the bridge; the Jarl's longhouse and the mill are its
landmarks. Riften's docks are a second way in by water with their own life (fishers, the warehouse, the lake). Raven
Rock is entered past its wall from the docks where the ship from Windhelm lands: the landing is the gate. Kampong
Ayer in Brunei is first seen "standing in midstream" on a river bend; its ways in are covered water-taxi landings and
walkways on stilts; its landmark, the mosque, "overlooks Kampong Ayer from across the river". In Venice the palaces
face the water and are "best seen from the canal", each with its own water gate. Iban longhouses face the river, and
the way in is a notched-log ladder up from the bank onto the open porch.

## What the tropical, overgrown, watery setting changes

- **Short sightlines under canopy.** A plain's 380 m view does not exist under cypress and mangrove. The landmark
  must be tall enough to stand over the canopy (Helstrom's Hist at 46 m against 30 to 70 m cypresses) or be seen
  down a cleared line; reveals happen in clearings and across water, where the canopy opens.
- **Water is the wall and the road.** The edge of a marsh city is its channels; its gates are where a road crosses
  water (a causeway, a bridge's landing) and where boats land. A water way in is designed like a road's: a route up
  the channel, a landing with a threshold, a street from it.
- **Stilts and platforms.** Raised walks and decks are streets; their stairs and ladders up from the water are
  thresholds.
- **No stone walls.** A wall's work (to narrow the way and make a gate) is done by water, a short run of stockade
  ending in the wet, an arch, carved posts, and banners; the guard is still there.
- **Light matters more.** Under canopy and in rain, a lit street and lit thresholds are how a way reads at all, by
  day as well as night.

## The rules Bethesda evidently works to

Each rule with its evidence above; the rules and their checks are in [town-approaches](../../design/town-approaches.md):
every way in designed; arrive outside the threshold facing it; the landmark seen far out, hidden, then revealed;
the road a made thing to the threshold; outskirts that announce the town; the threshold a pause with a guard; the
first view inside composed; light marks the way; services say what they are from the street; water is a road.

## Sources read

- Joel Burgess, "Skyrim's Modular Approach to Level Design", Game Developer:
  https://gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design ("Think of your kits as the
  architectural identity of the space"; art must not break planned sightlines). It says nothing of towns or
  landmarks.
- Christopher Totten, excerpts from An Architectural Approach to Level Design:
  https://gamedeveloper.com/design/excerpts-from-an-architectural-approach-to-level-design ("Much of how we will
  communicate with the player is through arrivals in space"; the Parthenon seen from a corner) and
  https://gamedeveloper.com/design/designing-better-levels-through-human-survival-instincts (prospect and refuge, and
  "the alternations of Prospects and Refuges" as a route's rhythm).
- Kevin Lynch, The Image of the City, by its summary: https://en.wikipedia.org/wiki/The_Image_of_the_City (paths,
  edges, districts, nodes, landmarks).
- Gordon Cullen, Townscape, serial vision: the abstract at https://oars.uos.ac.uk/4769/ only (a place experienced as
  a moving sequence, designed from the walker's viewpoint).
- Kampong Ayer: https://archive.aramcoworld.com/issue/199503/the.water.village.of.brunei.htm and
  https://en.wikipedia.org/wiki/Kampong_Ayer.
- Not fetched, so not cited for any claim: Burgess's GDC 2013 slides, UESP's design excerpts on Skyrim's cities,
  Nate Purkeypile's writing, Totten's chapter 4, Cullen's text, sources on Bajau and Kerala jetties.
