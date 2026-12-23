# Every kind of interior the new world holds

Written by `python -m tools.places.interior_kinds --write` from the place records (story/data/db/place.jsonl
and place_services.jsonl) and the kits (newworld/places/kits.jsonl); never edited by hand. Each place's own
interior takes one kind by its record; each service a settlement offers is a building of its kind. The
family is the reference of the skill `place-interiors` that says how that kind is furnished; the source
rooms are the kinds of [the room census](room-census.md) to measure it from, with how many rooms we hold.
Use now is read from the record: lived-in, worked, abandoned, hostile, natural. Cut places are left out.

## Lived in: someone's home, from a hovel to a great house (`references/lived-in.md`)

| Kind | Places | Which (where few) | Cultures | Use now | Danger | Source rooms to measure |
|---|---|---|---|---|---|---|
| village or town houses | 40 |  | argonian 37, imperial 2, mixed 1 | lived-in 40 | D1 2, D2 21, D3 15, D4 2 | home (200) |
| lone dwelling | 21 |  | argonian 20, mixed 1 | lived-in 19, hostile 2 | D1 1, D2 4, D3 10, D4 5, D5 1 | home (200) |
| shelter or hearth-house | 15 |  | argonian 15 | worked 15 | D0 5, D1 2, D2 4, D3 2, D4 2 | inn or tavern (27); home (200) |
| great house or estate | 7 |  | argonian 4, mixed 1, imperial 1, dunmer 1 | lived-in 6, abandoned 1 | D2 4, D3 3 | ruler's hall or palace (23); home (200) |
| other building | 5 | Hollow Pass Station, The Boom Tower, The Snowline Stage, The Water Reckoning, Weighed Cart | argonian 3, imperial 1, mixed 1 | lived-in 5 | D1 2, D2 1, D3 2 | home (200) |
| mansion | 0 | named by the owner; no record yet |  |  |  | ruler's hall or palace (23); home (200) |

## Trade and service: a trade worked, goods sold, travellers served (`references/trade-and-service.md`)

| Kind | Places | Which (where few) | Cultures | Use now | Danger | Source rooms to measure |
|---|---|---|---|---|---|---|
| inn, tavern or lodging | 108 |  | argonian 94, mixed 9, imperial 4, dunmer 1 | worked 108 | D0 8, D1 17, D2 48, D3 24, D4 11 | inn or tavern (27) |
| shop or stall | 103 |  | argonian 86, mixed 10, imperial 5, khajiit 1, dunmer 1 | worked 103 | D0 8, D1 18, D2 47, D3 20, D4 10 | shop or trader (23) |
| smithy | 20 |  | argonian 14, mixed 4, imperial 1, dunmer 1 | worked 20 | D0 4, D1 6, D2 10 | smithy (8) |
| apothecary or healer | 19 |  | argonian 14, mixed 4, imperial 1 | worked 19 | D0 4, D1 6, D2 9 | apothecary or healer (7) |
| works building | 15 |  | argonian 13, imperial 1, mixed 1 | worked 12, natural 3 | D1 4, D2 4, D3 6, D4 1 | works (meadery, mill, fishery, camp) (25); smithy (8); stable or farm building (9) |
| hall of a tradehouse or vice den | 15 |  | argonian 11, mixed 2, imperial 1, khajiit 1 | worked 15 | D1 2, D2 12, D3 1 | inn or tavern (27); office or company house (11) |
| boatwright's or ship yard | 14 |  | argonian 9, mixed 4, imperial 1 | worked 14 | D0 4, D1 6, D2 4 | works (meadery, mill, fishery, camp) (25) |
| relay or office | 9 |  | argonian 5, imperial 2, mixed 2 | worked 9 | D0 2, D1 2, D2 3, D3 2 | office or company house (11) |
| sick house or quarantine | 7 |  | argonian 6, imperial 1 | worked 7 | D1 3, D2 4 | apothecary or healer (7); barracks or guard post (14) |
| warehouse or relay yard | 7 |  | argonian 6, imperial 1 | worked 7 | D1 2, D2 3, D3 2 | warehouse or store (16) |
| rootworm station | 5 | The Choked Mouth, The Estuary Mouth Station, The Helstrom Line-Head, The Open Mouth, Wintertide Stop | argonian 5 | lived-in 2, natural 2, hostile 1 | D2 2, D3 1, D4 2 | other (136) |
| bath house | 0 | named by the owner; no record yet |  |  |  | bath house (2) |

## Rule, law and faith: holding power, judging, guarding, worshipping, teaching (`references/rule-law-and-faith.md`)

| Kind | Places | Which (where few) | Cultures | Use now | Danger | Source rooms to measure |
|---|---|---|---|---|---|---|
| temple, shrine or rest house | 76 |  | argonian 64, imperial 5, mixed 5, dunmer 2 | worked 68, hostile 5, abandoned 3 | D0 5, D1 8, D2 28, D3 25, D4 10 | temple or shrine (13) |
| seat of rule or council hall | 39 |  | argonian 34, mixed 5 | worked 39 | D0 3, D1 7, D2 18, D3 7, D4 4 | ruler's hall or palace (23) |
| guild, learning or faction house | 27 |  | argonian 18, imperial 5, mixed 4 | worked 26, abandoned 1 | D0 4, D1 8, D2 9, D3 5, D4 1 | office or company house (11); tower or wizard's house (12) |
| watchtower, lighthouse or post | 9 |  | imperial 6, dunmer 1, argonian 1, mixed 1 | worked 7, hostile 2 | D1 1, D2 7, D3 1 | barracks or guard post (14); tower or wizard's house (12) |
| jail or holding pit | 7 |  | argonian 3, mixed 2, imperial 1, dunmer 1 | hostile 5, worked 2 | D2 2, D3 3, D4 2 | jail (9) |
| court or council hall | 5 | Archon, Blackrose, Gideon, Soulrest, Teeba-Enoo Court | mixed 2, argonian 2, imperial 1 | worked 4, lived-in 1 | D0 2, D1 3 | ruler's hall or palace (23); jail (9) |
| hist sanctum | 2 | Reaches-The-Low-Branch, The Teeth of Sithis | argonian 2 | hostile 1, worked 1 | D0 1, D3 1 | temple or shrine (13) |
| occupied fort or strong-house | 1 | Xanmeer Hold | argonian 1 | hostile 1 | D3 1 | fort interior (16); barracks or guard post (14) |
| castle | 0 | named by the owner; no record yet |  |  |  | ruler's hall or palace (23); fort interior (16) |

## Ships and wrecks: decks and holds afloat or sunk (`references/ships-and-wrecks.md`)

| Kind | Places | Which (where few) | Cultures | Use now | Danger | Source rooms to measure |
|---|---|---|---|---|---|---|
| ship or boat afloat | 62 |  | argonian 54, mixed 4, imperial 3, khajiit 1 | worked 62 | D0 4, D1 11, D2 30, D3 13, D4 4 | ship (12) |
| shipwreck | 13 |  | argonian 12, dunmer 1 | hostile 7, lived-in 4, abandoned 1, natural 1 | D1 1, D2 3, D3 9 | ship (12) |

## Ruins and delves: built by a people now gone or gone from here, met by time and new users (`references/ruins-and-delves.md`)

| Kind | Places | Which (where few) | Cultures | Use now | Danger | Source rooms to measure |
|---|---|---|---|---|---|---|
| Xanmeer | 34 |  | argonian 34 | hostile 23, lived-in 10, abandoned 1 | D2 3, D3 15, D4 12, D5 4 | tomb or barrow (8); temple or shrine (13) |
| sunken or ruined village | 27 |  | argonian 15, imperial 8, dunmer 3, mixed 1 | hostile 21, abandoned 3, lived-in 2, natural 1 | D2 9, D3 12, D4 6 | home (200); other (136) |
| tomb, ossuary or burial vault | 22 |  | argonian 17, imperial 3, mixed 1, lost-peoples 1 | worked 14, hostile 7, abandoned 1 | D1 2, D2 7, D3 11, D4 2 | tomb or barrow (8) |
| Ayleid or Nedic ruin | 13 |  | argonian 13 | hostile 13 | D3 4, D4 7, D5 2 | tomb or barrow (8) |
| plantation or estate ruin | 13 |  | argonian 10, imperial 2, mixed 1 | abandoned 6, hostile 5, lived-in 2 | D2 3, D3 9, D4 1 | ruler's hall or palace (23); home (200) |
| Imperial fort ruin | 12 |  | imperial 7, argonian 4, mixed 1 | hostile 12 | D2 4, D3 7, D4 1 | fort interior (16) |
| Kothringi or Lilmothiit ruin | 10 |  | lost-peoples 7, argonian 3 | hostile 9, lived-in 1 | D2 1, D3 6, D4 3 | tomb or barrow (8); home (200) |
| mine or workings | 9 |  | argonian 6, imperial 3 | hostile 6, worked 3 | D2 2, D3 6, D4 1 | mine (5) |
| sinkhole ruin | 2 | Basin Swallow, The Staking Village | argonian 2 | hostile 1, lived-in 1 | D3 1, D4 1 | tomb or barrow (8); cave (13) |

## Hostile lairs: made or taken by people who hide or prey (`references/hostile-lairs.md`)

| Kind | Places | Which (where few) | Cultures | Use now | Danger | Source rooms to measure |
|---|---|---|---|---|---|---|
| smugglers' or bandits' den | 18 |  | argonian 14, imperial 2, dunmer 1, mixed 1 | hostile 18 | D2 4, D3 10, D4 4 | cave (13); warehouse or store (16) |
| raiders' or cult camp | 4 | Cut-Rope, Nine Bells Guar Holding, The Cut Circle, Xul-Hakka | argonian 3, imperial 1 | hostile 4 | D2 1, D3 3 | cave (13) |
| pirates' nest | 1 | The Marque Cove | argonian 1 | hostile 1 | D3 1 | cave (13); ship (12) |

## Natural caverns: made by water, root, rock or beast, never by hands (`references/natural-caverns.md`)

| Kind | Places | Which (where few) | Cultures | Use now | Danger | Source rooms to measure |
|---|---|---|---|---|---|---|
| root cavern | 43 |  | argonian 41, imperial 2 | hostile 28, lived-in 15 | D2 6, D3 13, D4 21, D5 3 | cave (13) |
| beast lair | 38 |  | argonian 35, imperial 2, dunmer 1 | hostile 38 | D2 2, D3 10, D4 16, D5 10 | cave (13) |
| flooded cave or submerged way | 32 |  | argonian 31, imperial 1 | hostile 24, natural 8 | D2 2, D3 18, D4 10, D5 2 | cave (13) |
| burrow warren | 3 | Bare Lake, Seam-Chasers, The Quiet Excavation | argonian 2, mixed 1 | hostile 3 | D3 1, D4 2 | cave (13) |
| weird underground cavern | 0 | named by the owner; no record yet |  |  |  | cave (13) |

## The shells the kits will build

Every kit planned or building (#130, #131 items 11-15) and the zones it makes; each zone's rooms fall in the family of the kind it serves.

- Imperial frontier (the Gideon kit): zones: walled town, civic quarter, trades, harbour, castle and undercroft, watch tower and cellar, water district, Ayleid ruin below; 529 pieces, 61 interiors; to add: fort set (40), ruin set (about 90), drowned set (30)
- Argonian stilt and reed: zones: water-town, root-town, market raft, tribal post, fishing edge; about 224 pieces in 11 families; sets: Leviathan (20), Storm Mast (12), Lamp-Line (8), Chime-Keepers (16); interiors per house shell with the Argonian room kit
- Red-clay mound: zones: mound-top, terraced slope, kiln ground, flood edge; about 116 pieces in 9 families; clay interiors, 3 sizes x 2 plans
- Xanmeer stone: the owner's Tsonac kit as built (45 pieces, weathering, moss and plant layers, light rules); grows the Calendar (8), Broken (20), Silted (14) sets, the six root-overgrown pieces (nw-art A13), 3 house pieces and 6 inner pieces for 4 chambers; about 105 pieces
- Kothringi stone: zones: lower town, chime-tower climb, knights square, great ring and royal hall, round quays, cairn fields; about 164 pieces in 14 families; 7 interiors; the chime-locked door
- Lilmothiit den: zones: dome field, den mouths, warren, kit-warren; about 80 pieces in 8 families; the warren as its interior
- Root and Sap (the Root-Roads): zones: living road, dead road, root-knot, station; about 102 pieces in 8 families
- Drowned Xanmeer: zones: stair-down, flooded halls, air pockets, deep chambers; about 78 pieces in 8 families
- Kothringi Deep: zones: chime-galleries, cairn halls, bier halls, galleries round Ayleid halls; about 76 pieces in 8 families
- Imperial Workings: zones: drifts, vaults, breaks, seals; about 78 pieces in 7 families
- Wild Deep: zones: sinkhole, underground river, flooded cave with air pockets, mesa karst, sea caves, fire-veins; about 108 pieces in 9 families
- Spore Tree: zones: root floor, trunk halls, shelf stairs, cap; about 58 pieces in 7 families
- Woven reed: zones: great house, bridge and weir, field of stooks, screens; a bent-pole frame with a thatch skin in four curves (dome, hump, cone, tunnel), open screens and leaves, turf skin; the Shell set (white midden shell over a timber room); about 70 pieces; one inside for each curve
- Canopy and hung rooms: zones: deck in a crown, hung nests, trunk house, perches; trunks and boughs to stand things on, round and ring decks, ball and basket rooms with a door and a floor inside, rope bridges and ladders; the Roost set (giant stick nest, perch poles, hung tents) for the Sarpa; about 70 pieces
- Floating villages: zones: raft street, ring of rafts, rice beds, screens, ferry; raft bases in five sizes that lie still at the water level, reed and timber houses to stand on them, floating rice beds, moorings, cart-ferry house; the screen set (painted scale screens, hoop tents, book shelves) for the Agaceph; about 75 pieces
- Wreck timber: zones: hull as a house, stern as a house, ribs as a house, deck camp; upturned hulls in three sizes with doors, a stern front, rib frames with sailcloth and reed, masts, lamps and rails; whole ships and wrecks are the ship models we hold, cut and weathered; about 60 pieces
- Velothi stone: zones: keep, tomb circle, terraces, causeway hold; black stone walls, scalloped tops, stepped domes, buttresses, doors, stairs, each whole and in two states of collapse, with halls inside; about 110 pieces for twelve ruins of twelve shapes
- Ayleid white stone: zones: arch and colonnade, amphitheatre, sunken court, halls; white arches, columns whole and broken, curved seat tiers, light wells, joining the Ayleid pieces we hold; about 60 pieces
