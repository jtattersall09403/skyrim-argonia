# Populations rebased on Skyrim's: the cut list (owner ruling, 2026-12-04)

The owner ruled that our places hold too many people and that their numbers are rebased on Skyrim's, measured by kind
of place. The measure and the rule for each of our kinds are in [people-in-places](people-in-places.md) section 2, and
the rule table is in `tools/places/populations.py`. This page is the cut list: every place record over its kind's
usual range, with its count, its target and who goes. Each place is cut to the top of its usual range. Nobody is
added anywhere.

Who stays, in this order: anyone a quest, a story line, a dialogue line or a place record names; the service givers a
player needs (a trader, an innkeeper, a smith, a travel operator, and one guard for the law); then one person per
household. Who goes first: people of no household, second guards, a second person of the same trade, then household
members with the fewest mentions.

## The kind before the number

Before any town or small city was cut, its kind was checked against the lore and its record. Alten Corimont alone is a
port of the province in the lore (story/lore/alten-corimont.md: canon's port town of eastern Shadowfen, a river-port
freehold of smugglers and neutral traders with a working dock), so it is drawn as a small city and seat (its
symbol and tier; its kind stays town, which keeps its music) and cut to 31. No lore page names any of the other nine towns, and their records call them market towns, tribal seats or stages
on a road, so they stay towns. Aroxhu, Truowa and Tsonac stay small cities. No cut takes a travel operator: no travel
stop at these places names a person, and each place keeps more people than its services. At Karsh-Naal, Druuz has a
boat but is no travel operator (no travel stop at the camp) and the record's gives do not need him, so he goes.

The six drafted places over their range are on the owed list (`OWED` in `tools/places/populations.py`): the check
prints them as owed until the commit that cuts each takes it off the list, and fails any drafted place over its range
that is not on it.

## The places nobody has drafted yet (96)

Their people are counted but not named, and no quest names any of them at these places, so the cut is the record's
number and every sentence of the record that counts or lists its people. Their trades and services (place gives) all
stay: no place on this list offers more services than its target.

| Place (id) | Kind | Rule | Now | Target | Who goes |
|---|---|---|---|---|---|
| Dunhallow Plantation (estate-15-m110) | estate | farm | 8 | 4 (ceiling 5) | 4 unnamed extras |
| Silt-Orrel Estate (estate-16-m108) | estate | farm | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Mereweather Estate (estate-23-m106) | estate | farm | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Ayiin (ayiin) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Giovesse (giovesse) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Guxal (guxal) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Hirecan (hirecan) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Icalca (icalca) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Inoio (inoio) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Oeneas (oeneas) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Oxayo (oxayo) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Shalaia (shalaia) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Tapauo (tapauo) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Tselan (tselan) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Xi-Inou (xi-inou) | hamlet | hamlet | 8 | 7 (ceiling 8) | 1 unnamed extras |
| Bramman's Watch (aphon-belvedere) | belvedere | hostile-camp | 12 | 7 (ceiling 15) | 5 unnamed extras |
| Hollow Tide Camp (outlaw-camp-36-m80) | outlaw-camp | hostile-camp | 14 | 7 (ceiling 15) | 7 unnamed extras |
| Marque Landing (outlaw-camp-38-m77) | outlaw-camp | hostile-camp | 20 | 7 (ceiling 15) | 13 unnamed extras |
| Hanaxi Roost (tribal-camp-12-m71) | tribal-camp | hostile-camp | 10 | 7 (ceiling 15) | 3 unnamed extras |
| Seth-Alaxh Roost (tribal-camp-19-m79) | tribal-camp | hostile-camp | 8 | 7 (ceiling 15) | 1 unnamed extras |
| Hiss-Bank Camp (tribal-camp-m12-m74) | tribal-camp | hostile-camp | 8 | 7 (ceiling 15) | 1 unnamed extras |
| Mud-Croak Camp (tribal-camp-m13-m77) | tribal-camp | hostile-camp | 12 | 7 (ceiling 15) | 5 unnamed extras |
| Dry-Fang Camp (tribal-camp-m2-m71) | tribal-camp | hostile-camp | 9 | 7 (ceiling 15) | 2 unnamed extras |
| Salt-Tooth Camp (tribal-camp-m7-m80) | tribal-camp | hostile-camp | 10 | 7 (ceiling 15) | 3 unnamed extras |
| Ushaan Camp (tribal-camp-m9-m70) | tribal-camp | hostile-camp | 8 | 7 (ceiling 15) | 1 unnamed extras |
| Cutbank Camp (logging-camp-25-m63) | logging-camp | mill | 4 | 3 (ceiling 4) | 1 unnamed extras |
| Redtimber Camp (logging-camp-m19-m101) | logging-camp | mill | 4 | 3 (ceiling 4) | 1 unnamed extras |
| Redgum Camp (logging-camp-m20-m107) | logging-camp | mill | 4 | 3 (ceiling 4) | 1 unnamed extras |
| Bell Station (bell-station) | station | outpost | 8 | 4 (ceiling 5) | 4 unnamed extras |
| Sedgeweir (outpost-1-m67) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Tseli-Oon (outpost-1-m75) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Gaxu-Reet (outpost-1-m81) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Xuvagol (outpost-12-m63) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Orji-Hael (outpost-2-m96) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Yuvexa (outpost-25-m71) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Redclay Watch (outpost-28-m86) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Marshgate Watch (outpost-29-m66) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Nuxhal (outpost-6-m65) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Reeka-Veesa (outpost-7-m69) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Banu-Veeth Post (outpost-m11-m102) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Tzel-Haar (outpost-m13-m79) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Jal-Resh Post (outpost-m13-m96) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Ukeel Station (outpost-m14-m89) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Xal-Tarek (outpost-m15-m112) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Hutan-Aru (outpost-m15-m73) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Vel-Sapha Stand (outpost-m16-m68) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Xul-Banu Post (outpost-m16-m87) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Sakeepa Station (outpost-m18-m84) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Deshaa Post (outpost-m19-m103) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Ixu-Maan (outpost-m2-m79) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Nahk-Zeel Station (outpost-m20-m77) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Hutan-Veel (outpost-m21-m74) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Reek-Anu (outpost-m22-m98) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Teth-Kasa Station (outpost-m25-m90) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Sedge-Kal Camp (outpost-m3-m60) | outpost | outpost | 5 | 4 (ceiling 5) | 1 unnamed extras |
| Hutan-Ketu (outpost-m7-m77) | outpost | outpost | 6 | 4 (ceiling 5) | 2 unnamed extras |
| Aroxhu (aroxhu) | city | small-city | 38 | 31 (ceiling 37) | 7 unnamed extras |
| Truowa (truowa) | city | small-city | 38 | 31 (ceiling 37) | 7 unnamed extras |
| Tsonac (tsonac) | city | small-city | 40 | 31 (ceiling 37) | 9 unnamed extras |
| Gul-Tej (gul-tej) | town | town | 20 | 13 (ceiling 17) | 7 unnamed extras |
| Inoja (inoja) | town | town | 21 | 13 (ceiling 17) | 8 unnamed extras |
| Jarecai (jarecai) | town | town | 28 | 13 (ceiling 17) | 15 unnamed extras |
| Kharaxos (kharaxos) | town | town | 22 | 13 (ceiling 17) | 9 unnamed extras |
| Korydon (korydon) | town | town | 22 | 13 (ceiling 17) | 9 unnamed extras |
| Mir-Xal (mir-xal) | town | town | 26 | 13 (ceiling 17) | 13 unnamed extras |
| Toklea (toklea) | town | town | 22 | 13 (ceiling 17) | 9 unnamed extras |
| Uluo (uluo) | town | town | 24 | 13 (ceiling 17) | 11 unnamed extras |
| Alten Corimont (yulca) | town | town | 34 | 13 (ceiling 17) | 21 unnamed extras |
| Acra-Tiin (acra-tiin) | village | village | 9 | 8 (ceiling 10) | 1 unnamed extras |
| Amalaja (amalaja) | village | village | 9 | 8 (ceiling 10) | 1 unnamed extras |
| Armanias (armanias) | village | village | 11 | 8 (ceiling 10) | 3 unnamed extras |
| Arorha (arorha) | village | village | 11 | 8 (ceiling 10) | 3 unnamed extras |
| Badal (badal) | village | village | 12 | 8 (ceiling 10) | 4 unnamed extras |
| Chasepoint (chasepoint) | village | village | 12 | 8 (ceiling 10) | 4 unnamed extras |
| Gaweja (gaweja) | village | village | 11 | 8 (ceiling 10) | 3 unnamed extras |
| Hixinoag (hixinoag) | village | village | 10 | 8 (ceiling 10) | 2 unnamed extras |
| Joxhi (joxhi) | village | village | 10 | 8 (ceiling 10) | 2 unnamed extras |
| Ka-Asei (ka-asei) | village | village | 9 | 8 (ceiling 10) | 1 unnamed extras |
| Karketa (karketa) | village | village | 12 | 8 (ceiling 10) | 4 unnamed extras |
| Khiar (khiar) | village | village | 9 | 8 (ceiling 10) | 1 unnamed extras |
| Lujei (lujei) | village | village | 12 | 8 (ceiling 10) | 4 unnamed extras |
| Marzai (marzai) | village | village | 10 | 8 (ceiling 10) | 2 unnamed extras |
| Natai (natai) | village | village | 10 | 8 (ceiling 10) | 2 unnamed extras |
| Naxan (naxan) | village | village | 9 | 8 (ceiling 10) | 1 unnamed extras |
| Noota Nara (noota-nara) | village | village | 12 | 8 (ceiling 10) | 4 unnamed extras |
| Nundi (nundi) | village | village | 10 | 8 (ceiling 10) | 2 unnamed extras |
| Oju (oju) | village | village | 10 | 8 (ceiling 10) | 2 unnamed extras |
| Olvani (olvani) | village | village | 12 | 8 (ceiling 10) | 4 unnamed extras |
| Renhu (renhu) | village | village | 12 | 8 (ceiling 10) | 4 unnamed extras |
| Sal-Axan (sal-axan) | village | village | 10 | 8 (ceiling 10) | 2 unnamed extras |
| Salaxul (salaxul) | village | village | 10 | 8 (ceiling 10) | 2 unnamed extras |
| Seafalls (seafalls) | village | village | 14 | 8 (ceiling 10) | 6 unnamed extras |
| Slough Point (slough-point) | village | village | 12 | 8 (ceiling 10) | 4 unnamed extras |
| Surkina (surkina) | village | village | 10 | 8 (ceiling 10) | 2 unnamed extras |
| Tei-Kur (tei-kur) | village | village | 9 | 8 (ceiling 10) | 1 unnamed extras |
| Tenmal (tenmal) | village | village | 10 | 8 (ceiling 10) | 2 unnamed extras |

## The drafted places

The place agents make these cuts on their own place files; the lists for them are below, and the record's number
moves in the same change. Everyone's lines, bed, routine rows and stock rows go with them.

### Helstrom (metropolis): 113 now, 108 target

It has 110 people of its own and 3 quest people placed at the start (Keel-Raa, Varus Atrius and Ah-Meesei, in the
Boatmen's Lodge). That is one over the ceiling of 112, and its 54 interiors hold 2.1 people each, which is in range.
Five go, each the second of a trade with no mention anywhere else: Hazeeka (trodh fisher), Nuxeeka (feather-trapper),
Ziru-Neem (egg-tender), Weetsa (egg-gatherer) and Naseeta-Bo (tanner).

### Jal-Veesa (town seat): 22 now, 13 target

Thirteen stay: Weeltul (the tree-minder of MN02 to MN05 and the rootworm), Vosh-Leera (the root-herald of MN02 to MN04),
Mizeera and Sells-Dry-Fish (the traders, named in the record's quarrel), Jeshun-Tal (the spell trader), Walks-To-Stormhold,
Kuxan-Deel and Pezuul-Ja (named in the record), Vaxu-Teel and Neexa-Sul (the day and night guard), Dazhul-Tei (the
boat-wright), Azhuuk-Ma and Keeshu-Ra (the archery trainer). Nine go: Jaxeel-Ra (a second day guard), Ixheela, Hokaxu,
Tsemeena, Sheeluxa, Taxhu-Neel, Okazhu, Tikaasi and Luxeela (household members and second mat-plaiters, rope-makers and
fishers). Those who stay are outdoors 6 people by day against at most 5.9, so one of the outdoor workers moves indoors.

### Ashgate Landing (outpost): 8 now, 4 target

Four stay: Dralin Uveran, Okeeh and Hara-Jeel (MN01), and Naa-wulm (named in Dralin's own line about the bundles marked
short). Four go: Xil-neeus, Mee-shei, Ah-ja and Kee-tul, with their tents and bedrolls. The record's "six Argonian
reed-hands" becomes two, and its present note says so.

### Reed-Sill Weir (outpost, no house): 5 now, 3 target

Three stay: Zee-nassa (the lead warden: the law), Nur-daro and Dee-kai (both named in the record's quarrel over the
robbed traps). Two go: Ula-ja and Heeta-daro. The record's "Five wardens live here" becomes three.

### Teel-Fen Weir (outpost, no house): 5 now, 3 target

Three stay: Heem-Jasa (MN03; the young Hist's minder and apothecary), Hulzeeth (the warden: the law) and Paa-shei (named
in the record's arrival note). Two go: Vasha-Ree and Tsa-tah. The record's "two wardens, two kin of the wardens and
Heem-Jasa" becomes "a warden, his kin Paa-shei and Heem-Jasa". MN03's three hostile sap-takers stay: they are not
counted at a friendly place.

### Karsh-Naal Camp (hostile camp): 12 now, 6 proposed

Now there are 8 people of its own (the hired guards Jeeta-Sakka and Mazh-Teel and six residents) and 4 placed by MN04
(guard-1, guard-2, guard-3 and Sesk in her cage), with 7 of them outdoors by day.

The proposal, by Skyrim's bandit-camp pattern, is six occupants with three outdoors by day:
- Jeeta-Sakka (he carries the cage key) and one quest guard, guard-1, stand at the fire by day. Mazh-Teel keeps the night
  watch and sleeps in the longhouse by day. All three are built as bandits, Very Aggressive, and they challenge a
  stranger at range by Skyrim's aggro radius (warn at 2048, warn and attack at 1024, attack at 512), as Mistwatch's
  outdoor guards do.
- Sesk stays in her cage: she is Skyrim's captive (Unaggressive, Cowardly, helps nobody).
- Hesseth and Vuxalt stay, because they are the camp's quarrel in its record. They live in the longhouse, are built by
  the captive's settings (Unaggressive, Cowardly, assistance 0, they report no crime) and flee when a fight starts.
- guard-2 and guard-3 go (second guards), and so do Druuz, Ozhi-Rak, Nakhoo and Sileeth (no quest or record names them).
  Their beds in the longhouse and their routine and stock rows go with them.

MN04 changes with it: "the guard who stands at the fire with three others" becomes "with one other; a third sleeps in
the longhouse", and the action plan's "four Naga guards" becomes three. A sneak way is easier with fewer guards, which
is the owner bar's rule that a sneak way is truly possible.

Where the leaning breaks, and what is proposed instead:
1. No story names a worker who draws or carries sap, so the workers the leaning keeps are the two the record names, and
   neither of them is a sap worker.
2. They cannot be unfree. The record says the camp is tribeless Naga who guard for pay, MN04 says Sesk drew sap for
   pay and was caged for leaving with it, and the lore allows no bondage in 4E 201 but the Owing. Hesseth and Vuxalt
   stay paid Naga of the camp who do not fight: they have the captive's settings, but not the captive's story.
3. Sesk is outdoors in her cage, so she is one of the three outdoors.
