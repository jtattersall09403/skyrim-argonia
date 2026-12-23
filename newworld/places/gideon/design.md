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
civic hill, its toll clerks at the gates, and its watch (a captain and two warders; a quest that needs more guards enables them) answers to it. The council denies the
Xeech-Leel's claim and carries no banner of theirs; the city's own heron and reed devices, set by the kit, are its
marks. The Topal Bay Company has its own hall on the harbour (its master, its factor, its mage and a sworn guard). The Ruction Ring
is a presence under the arena and runs nothing above ground.

## The people

55 people, one to each bed the kit built, none added (owner, chat, 2026-12-19: the record's earlier 90 was an
estimate; its race shares are approximate targets). The kit built 56 bed places outside the cells: one bed in each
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
  (who teaches Speech), the toll clerks, the harbour officer and the watch (a captain and two warders; a quest that
  needs more guards enables them). The kit's council fronds hang at the mansion, the courthouse and every gate.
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

## Counted against the yardsticks

- 19 of the 61 rooms are only homes (31%). Skyrim's cities run nearer a fifth; Gideon's kit made most of its
  tenements workshops with their household upstairs, so a further 26 homes hold a trade a player can watch.
- Open by day without a lock: the temple and its vestry, the baths, the store, the herbalist, the forge, the Company
  hall, the mansion, the courthouse, the records, the custody house, the eating house, the bakery, the laundry, the
  wash room, the fish rooms and the water district's cookhouse, beside the trades' workshops in their working hours.
- Every building holds something: a trade at work, a trainer, a merchant, a household chest, a way on.
- Locks follow the household's wealth (place-rooms): Gideon is rich (P5), so its rich houses carry Adept and Expert
  locks.

## The table of buildings

| No. | Quarter | Name on the door | Space | What it is | Who works it | Open | What rewards going in |
|---|---|---|---|---|---|---|---|
| 1 | Arena and south plaza | Arcade Bakery | Home21 | home of Pullus Deeh; arcade baker | - | private home, locked by its household's lock | the household's own things and chest |
| 2 | Arena and south plaza | Arcade Eating House | Home28 | home of Sabina Hissel; keeper of the arcade eating house | Sabina Hissel (keeper of the arcade eating house, 10-21) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 3 | Arena and south plaza | Arena Forge | SmithyShop | the town smith by the arena: sales rail, forge, grindstone, armour bench | Gaxeel Ironhand (the town smith by the arena, the Company's smith, 8-20) | 8-20 | steel and Imperial weapons, light and heavy armour, ingots; forge, grindstone and armour bench |
| 4 | Arena and south plaza | Fighters' Lodging | Home41 | home of Khajiit-Who-Strikes; the Ruction Ring's novice fighter | - | private home, locked by its household's lock | the household's own things and chest |
| 5 | Arena and south plaza | Lamp Repairer's House | Home30 | home of Gaxeel Ironhand; the town smith by the arena, the Company's smith | - | private home, locked by its household's lock | the household's own things and chest |
| 6 | Arena and south plaza | Letter Writer's House | Home16 | home of Ovinius Calo; relic dealer at the south arena yard's stall | - | private home, locked by its household's lock | the household's own things and chest |
| 7 | Arena and south plaza | Nerva House | Home18 | home of Cassius Nerva; spice broker and merchant councillor | - | private home, locked by its household's lock | the household's own things and chest |
| 8 | Arena and south plaza | Pilgrim Mender's | Home29 | home of Faustina Ree; mender of pilgrims' and fighters' gear | - | private home, locked by its household's lock | the household's own things and chest |
| 9 | Arena and south plaza | Pilgrims' Wash Room | Home40 | home of Drusus Faleria; a fixer of the Ruction Ring | - | private home, locked by its household's lock | the household's own things and chest |
| 10 | Arena and south plaza | Ruction Ring | RuctionHall | the fighting hall under the arena, with Drusus Faleria's screened counter | Drusus Faleria (a fixer of the Ruction Ring, always) | 18-4 (bouts by night); the fixer's counter always | bouts to watch, Drusus Faleria who buys stolen goods |
| 11 | Arena and south plaza | Spice Mill | Home26 | home of Vibius Tsaxi; seed sorter of the garden ward | - | private home, locked by its household's lock | the household's own things and chest |
| 12 | Arena and south plaza | Tsaxi House | Home20 | home of Heem-Tolu; keeper of the rootworm stop | - | private home, locked by its household's lock | the household's own things and chest |
| 13 | Civic hill | Gideon Courthouse | HearingHall | the working civic court: public benches, the judge's dais, the clerks' gallery | Hortensia Vel (judge of the civic court, 8-18) | 8-18 | a case in session, the Hist-cutting deed case on the bench, the court's records |
| 14 | Civic hill | Governor's Mansion | CouncilSeat | the civic council's seat: petition hall below, council chamber above; the Speaker, the steward and the judge lodge in the delegation wing | Aurelia Hul-Keeth (Speaker of the civic council, 8-18), Cassius Nerva (spice broker and merchant councillor, 8-18) | 8-18 public; locked by night | the Speaker's Expert Speech training (her merchant councillor at the spice broker's), petitions, the council's hooks; a locked strongbox in the minute room |
| 15 | Civic hill | Hall of Records | Archive | the court's overflow archive of deeds and registers | Lucan Severinus (copyist and scholar of old inscriptions, 9-17) | 8-18 | the city registry: deeds, the Hist garden's deed, old names; skill books on the stacks |
| 16 | Coach Gate and the east curtain | Carter's House | Home14 | home of Ma'zahra; carter at the Coach Gate | - | private home, locked by its household's lock | the household's own things and chest |
| 17 | Coach Gate and the east curtain | Castle Bank | Home25 | home of Flavia Castellan; master of the Castle Bank counting house | Yusra at-Hadri (tally clerk of the Castle Bank, 8-18), Wets-the-Ink (tally clerk of the Castle Bank, 8-18), Flavia Castellan (master of the Castle Bank counting house, 8-18) | by day (its trade) | the household's own things and chest; their trade's work in view |
| 18 | Coach Gate and the east curtain | Cobbler's House | Home37 | home of Uta-Meeh; cobbler of the east wall | Uta-Meeh (cobbler of the east wall, 8-18) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 19 | Coach Gate and the east curtain | Courier's House | Home23 | home of Faendir; road courier | - | private home, locked by its household's lock | the household's own things and chest |
| 20 | Coach Gate and the east curtain | Custody House | Custody | the watch's jail: search lobby, guard desk, two cells, warders' bunks and the evidence store | a guard (a warder of the custody house, shift), a guard (a warder of the custody house, shift) | always (guards) | the jail, the stolen goods chest, a prisoner's belongings |
| 21 | Coach Gate and the east curtain | Factor's House | HomeCastleBankFactors | home of Nuxal-Tei, Varro Hixeet; factor of the Topal Bay Company; harbour officer of the port customs | - | private home, locked by its household's lock | the household's own things and chest |
| 22 | Coach Gate and the east curtain | Packer's House | Home33 | home of Hortensia Vel; judge of the civic court | - | private home, locked by its household's lock | the household's own things and chest |
| 23 | Coach Gate and the east curtain | Tally House | HomeCastleBankTallyHouse | home of Yusra at-Hadri, Wets-the-Ink; tally clerk of the Castle Bank | - | private home, locked by its household's lock | the household's own things and chest |
| 24 | Coach Gate and the east curtain | Toll House | HomeCastleGateTollHouse | home of Marcia Tullus, Teeka-Vel; toll clerk of the Castle Gate; toll clerk of the Coach Gate | - | private home, locked by its household's lock | the household's own things and chest |
| 25 | Coach Gate and the east curtain | Watch Lodging | Home32 | home of Captain Severus Arrius; captain of the Gideon watch | - | private home, locked by its household's lock | the household's own things and chest |
| 26 | North streets by the Castle Gate | Basket Weavers' House | Home34 | home of Neeta Kur; herb-basket weaver | - | private home, locked by its household's lock | the household's own things and chest |
| 27 | North streets by the Castle Gate | Book Stitcher's Room | Home22 | home of Ri'shana; seller of Onkobra pottery | - | private home, locked by its household's lock | the household's own things and chest |
| 28 | North streets by the Castle Gate | Copyist's House | Home31 | home of Lucan Severinus; copyist and scholar of old inscriptions | - | private home, locked by its household's lock | the household's own things and chest |
| 29 | North streets by the Castle Gate | Dye House | HomeDyer | home of Dyes-Her-Hands; cloth dyer | Dyes-Her-Hands (cloth dyer, 8-18) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 30 | North streets by the Castle Gate | Eel Seller's House | HomeUpperGateEelSeller | home of Neetra-Ussa, Okeel-Wan; eel fisher; eel seller from Giovesse | - | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 31 | North streets by the Castle Gate | Herb Dryer's House | HomeUpperGateHerbDryer | home of Tsalla-Mei, Hul-Xeeth; herb dryer | Hul-Xeeth (herb dryer, 7-17) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 32 | North streets by the Castle Gate | Herb Sorters' House | Home17 | home of Oleen-Ta; herb sorter | - | private home, locked by its household's lock | the household's own things and chest |
| 33 | North streets by the Castle Gate | Ink Maker's House | Home36 | home of Aurelia Hul-Keeth; Speaker of the civic council | - | private home, locked by its household's lock | the household's own things and chest |
| 34 | North streets by the Castle Gate | Marsh Physic | HomeHerbalist | a Lukiul herbalist's shop and home: counter, alchemy lab, drying loft | Meeh-Sei (herbalist of Marsh Physic, 8-20) | 8-20 | swamp herbs and potions, an alchemy lab |
| 35 | North streets by the Castle Gate | Net Knotter's House | Home35 | home of Hamid al-Tarik; the Company's sworn guard | - | private home, locked by its household's lock | the household's own things and chest |
| 36 | North streets by the Castle Gate | Weaver's House | HomeWeaver | home of Gemma Ruso; linen weaver | Gemma Ruso (linen weaver, 8-18) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 37 | Quay and moored boats | Coaster's Cabin | RiverCabin | the Soulrest coaster's stern cabin: chart bench and the captain's berth | - | private | the captain's charts and strongbox |
| 38 | Quay and moored boats | Coaster's Hold | CoastHold | the cargo hold of the Soulrest coaster moored at the quay | - | private | Soulrest cargo, the coaster's stores |
| 39 | Quay and moored boats | Salt Lighter's Hold | SaltHold | the hold of the salt lighter bound for the Naka-Desh river stations | - | private | salt and iron bound upriver |
| 40 | Quay and moored boats | Tide-Born Shelter | PlaitCabin | the reed shelter of a Tide-Born twin canoe tied up in the harbour | - | private | a visitor's dry lockers |
| 41 | Temple, baths and harbour | Blackwood Baths | BathInn | the bathhouse inn on Blackwood Way: counter, hearth, warm mud pools, a rented room upstairs | Junia Seeleesh (keeper of the Blackwood Baths, always) | always | food a foreign stomach can manage, wine and ale, a rented bed, the cooking pot at the hearth |
| 42 | Temple, baths and harbour | Blackwood Way Provisions | Shopfloor | a Nibenese general store: tool counter, pottery bays, secure stock, the keepers' rooms above | Titus Faenius (keeper of Blackwood Way Provisions, 8-20) | 8-20 | Leyawiin's goods (lockpicks, torches, iron tools, Imperial potions) and Onkobra red-clay pottery |
| 43 | Temple, baths and harbour | Chandler's House | Home15 | home of Dips-the-Wick; chandler to the temple | - | private home, locked by its household's lock | the household's own things and chest |
| 44 | Temple, baths and harbour | Eel Dealer's House | Home38 | home of Tavius Sharp-Tooth; quay eel dealer | - | private home, locked by its household's lock | the household's own things and chest |
| 45 | Temple, baths and harbour | Fish Cutting Room | Home39 | a workroom | Okeel-Wan (eel fisher: the quay 7-12, here 13-17) | open by day | the household's own things and chest |
| 46 | Temple, baths and harbour | Fish Smokehouse | Home24 | home of Smokes-the-Eel; fish smoker | - | private home, locked by its household's lock | the household's own things and chest |
| 47 | Temple, baths and harbour | Priestess's Cell | Retreat | the priestess's quiet cell in the south cloister | - | private | her own books and a prayer bench |
| 48 | Temple, baths and harbour | Quayside Laundry | Home19 | home of Ysolde Marrec; the temple's bard and singer | - | private home, locked by its household's lock | the household's own things and chest |
| 49 | Temple, baths and harbour | Rope Splicer's House | Home27 | home of Earanwe; the Company's mage | - | private home, locked by its household's lock | the household's own things and chest |
| 50 | Temple, baths and harbour | Temple Vestry | Vesting | the north vesting room: vestments and temple linen | - | always | temple linen, a chest of offerings |
| 51 | Temple, baths and harbour | Temple of Dibella | Dibellaseum | the temple in the former Martius manor: the altar of Dibella, the priestess's study, a choir stair | Calvia Ennodius (priestess of Dibella, 8-20), Ysolde Marrec (the temple's bard and singer, 10-18) | always | the altar's blessing, Restoration and Illusion tomes and training from the priestess, temple music |
| 52 | Temple, baths and harbour | Topal Bay Company House | HomeCompany | the Company's harbour house: the factor's hall, the mage's counter, a locked strongroom | Opilia Cassena (Master of the Topal Bay Company, 8-20), Earanwe (the Company's mage, 8-20), Hamid al-Tarik (the Company's sworn guard, 8-20), Nuxal-Tei (factor of the Topal Bay Company, 8-18) | 8-20 (hall and counter) | Destruction and Conjuration tomes to Adept from the Company mage; the Company's work; a locked strongroom |
| 53 | Water district | Hixal's Lodge | Lodge2 | home of Hixal; net-needle maker | Hixal (net-needle maker, 8-18) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 54 | Water district | Jeela-Ruus's Lodge | Lodge1 | home of Jeela-Ruus, Paxa; landing guide; the landing guide's child | Paxa (the landing guide's child, 8-18) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 55 | Water district | Moon-Shell's Lodge | Lodge8 | home of Moon-Shell; paddle maker | Moon-Shell (paddle maker, 8-18) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 56 | Water district | Ree-Sheeh's Lodge | Lodge7 | home of Ree-Sheeh; herb-boat keeper | Ree-Sheeh (herb-boat keeper, 8-18) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 57 | Water district | Seeks-Kesh's Lodge | Lodge4 | home of Seeks-Kesh; channel pilot and the Soulrest coaster's pilot | - | private home, locked by its household's lock | the household's own things and chest |
| 58 | Water district | Tsux-Nei's Lodge | Lodge6 | home of Tsux-Nei; fibre dresser | Tsux-Nei (fibre dresser, 8-18) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 59 | Water district | Uxith-Tal's Lodge | Lodge9 | home of Uxith-Tal; tide watcher | Uxith-Tal (tide watcher, always-day) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |
| 60 | Water district | Water District Cookhouse | Lodge5 | a workroom | - | private home | the household's own things and chest |
| 61 | Water district | Weesha-Tel's Lodge | Lodge3 | home of Weesha-Tel; canoe-cloth mender | Weesha-Tel (canoe-cloth mender, 8-18) | private home, locked by its household's lock | the household's own things and chest; their trade's work in view |

## Designed and not yet built

- The rooms' furniture, each room for its own household, and what its chests hold.
- The sellers' pitches in the fish court, the Castle Gate court, the Spice market and by the arena, with their goods.
- The seams where the walls and paving meet the ground, the bare banks by the gates, and the streets' own things.
- Seats, idle spots and the sounds of the city's working places.
- The Hist cutting in the Hist garden, and the forced cellar door in the closed Ayleid quarter.
