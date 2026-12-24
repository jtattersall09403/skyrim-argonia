# Underground Argonia: the delves

Owner, #131 (2026-12-19): "i was envisioning that our province would have a lot of underground delve type dungeons,
of various kinds, some big and sprawling and labyrinthine with a mix of tunnels and caverns and weird unique
underground flora and architecture. Kind of Indiana Jones or Far Cry or Tomb Raider style or whatever, delving and
exploring and discovering these lost underground places. There is some beyond skyrim concept art around this I think,
and kothringi ruins stuff. we may need to do some reauthoring of place records for this."

A **delve** is a dungeon in the game's sense: an underground place of rooms, tunnels and caverns that the player goes
into, explores and comes back out of with something found. Every delve is an interior cell or a chain of them behind a
door, hatch or cave mouth in the world. Nothing of a delve is laid under the outdoor ground, so the owner's rule that
nothing of a place stands far under the ground holds.

The kits named here are described in full in [kits-audit](kits-audit.md). The strange sights they carry come from
[wonders](wonders.md). The Kothringi delves rest on [the Kothringi dossier](../../story/lore/topics/kothringi.md).
Lore is cited by its file under `story/lore/`; **OURS** marks our own extrapolation.

## 1. What we have now, measured

From the 260 place rows (`newworld/story/data/db/place.jsonl`) and the rooms of each place's best-ranked source
(`place_source.jsonl` joined to `newworld/sources/source_match/source_place.jsonl`, field `interiors`), measured
2026-12-19:

| Kind | Places | Rooms (interior cells) in each place's source |
|---|---|---|
| Velothi ruin | 12 | 0, 0, then 1 each, and one of 8 (Kharraluhl) |
| Imperial ruin | 12 | 0 to 2 |
| Mine | 10 | 1 or 2 |
| Kothringi ruin | 9 | 0, 0, 0, 1, 2, 2, 3, 8, 8 (the eights are Meliton and Aithros) |
| Lilmothiit ruin | 9 | 0 to 3 |
| Fort and keep | 11 | 0 to 6 |
| Ayleid ruin | 7 | 0 to 2 |
| Sunken ruin (the drowned xanmeer spires) | 7 | 0, 0, 0, 0, 1, 1, 3 (Teku-Sul) |
| Cave | 5 | 1 each |
| Shipwreck | 11 | 0 to 2 |
| The lethal places reauthored as dungeons on #128 ([d5-places](d5-places.md)), not counted above | 12 | 0 or 1 |

So **93 places are of a dungeon kind**, and most of their records speak of something below: a tomb, a crypt, a cellar,
a flooded lower tier. But the sources give little to build them from. Only **four** have a source with eight or more
rooms (Kharraluhl, Meliton, Aithros and Meris-Keth). **None** is big and sprawling. Most would be one cell: a cave
mouth and a room. Nothing is a maze, nothing has several ways in, and nothing underground has plants or building that
are our own.

He asks for the opposite: many delves, of different kinds, some huge, each with its own plants and its own building.
Sources cannot give that, because no mod we hold has a Kothringi, xanmeer or Argonian dungeon
(`docs/research/new-art/interiors-by-kind.md`). Kits can.

## 2. The five kinds of delve

Each kind has its own kit, plants, creatures, light and sound, so a player can tell from one screenshot which kind
they are in.

| Kind | What it is, and its lore | First sight inside | Plants and creatures | Kit |
|---|---|---|---|---|
| **The Root-Roads** | Tunnels along the roots of the Hist. Rootworms are "translucent eight-foot worms that swallow travellers whole and carry them at speed through tunnels formed by the roots of Hist trees" (`regions/middle-argonia.md`, canon); "All Hist are connected at the root" (`topics/hist-and-sap.md`, canon) | a round tube of living root, ribbed like a throat; down its floor runs a stream of old sap that glows amber, with dead torchbugs caught in it | sap-moss; root-fingers that curl away from torchlight (OURS); voriplasms, which move "across a pool as if it were a pool" (`topics/ecology-encounters-loot.md`); rootworms passing behind the walls, heard and felt | Root and Sap (kit 7) |
| **Drowned xanmeers** | The lower tiers of the old Argonian pyramids. Canon names "a picturesque underwater xanmeer" and one dug out "room by room" from the silt (`regions/murkmire.md`); our dossier gives xanmeers "drowned lower tiers" (`topics/kothringi.md`) | a stepped stone hall going down into still black water; the carved heads on the walls are lit from below by green light through the flooded doorways | slime curtains; pale reeds growing up out of the water toward the light shafts; egg-niches; slaughterfish, giant leeches, the Ghost People | Drowned Xanmeer (kit 8) |
| **The Kothringi Deep** | The galleries the Kothringi cut round the Ayleid halls they built on. Zuuk stands "on top of an Ayleid ruin" (`topics/kothringi.md`, canon); "some Fenlords continue to dwell in the depths of Barsaebic ruins" (`topics/lost-peoples.md`, canon) | a round gallery whose inner wall is the pale outer wall of an Ayleid hall; blue light leaks through its cracks; a hundred tin chimes hang still in the dark until the player's own draught moves them | silver lichen; cairns of glass beads; moonstone figures; the silver-skinned flu-dead, a musician's ghost, the knights' wraiths | Kothringi Deep (kit 9), on the Ayleid pieces we hold |
| **Imperial workings** | The Empire's mines, cisterns, cells and fort cellars, left since 4E 48. The Rose held "vampires and undead in its lower levels" (`topics/prisons.md`, canon) | square timbered drifts and brick vaults; roots have punched through the ceiling, and water runs down the steps | pale fungus on rotten props; rust bloom; skeevers, mine crawlers, the drowned workers | Imperial Workings (kit 10), with the Gideon kit's cellars |
| **The Wild Deep** | Natural caverns with no builder: sinkholes, rivers under the ground, flooded caves with air pockets, the chimneys and shelves of the Chixathe mesa, the coast's sea-trench caves. The Great Burn's fire "spreads through an underground network from Stormhold to Soulrest and Gideon", and "vents of burning swamp gas began erupting from the earth below" (`topics/fauna-hazards.md`, `topics/history-timeline.md`, canon) | a sinkhole's shaft of light falls onto a lake under the ground; the far wall is a cliff of hanging roots with a waterfall pouring out of it | glow-cap shelves, hanging root curtains, blind white fish, cave orchids in the light shafts, coral in the sea caves, burning gas vents in the old fire-veins; crocodiles, dreugh, wamasu, whose "eggs emit lightning while the embryo grows" (`topics/fauna-hazards.md`) | Wild Deep (kit 11) |

The Ayleid halls (two held building-kit mods) and the Velothi halls (the Dunmer sets we hold) stay as they are. They
are not new kinds, but they are the lowest layer of several delves below: an Ayleid hall under the Kothringi Deep, a
Velothi vault under the Wild Deep of the mesa. So in a big delve the builder changes as the player goes down.

## 3. How many, and how big

**Forty delves**, sized by their rooms as Skyrim sizes its dungeons (an interior cell is one room or a run of rooms and
tunnels):

| Size | Rooms | Ways in | How many | Skyrim's like |
|---|---|---|---|---|
| Sprawling | 30 or more, over several cells, with loops | three or more | 4 | Blackreach with the ruins that lead down to it |
| Big | 9 to 20, in two or three cells | two | 8 | Bleak Falls Barrow, Ustengrav |
| Middle | 4 to 8, in one or two cells | one, with a short way out | 20 | a Nordic tomb or a bandit cave |
| Small | 1 to 3 | one | 8 | a den, a cellar, a shrine |

Half the surface ruins get a below; the other half stay open-air ruins, so that a way down is a find.

## 4. The four sprawling delves

Each is planned as one map before any room is built: its rooms drawn as a network with the loops marked, so the
player can get lost but never stuck, and each way in leads to a different layer first.

| Delve | Region | Ways in | Layers, top to bottom | What is found |
|---|---|---|---|---|
| **The Orestheia Deep** | Murkwood | the great door in the royal hall, which opens only to the knights' tune; a collapsed well in the lower town; a flooded culvert from the river at Gaxu-Reet | the Kothringi chime-galleries and cairn halls; the knights' bier hall; the half-flooded undercroft; the Ayleid halls of the older city; the kings' vault | the kings' vault of the main quest (as the record has it); the last royal instruments of the Kothringi; a chime-gallery that, played in the right order, opens a loop back to the surface |
| **The Undermarsh of the Seven Spires** | Benthic Yobesh | Teku-Sul Spire's carried West Xanmeer room; the top chambers of Haxtil-Meht and Thul-Kesh Spires; an air-pocket cave reached by swimming down from the open sea | the spires' upper chambers; the drowned tiers; a roofed stone causeway under the sea floor from spire to spire; the Root's chamber at the bottom, beside the trench of Echo Deep | the Root, which "lies under Teku-Sul Spire on the sea floor beside the trench of Echo Deep, behind a door the last king sealed" (`extrapolation/argonia-4e201-state.md`, OURS), with the Eye of Argonia's chamber (nw-art A9, A14, as planned); star-tables cut in the floors, like the stone calendar of Xinchei-Konu (`regions/murkmire.md`); air pockets where Argonians of the xanmeer age built their last rooms (OURS) |
| **The Root-Road of Murkwood** | Murkwood | Tseli-Oon's dead rootworm tunnel; the gorgon's grotto under Hokal-Ush; the drowned hatchery under Gaxu-Reet | the dead tunnel; a living run of the Root-Road where the walls still pulse; the root-knot where three Hist roots braid round a cavern of hardened sap; the Ghost People's hatchery | the dead root's amber (the record's named unique); at the root-knot, a Hist's memory seen as a sap vision, since "licking sap lets the Hist communicate in visions" (`topics/hist-and-sap.md`, canon); the stolen clutches |
| **The Chixathe Underways** | Chixathe Mesa | Vorannuhl's deep halls; the foot of the Sahlpesh chimney; the lowest drift of Xanuc Diggings | the diggers' drift, broken into a natural cavern; the mesa's karst of sinkholes, a river under the mesa and shelves of glow-caps; a fire-vein of the Great Burn still alight; the Velothi vault sunk into the rock; the Sarpa nest chimney rising to the light | the seal-stone (MN13, MN16, as the records have it); the diggers' lost crew; the Sarpa's stolen Stone-Sleeper eggs |

## 5. The other thirty-six

Gaxu-Reet and Hokal-Ush are not listed again: their belows are ways into the Root-Road of Murkwood.


| Delve | Region | Size | Kind | What is found |
|---|---|---|---|---|
| Kharraluhl | Arnesian Jungle | big | Velothi, then Wild Deep | the household's vault; a river cave under it |
| Meliton | Blackwood | big | Kothringi Deep | a cairn hall of glass beads; a moonstone statue whole |
| Aithros | Blackwood | big | Kothringi Deep over Ayleid | the Kothringi rope "woven with metal strands" (`topics/kothringi.md`) still strung across a chasm |
| Gandranen | Barsaebica | big | Ayleid, then Kothringi galleries | a Fenlord's undead servants still at work in its depths |
| Blackrose Prison | Tulmek Washes | big | Imperial workings | the flooded lower cells; a tunnel dug by hand toward the lake |
| Echo Deep | Benthic Yobesh | big | Wild Deep (a sea trench) | air pockets down a sea trench; the source of the divers' voices, a dreugh hive in a cave of coral |
| Meris-Keth | Banujha Basin | big | Root-Road, dying | the root-hollow under the grey Hist, as the record has it |
| Kaochalit | Chixathe Mesa | big | Velothi | the hall under the well (Sisei-Xul 13) |
| The Unbroken Spire, the Drowned Tree, the Chained Spire and the Leaning Nest | Benthic Yobesh | middle each | Drowned xanmeer | each spire goes one tier deeper than the last; a star-table in each |
| Eurydike | Kotherra Mangroves | middle | Kothringi Deep | the knight-captain's tomb (MN09) |
| Kyrenos | Banujha Basin | middle | Kothringi Deep | the crypt below the stage, as the record has it |
| Dorianth, Calyphe | Nha Enasa, Kotherra Mangroves | middle each | Kothringi Deep | a cairn hall at Dorianth; a shrine of Dibella below ground at Calyphe |
| Vesh-Aneel | Murkwood | middle | Root-Road (a barrow) | the old Argonian dead in root-wrapped niches |
| Hutan-Ketu | Murkwood | middle | Wild Deep | the flooded pen-cave, its water charged with lightning |
| Salt-Tooth Mound | Murkwood | middle | Wild Deep | brine caves with captives' pens |
| Mud-Croak Mere | Murkwood | middle | Wild Deep | the spawning grotto |
| The Paymaster's Door | Murkwood | middle | Imperial workings | the paymaster's strongroom |
| The Broken Trestle, Ninth Shaft | Cape Percar | middle each | Imperial workings, then Wild Deep | the Ninth Shaft broke into a natural cavern and was sealed; the seal is open |
| Chalkmoth Pit | Chixathe Mesa | middle | Imperial workings | the lime kiln's flue, cut down into old xanmeer stone |
| Fort Thornmoth, Rainbreaker Keep | Arnesian Jungle, Skeith Isle | middle each | Imperial workings | the forts' cisterns and powder rooms |
| Nenria | Valley of Storms | middle | Ayleid | the welkynd well |
| Tailhollow | Tulmek Washes | middle | Lilmothiit warren | the kit-warren's hidden rooms |
| Ra'tal Den | Banujha Basin | small | Lilmothiit warren | the kit-charm, as the record has it |
| Kelp-Mouth Cave | Aphon Isle | small | Wild Deep (a sea cave) | a smugglers' air pocket |
| Gideon South Watch | Kotherra Mangroves | small | Imperial workings (the Gideon kit's cellar) | the smugglers' strongroom (MN06) |
| Wrackmoth, the Black Ribs | Cape Percar, Althii Archipelago | small each | Imperial workings | a drowned cellar |
| Anvadas, Mazurath | Okuwun-Rahei | small each | Velothi | a family tomb |
| the Kite Hollow | Tulmek Washes | small | Lilmothiit warren | a den of kits' toys |

The counts: 4 sprawling, 8 big, 20 middle, 8 small; forty in all, across 16 of the 24 regions. Murkwood holds the
most because it is the deep marsh of the lethal band (#128). Every other region with ruins has at least one.

## 6. The records to reauthor

By the skill `place-research`, each record's look, present and dangers say what is below, how it is reached and what
is found; the kit that builds it is in the place's design ([province-silhouettes](province-silhouettes.md)):

- **Reauthored with this plan**: Echo Deep, the Broken Trestle, Ninth Shaft, Teku-Sul Spire, Thul-Kesh Spire, Xanuc
  Diggings, Meliton, Aithros, Gandranen.
- **Already fit** (their belows were written on #128 or for the main quest): Orestheia, Tseli-Oon, Gaxu-Reet,
  Hokal-Ush, Vesh-Aneel, Hutan-Ketu, the Paymaster's Door, Salt-Tooth Mound, Mud-Croak Mere, Meris-Keth, Ra'tal Den, Kaochalit,
  Vorannuhl, Sahlpesh Cave, Kyrenos, Eurydike.
- **Reauthored when their region is drafted** (a small or middle below that the drafter fits to the source): the rest
  of section 5.

## 7. Building them

A delve is built by `place-kit-rooms` from its kind's kit once that kit exists, and until then from the held Ayleid,
Velothi and cave pieces as today. The kits come in the order of [kits-audit](kits-audit.md): Root and Sap and Drowned
Xanmeer first (they carry the main quest's Undermarsh and most of the lethal places), then the Kothringi Deep with
Orestheia, then the Wild Deep, then Imperial Workings.

## 8. Sources looked at

- Beyond Skyrim's Argonia project page, [beyondskyrim.org/project/argonia](https://beyondskyrim.org/project/argonia),
  read 2026-12-19. Its text: the Nisswo Dynasty "left overgrown temples and palaces", the Nedic tribes "broken towers
  and fortresses", and the Barsaebic Ayleids "servants still working for dead masters". Its pictures, described and
  not copied: a sunken hall of teal stone with a throne among blue crystals and roots across a cracked floor; a cave
  lit by one shaft of light with red plants in the dark; round crenellated stone towers in the jungle; a white Ayleid
  arch with a blue light among yellow trees; carved head-posts at a village gate; a great Hist with roots like
  fingers; a waterfall pool with a silver frog. The sunken hall and the lit cave are closest to what is asked here.
- UESP's Beyond Skyrim concept art index
  ([en.uesp.net/wiki/Beyond_Skyrim:Concept_Art](https://en.uesp.net/wiki/Beyond_Skyrim:Concept_Art), section "Argonia:
  The Roots of the World") refuses automated reading. Its gallery belongs to the same project.
- No concept art of a Kothringi dungeon was found. ESO's Murkmire concept art
  ([UESP, Online:Concept_Art/Murkmire](https://en.uesp.net/wiki/Online:Concept_Art/Murkmire)) has Kothringi armour,
  not buildings.
