# Trawl: working places (28 rows of place.jsonl)

Source: newworld/story/data/db/place.jsonl (kinds farm 9, estate 3, logging-camp 3, mine 10, quarry 2, homestead 1 = 28) with culture.jsonl. "Built of" is only said by the culture rows or the summary; where neither says, it is marked (cult) = taken from the culture's habit, or ? = not stated. "For the player" is read from the summary (no field holds it).
Cultures: rose = Lilmoth/Murkmire Coast (stilts, Archein planter-house shells, rice/ferries); pearl = Spray-Folk of Seafalls (cliff, surf, shoals); stone-grey = Stormhold (raised stone causeway farmsteads); crimson-red = Warden Marches/Thorn (Imperial stone forts, saltrice fields, timber); umber = Soulrest/Cape Percar (Imperial concession, mine-burning tribes, council timber and stone).

| id | name | kind | works/grows | built of | silhouette | for the player |
|---|---|---|---|---|---|---|
| estate-15-m110 | Dunhallow Plantation | estate | rice (tenant paddies) | stone shell of a Breton planter's house (summary) | big old house among paddies | rice estate near Lilmoth |
| estate-16-m108 | Silt-Orrel Estate | estate | rice and reed; hires out boats | Archein planter-house shell (summary) | planter's house, boats by the road | rice and boats, Lilmoth road |
| estate-23-m106 | Mereweather Estate | estate | rice, shipped by lighter | Archein planter-house shell (summary) | planter's house on the shore | rice, coast by Fort Reedmoth |
| farm-14-m112 | Ixa-Ruu Farm | farm | roots, fowl | ? (rose: stilts) | small stilt house, fowl | coastal family farm by Southwatch |
| farm-15-m111 | Seeku Farm | farm | reed-roots, marsh-guar | ? (rose) | house and guar pen | guar farm west of Lilmoth |
| farm-18-m110 | Wattle-Pool Farm | farm | fruit trees, fish pool | ? (rose) | house, fruit trees, pool | orchard and fishpond |
| farm-22-m104 | Tal-Neesh Farm | farm | rice for fort garrison | ? (rose) | house among paddies | rice for Fort Reedmoth |
| farm-28-m87 | Brineflat Farm | farm | salt and sedge | ? (pearl: shore, shoal) | low house on salt flats | salt farm behind Seafalls |
| farm-28-m89 | Saltmeadow Farm | farm | guar grazing, rice | ? (pearl) | house, guar on meadow | guar and rice, south of Brineflat |
| farm-6-m97 | Reedfall Farm | farm | rice, sold to Tei-Kur | ? (rose) | house by paddies on the bank | rice farm on Tei-Kur road |
| farm-m1-m64 | Vandrel Farm | farm | saltrice for Stormhold | raised stone (culture, "raised stone farmstead") | raised stone farmstead | Dunmer-descended family, saltrice |
| farm-m6-m64 | Urvyn Farm | farm | not said (saltrice by culture) | raised stone (summary) | raised stone farmstead | farmstead on the northern road |
| homestead-29-m88 | Tidewatch Homestead | homestead | nets and rope; watches for smugglers | ? (pearl) | lone house on the shore, nets | smuggler watch south of Brineflat |
| logging-camp-25-m63 | Cutbank Camp | logging-camp | jungle hardwood, rafted to Thorn | ? | huts on steep cut bank, log rafts | timber for Thorn field-holders |
| logging-camp-m19-m101 | Redtimber Camp | logging-camp | red mangrove logs | ? | stacked logs at a channel landing | council timber, Soulrest |
| logging-camp-m20-m107 | Redgum Camp | logging-camp | red gum logs | ? | camp in hills | council timber, Percar hills |
| mine-16-m69 | Xanuc Diggings | mine | stone (quarry and mine) | cut into mesa wall | galleries in mesa face | Stone-Sleepers; north gallery breaks into older tunnel |
| mine-20-m70 | Chalkmoth Pit | mine | chalk and limestone, burned to lime | cut pit; fort built to guard it | pit and lime-burning by a fort | the stone Fort Chalkmoth guards |
| mine-25-m68 | Kalaxo Cut | mine | cut stone blocks, carted to Thorn | cut into mesa east flank | cut in mesa flank | quarry in fact (kind says mine) |
| mine-28-m65 | Coldbrine Mine | mine | rock salt | low bluff working | low bluff, toll of fort | salt that cures Thorn's exports |
| mine-5-m64 | Tenmal Pits | mine | crystal | hill pits | pits in hills | Stormhold Crystals households |
| mine-m12-m107 | Old Goldseam | mine | gold (derelict) | Imperial concession, burned 3E 427 | burned ruin | derelict gold mine |
| mine-m17-m106 | Blackdrift | mine | gold, timber (burned) | timber-and-gold, burned | burned timber works | burned mine, Percar hills |
| mine-m17-m112 | Ninth Shaft | mine | not said | numbered Imperial mine | shaft head | Imperial mine on the cape |
| mine-m22-m103 | Ashfall Cut | mine | not said | burn-scarred open cut | scarred open cut | burnt cut near Naxan |
| quarry-m14-m107 | Stonecut Quarry | quarry | stone for the harbour | open quarry | open pit with road | working quarry, Percar road |
| quarry-m18-m109 | Redbank Quarry | quarry | red stone | open quarry | red bank | red-stone quarry on the cape |
| vicrium | Vicrium | mine | ochre and alum | clay-country galleries | galleries in clay | deep galleries below the miners |

## Per kind

- farm (9): commonest product rice/reed-root and guar (Rose, 5 of 9; saltrice for the two stone-grey ones); commonest form a small family house among paddies, raised stone in the Stormhold pair. Typical: Reedfall, Seeku, Vandrel.
- estate (3): all rice, all in a carried Archein/Breton planter's-house shell, Lilmoth coast. Typical: Dunhallow, Mereweather, Silt-Orrel.
- logging-camp (3): all timber (hardwood, red mangrove, red gum) rafted or stacked at a landing; Umber 2, Thorn 1. Typical: Redtimber, Redgum, Cutbank.
- mine (10): commonest product stone/mineral cut from hill or mesa (6 of 10: stone, chalk, salt, crystal, ochre); form a gallery or cut in a hillside. Typical: Coldbrine, Chalkmoth Pit, Tenmal Pits.
- quarry (2): open cut stone, Umber. Typical: Stonecut, Redbank.
- homestead (1): Tidewatch only (nets, rope, smuggler watch).

## Kinds holding two unlike sorts

- mine: (a) working stone/salt/chalk/crystal/ochre pits (Xanuc, Kalaxo, Chalkmoth, Coldbrine, Tenmal, Vicrium; Xanuc and Kalaxo are called quarries in their summaries); (b) burned Imperial gold/shaft ruins, derelict (Old Goldseam, Blackdrift, Ninth Shaft, Ashfall Cut).
- farm: (a) Rose/Pearl farms (rice, guar, fish, salt) versus (b) raised-stone Stormhold farmsteads (Vandrel, Urvyn); also Brineflat is a salt farm, unlike the rice farms.
- estate vs farm: both grow rice; the estate sits in a planter-house shell, the farm in a family house.
