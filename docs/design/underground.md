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

## 1. What is under the province

How large a place is above the ground says nothing of how large it is below: a hut, a stump or a flag on a pole may stand
over the biggest hall of its region (owner, chat, 2026-12-24: "somewhere with a small above ground presence can still have
any size of underground presence as we desire, designed place by place"). What is under each minor place is written in
one spot, the field `under` of its [record](place-record.md), with
its size and what the player walks through. Counted there on 2026-12-24, for the 232 places that have it:

| Size | Rooms | Ways in | Places |
|---|---|---|---|
| sprawling | 9 or more, over several cells, with loops; 30 or more where it joins one of the systems of section 3 | two or more | 25 |
| large | 4 to 8, in one or two cells | one, with a short way out | 106 |
| small | 1 to 3 | one | 85 |
| none | open to the sky | | 16 |

The rooms are the yardstick for the builder and are Skyrim's own: a Nordic tomb or a bandit cave is large here, Bleak
Falls Barrow is sprawling.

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

## 3. The systems that join several places

Each is planned as one map before any room is built: its rooms drawn as a network with the loops marked, so that the
player can get lost but never stuck, and each way in leads to a different layer first.

| System | Region | Ways in, as the places' records have them | What holds it together |
|---|---|---|---|
| **The Undermarsh of the Seven Spires** | Benthic Yobesh | the Kings' Gate in Teku-Sul Spire, which the main quest opens; the narrow stair at the foot of Crocodile Light, which does not go round the Gate; the stair behind the dreughs' gallery in Stone Claws, which goes down to the dry ledges of Echo Deep and ends at a slab | a roofed stone way under the sea floor from spire to spire, and the Root's chamber at the bottom, "beside the trench of Echo Deep, behind a door the last king sealed" (`extrapolation/argonia-4e201-state.md`, OURS) |
| **The Chixathe Underways** | Chixathe Mesa | the dry river bed behind the pool of Sawbeak Cliff; the north gallery of Undercut Hill; the fungus hall of Vorannuhl; the passage as wide as a street beyond the hall of the gates at Ayiin | sinkholes, a river under the mesa and shelves of glow-caps, with a fire-vein of the Great Burn still alight |
| **The Orestheia Deep** | Murkwood | the great door in the royal hall of Orestheia, which opens to the knights' tune | a gallery hung with chimes winding down round an open shaft to three great caverns one below another, with most of the city in them; a black lake that has drowned the lowest streets; then the older elven halls and the kings' vault of the main quest, whose door opens one way to a long stair up to the hill |

## 4. The other sprawling places

What is below each is in its row. In a few words, so that no two are built alike:

| Place | What is below |
|---|---|
| Blackrose Prison | houses lying on their sides inside the walls, and drowned cells under them |
| Loriasel | the lamias' warm river caverns on one side of a shaft, an Ayleid citadel on the other |
| Gandranen | tunnels dug through layers of books, back in time, to a tomb that its dead builders never finished |
| Gemin | five levels with no light in them, found by sound |
| Boatbuilders' Slip | a stone dock as large as a cathedral with a red ship afloat in it |
| Bamboo Den | six round flooded halls, lit by the glowing mould on their walls |
| Coiled Mound | a coil that narrows at each turn, and a straight gallery hidden behind its last post |
| Ra'tal Den | a false den, and the true one behind it that the elves never found |
| Tenmal Pits | crystal halls, a clay floor over buried hollow stones behind the miners' wall, a throne of crystal |
| Ninth Shaft | a sunlit valley under the ground with fern woods and a small xanmeer |
| Thtithil-Gah | a lightless hatchery with a pale Hist root in its last hall |
| Wamasu-Uxith | three caverns of wamasu: a pool of lit eggs, a low hall of standing stones and a dome over deep water |
| Drowned Tree | a temple among a dead Hist's roots, with its old dead lying under set sap |
| Clay-Face Mere | flooded clay diggings under a giant face, with an older totem in the last of them |
| Tumbled Xanmeer | a pyramid that fell head first into a sinkhole, climbed down by its ceilings |
| White-Tooth Mound | an Ayleid hall silted to its pillar heads, and the same hall open beyond |
| Dralas Tomb | one long hall floored with ash from the north, with a street of tombs going down into mud |
| Ald Sethan | one vaulted hall under a river, from a tower on the bank to a tower in the stream |
| Vicrium | galleries that change colour as they go down, with knights standing in the blue |

## 5. What a delve is held to

How one is designed, its size in figures, its loops, its puzzles and traps by who built it, is [dungeon-design](dungeon-design.md). As records:

1. It has one thing below that the player has seen nowhere else, and the way down leads to it.
2. It is never what the place above led the player to expect.
3. Everything in it that moves, opens, falls or fights is something the game does by the words of
   [minor-place-promises](../research/skyrim/minor-place-promises.md).
4. Its builder may change as the player goes down: an elven hall under a Kothringi gallery, a cavern under a vault.
5. A place where people live in peace has its danger below, behind a door, or a hundred metres off, never beside the beds.

## 6. Changing one

Change the place's row, its record and what tells of it together, by the skill `place-research`
(`python3 -m tools.newworld.place_sheets`), and count the sizes again here.

## 7. Building them

A delve is designed by [dungeon-design](dungeon-design.md), its plan and room script written first, and built by `place-kit-rooms` from its kind's kit once that kit exists, and until then from the held Ayleid,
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
