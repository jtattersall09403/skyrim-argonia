# Gideon: the design

Gideon is built whole by the owner's city kit (place-kit-intake). The kit set every building, its door and its room,
and what each building is for (its `interiors.json` and each room's reserved spots). This design keeps every one of
those uses and says, for each of the 61 rooms, who lives and works there, when it is open and what a player finds.

## What Gideon is to a player

Gideon is the one city of Black Marsh that still keeps written law. A player comes in by the Coach Gate from the
Blackwood Road or up the Causeway from the rootworm's red-clay stop in the Hist garden, and finds an Imperial town of
brick and ochre plaster where Lukiul Argonians and Nibenese families trade with anyone. It is the easiest city in
Argonia for a foreigner: the baths cook for foreign stomachs, the general store sells Leyawiin's goods, the temple of
Dibella blesses anyone, and the courthouse hears any stranger who brings a paper.

## Quarters

The quarters follow where the kit put each building (measured from the door positions):

- **Civic hill** (12 m above the streets): the Governor's Mansion where the council sits, the courthouse and the Hall
  of Records. The seat of power stands at the top of the town.
- **Coach Gate and the east curtain**: the gate to the East Bridge and the Blackwood Road, with the carters, the toll
  house, the Castle Bank and its clerks, the custody house and the watch's lodging. The guard and the coach stop stand
  inside the main way in.
- **North streets by the Castle Gate**: the herbalist, the weaver and the dyer, the herb sorters, the copyist and the
  ink maker, and the Giovesse eel and herb sellers inside the gate.
- **Temple, baths and harbour** (the west): the Temple of Dibella and its two cloisters, the Blackwood Baths, the
  general store, the Topal Bay Company house, the laundry and the quay trades (rope, eel, fish).
- **Arena and south plaza**: the arena with the smith's forge beside it and the Ruction Ring under it, the arcade's
  baker and eating house, the spice broker and the spice mill, the pilgrims' trades, the Spice market by the white
  Twyllbek ruins, and the garden ward that holds the deed to the Hist garden.
- **Quay and moored boats**: the Soulrest coaster (its cabin and hold), the salt lighter and a Tide-Born twin canoe.
- **Water district** across the harbour: nine Saxhleel reed lodges on piles, joined by rope walks, with a shared
  cookhouse.

## Functions where a walker needs them

- **Ways in**: the Coach Gate (east) has the carter, the toll clerk's table and the watch lodging just inside; the
  Causeway Gate (south) faces the Hist garden and the rootworm stop; the Castle Gate (north) has the Giovesse sellers
  and the toll house; the Market and Water Gates (west) open on the quay, the boatman and the customs table.
- **Services**: the inn (Blackwood Baths) and the general store stand on Blackwood Way in the west; the smith by the
  arena; the herbalist in the north streets; spells at the temple and the Company house; the fence under the arena;
  the Speech trainer is the merchant councillor Cassius Nerva at the Governor's Mansion by day.
- **The market**: the kit built three stalls with counters, in the arena's yards: the west yard's is the smith's and
  draper's bays, the south yard's is Ovinius Calo's (relic dealer, main quest 6, the glass Eye on its counter) and the
  east yard's is Vibius Tsaxi's (hunting produce). The Spice market's pitches are empty envelopes the kit left for
  a separate stall (its guide, site.md: "Pitches stay as envelopes ... for a separate stall, cart or attendant"), so
  only the traders with no built stall stand there: the herb stall (Oleen-Ta) and the pottery stall (Ri'shana). The fish court
  has its two fish stalls (Smokes-the-Eel, Tavius Sharp-Tooth); the Castle Gate court its eel and herb sellers
  (Neetra-Ussa, Tsalla-Mei); the temple entry its offering seller (Dips-the-Wick); the Pilgrim court its herb seller
  (Neeta Kur). The west vomitory's food stand is the baker Pullus Deeh's after noon.

## Who runs it

The civic council runs Gideon and shows it fully (`runner.json`): its Speaker, steward, judge and clerks work on the
civic hill, its toll clerks at the gates, and its watch (a captain and twenty-one guards, two of them the jail's warders) answers to it. The council denies the
Xeech-Leel's claim and carries no banner of theirs; the city's own heron and reed devices, set by the kit, are its
marks. The Topal Bay Company has its own hall on the harbour (its master, its factor, its mage and a sworn guard). The Ruction Ring
is a presence under the arena and runs nothing above ground.

## The people

74 people, 22 of them guards: 62 sleep, each in a bed of their own, and eleven guards and the innkeeper are never off theirs (a city is
filled to its built beds and spots; the race shares are approximate targets). No bed was added. The table counts the 55
who came first, before the guards and the services were filled. The kit built 56 bed places outside the cells: one bed in each
tenement and workshop, a family bed or a pair of bunks in each curtain house, a mat in each reed lodge, the inn's host
and guest beds, the warders' bunks and the priestess's cell. The inn's guest bed is rented; the two cell beds hold
nobody. The mansion, the courthouse, the records, the smithy, the Ruction Ring and the boats have no bed, so the people
who work there sleep in the nearest kit bed: the Speaker in the ink maker's house (20 m from the mansion), the judge in
the packer's house, the smith in the lamp repairer's house by the smithy, Ovinius Calo in the letter writer's rooms
off the south plaza, Drusus Faleria in the pilgrims' wash room near the Ring, the guard-captain in the garrison bunk,
the Company's mage and sworn guard in the rope splicer's and net knotter's houses by the Company house. The kit's
stations in those rooms stay as the old trade's things.

| quarter | rooms | kit bed places | live there | work there |
|---|---|---|---|---|
| Civic hill | 3 | 0 | 0 | 4 |
| Coach Gate and the east curtain | 10 | 14 | 14 | 12 |
| North streets by the Castle Gate | 11 | 13 | 13 | 10 |
| Temple, baths and harbour | 12 | 10 | 9 | 11 |
| Arena and south plaza | 12 | 10 | 10 | 9 |
| Quay and moored boats | 4 | 0 | 0 | 0 |
| Water district | 9 | 9 | 9 | 9 |
| all | 61 | 56 | 55 | 55 |

### Who runs what here

- **The civic council** governs: the Speaker Aurelia Hul-Keeth, the judge Hortensia Vel, the broker Cassius Nerva
  (who teaches Speech), the toll clerks, the harbour officer and the watch (a captain and twenty-one guards, two of them the jail's warders). The kit's council fronds hang at the mansion, the courthouse and every gate.
- **The Topal Bay Company** has its headquarters in the kit's Company house on the harbour (its sail sign, its cog
  cloth, its mage counter, strongroom and guard post): Opilia Cassena, its master; Nuxal-Tei, its factor, who signs the
  player on; Earanwe, its mage; Hamid al-Tarik, its sworn guard; the general store's Titus Faenius and the smith Gaxeel
  Ironhand work for it. Its sellswords for the Brethren's assault are the quest's to enable.
- **The Ruction Ring** runs nothing above ground: its fixer Drusus Faleria and its novice fighter Who-Strikes.
- **The Xeech-Leel**: none here; the council refuses their wardens inside the walls (the record's `the_state`).
- **The Toh-Reel-Ka**: no handler; Heem-Tolu at the rootworm stop sends word up the line to Helstrom's runners
  without asking why (the record's `the_state`).
- **The Temple of Dibella**: the priestess Calvia Ennodius, who sells the Courage and Calm the twelfth main quest
  needs, and the bard Ysolde Marrec; its north vesting room is the Chainbreakers' room for people the Brethren have
  not yet carried out.

### What the kit built a service for, and who works it

| kit thing (what the kit built) | service | who works it |
|---|---|---|
| Hist garden: rootworm stop station | rootworm to Helstrom (rec 0) | Heem-Tolu |
| quay: boatman station at the root of the second pier, by the moored Soulrest coaster | boat to Soulrest (rec 1) | Seeks-Kesh, the coaster's pilot |
| General store, scales reed sign | general trader (2) | Titus Faenius |
| Smithy, anvil guild board; Farriers court shoeing stand; arena yard smith bay, anvil reed sign | smith, forge, grindstone, armour bench (3-6) | Gaxeel Ironhand |
| Herbalist, herb medallion; drying racks | apothecary, alchemy lab (7, 8) | Meeh-Sei |
| Bathhouse, cup medallion: till, host and guest beds, cooking pot | inn, rented bed, cooking pot (9, 10, 16) | Junia Seeleesh |
| Dibellaseum: shrine, tome case, spell and restoration idles | spells, blessing, Restoration trainer (11, 12, 14) | Calvia Ennodius |
| Dibellaseum: music idle, choir seats | temple music | Ysolde Marrec (bard; Kyrenos tie) |
| Governor's mansion: petition hall's "council merchant" | Speech trainer (13) | Cassius Nerva |
| Ruction Ring: fixer marker, private inventory; novice and challenger markers | fence (15); the novice bout | Drusus Faleria; Who-Strikes |
| East abutment: two cart stands | coach (17) | Ma'zahra |
| Company house: mage counter, spell inventory; sail reed sign; guard post; yard cargo pitch | spells (18); the Company | Earanwe; Hamid al-Tarik; Opilia Cassena, Nuxal-Tei |
| Port customs: tower guild board, strongbox; Toll court inspection table | harbour officer | Varro Hixeet |
| Weaver, shuttle guild board | linen | Gemma Ruso |
| Dyer, drop medallion | dyed cloth | Dyes-Her-Hands |
| Arena yard cloth bay, shears reed sign | mending of gear | Faustina Ree |
| South arena yard stall (built, counter); east arena yard stall (built, counter) | relics; greens, seed grain and small game (25) | Ovinius Calo; Vibius Tsaxi |
| Spice market pitches (empty envelopes): herb, pottery | sorted herbs (23); pots, sold to the city's people only | Oleen-Ta; Ri'shana |
| Fish court: two fish stalls | smoked eel and fish (21); eel, salt-fish and shellfish (22) | Smokes-the-Eel; Tavius Sharp-Tooth |
| Upper gate court: eel and herb sellers | fresh eel (19); dried herbs (20) | Neetra-Ussa; Tsalla-Mei |
| Temple entry offering seller; West vomitory food seller; Pilgrim court herb seller | offerings; bread and skewers (24); herb baskets | Dips-the-Wick; Pullus Deeh; Neeta Kur |
| Warden court toll table; Upper gate toll | tolls | Teeka-Vel; Marcia Tullus |
| Barracks court weapon rack; Custody | the watch, the jail | Captain Severus Arrius; two warders |
| Netmakers lane net rack; Castle bank cart stand; charcoal bay, crate stack, handcart, cloth barrow | work spots, no service | props, nobody |
| Boats: Soulrest coaster (cabin, hold), salt lighter (hold), Tide-Born visitor (shelter); 9 moored craft (Bank courier, Net ferry, Reed carrier, Dispatch boat, Shuttle, Marsh ferry, Pilot canoe, Salt boat, River float) | the coaster is the boat to Soulrest | nobody aboard (no kit bed) |

By race: 34 Argonians, 13 Imperials, 3 Khajiit, 2 Redguards and one each of Bosmer, Altmer and Breton: three in five
Argonian and a quarter Imperial, near the zone's shares (74 and 16 in a hundred), with the civic and Company posts
Imperial as the lore has them (`story/lore/gideon.md`). The kit's signs and banners stay as he authored them; the
Company's cog cloth is its own banner, so ours is not added.

## What each door gives

Each room's use and what it gives the player are the `rooms` of `newworld/sources/programmes/gideon.json`; `python -m
tools.places serves gideon --table` prints them with each room's people and hours, and `serves gideon` counts them.
Of the 61 rooms, 14 are homes and nothing more (23%). The other household rooms are also the shop, workshop, store or
office of whoever lives there: Uta-Meeh sells boots, Moon-Shell bows, Hixal teaches Lockpicking, the bank's clerks count
the city's coin at home. The kit's rooms, spots and signs are as built; a shop with no sign is told of in talk.

## Designed and not yet built

- The rooms' furniture, each room for its own household, and what its chests hold.
- The sellers' pitches in the fish court, the Castle Gate court, the Spice market and by the arena, with their goods.
- The seams where the walls and paving meet the ground, the bare banks by the gates, and the streets' own things.
- Seats, idle spots and the sounds of the city's working places.

## The four outdoor studies

Four generated pictures, each made over a still of the city as it is built, cover the city's outdoors. They are the
benchmark of detail for every space of their kind that has no picture; they show how much stands there and how it is
set, and are never a list to copy. Files on the build machine, `~/.argonia/studies/gideon/outdoors/`, the bare still
beside each (`<view>.built.jpg`); a study is never committed or shipped. Made 25 December 2026, 0.214 dollars.

| Study | It is the benchmark for | What to take from it |
|---|---|---|
| `approach.jpg` | the bridges, the causeway, the roads to the gates, the banks under the walls | reeds and dark earth at the waterline, grass in the parapet's joints, one tree leaning clear of the road, no bare cliff |
| `street.jpg` | the main street, the lanes, the house fronts, the workshop yards, the Coach Gate's yard | things kept to the walls: planks and bales under the hoist, a tipped handcart, a bench and basket by a door, a bucket and a wet patch by the trough, washing on a balcony; the roadway clear |
| `court.jpg` | the Castle Gate court, the fish court, the Spice market, the Pilgrim court, the temple entry, the arena's yards | two small pitches backed against walls, each a table or a frame with its own goods, a jar, a bucket and a stool; the gate's way clear |
| `quay.jpg` | the quay, the jetties, the lodges' landings, the boats' decks | goods in groups at the edges with a clear walk between, coiled rope at the posts, a net frame, lilies and reeds against the piles |
