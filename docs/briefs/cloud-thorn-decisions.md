# Thorn, the cloud session's decisions

Branch `cloud/thorn`, from the brief [cloud-thorn](cloud-thorn.md). Times are game hours.

## The rules this work is held to

Read whole before the first item: CLAUDE.md; docs/rulings-for-current-work.md sections 1, 5, 6 and 12; docs/design/consistency.md;
the skills place-npcs, place-people, place-stock, place-law, place-design, talk-write and dialogue-write.

| Rule | His words, or the record |
|---|---|
| No known gap | "Quests and people and dialogue and services and stocking and navmesh etc etc as usual just need to be delivered to my specifications with no known gaps or issues." (P-places-to-ninety-percent) |
| The order of a cast | "we do want to fill up the city, but we want to fill it in order of the importance of people and the necessity of people, and then only have plain householders to fill in the gaps at the end of that list." (P-cast-designed-not-counted) |
| Everybody has something to do | "In Ashgate, they're all just standing around doing nothing" (people-active-in-every-place) |
| Nobody moves in step | "People's routines are sometimes perfectly synchronised (e.g. getting in and out of bed) which is creepy." (routines-not-synchronised) |
| A quest person is found at any hour | "I wasn't told that I needed to go at a particular time." (Q-quest-person-found-at-any-hour) |
| Goods fit the seller and are of use | "most things anybody sells should have a use to the player. The stuff they sell should make sense for them and who they are." (sellers-stock-useful) |
| Nothing is levelled | CLAUDE.md, Never; decision 0035 |
| No jail in a native place | "A native Argonian place has no jail" (E-argonian-no-jail) |
| Guards are the ruler's, and there is no Jarl | "they should belong to whoever rules the city" (S-guards-belong-to-the-ruler) |
| Talk is written once | "get rid of the reviews, just do the agent writing from brief" (W-dialogue-written-once) |
| Written lines stand | "leave all the previous lines as they are ... I don't ever want to rewrite them" (W-old-lines-never-rewritten). A line that tells the player something false of the place is the one exception, by "The actual game world and built places and dialogue and quests all need to be completely consistent with each other" (B-true-of-built-world) |
| The cheapest gives way | "When things must change to fit, change the cheapest thing with the fewest knock-on effects" (A-change-cheapest-thing) |
| Narrow change | A place is changed narrowly, every other row kept (F-no-whole-redraft) |
| Decide from the files | "can't it just have access itself to all the information needed to make that decision" (L-agents-decide-from-the-files) |

**Files.** Only those under "Yours to own" in the brief are changed. What another file needs is written out at the end, ready to put in.

## 1. Days

All 151 days were gone through one by one. No spot or piece was added: every place in a day was already in `people.jsonl`.

- **The seven at all hours.** Six standing guards and the innkeeper stay as they were.
- **Faldren Othril** also stays at the bench at every hour. Main quest 7 sends the player to him and tells no hour. He now has three meals at the
  bench. He has the bed the brief gives him. It is the bed Tsleemu sleeps in, and they do not clash because Faldren never lies down.
- **The nine with no work.** The six children have a task or a lesson beside their play. Sheelith makes the day's soup, Old Tarreth tells his story on the dock
  steps, and Publius Voren tidies the old toll papers before he goes out to look at carts.
- **The townspeople who stood half the day in a street that had nothing to do with them** (a paper maker in the shrine court, a gardener at
  the boat sheds) now work where their trade is.
- **Meals.** A guard whose post is far from the barracks eats at the post. The walk to the dock and back takes two hours, and the post stood
  empty for it.
- **Bedtimes.** 56 people went to bed at ten. No hour now has more than 37 of the sleepers, who are 147 with the four people of item 2.
- **Walks.** Each walk between stops was measured from door to door (240 units a game minute, 1.3 times the straight line). Nobody reaches their work
  more than 30 minutes late. Before, 57 arrivals were later than that: Jeer-Moza opened 54 minutes late and Shalku 51.
- **Three beds.** Taneesh, Skeleeth and Alvura Senn slept in the Chainbreakers' hidden back house. Their own houses each have a free bed now, so they sleep at home.

| Person | Why the day is as it is |
|---|---|
| Zeeb-Olta | He splits river timber for the bow yard, and in the afternoon he takes the logs off the carts in the wagon yard. |
| Ervas Dravo | He boils straw into paper in the morning and takes the finished sheets to the priests, who buy all of them. |
| Velsa Dravo | She mends and dries wet books at home, and reads in the reading room when the light goes. |
| Ketheem | He tests the ropes over the edge of the rope lane before the diggers' store opens at one, and sells them there until six. |
| Nuzeeta | She trims lamps, takes them round the gable row and serves in the diggers' store; in the evening she looks for maps of ruins in the reading room. |
| Hajeem | He lights the oven before dawn, so his day ends early. |
| Deekol-Ra | She salts the hides that come into the Salt House and works at the hide yard in the afternoon. |
| Uzarei | He smokes the shop's fish at home, and at the drying lane once the eel smoker has left the racks at noon. |
| Sarayn Vaxeel | She owns part of a field and sees her sacks counted while it is light. |
| Olm-Kazu | He is the miller: he sells at the mill house in the morning and grinds at the old mill after one. |
| Vaxi | A field-owner's daughter: she says her great-grandmother's story over at home and plays on the stair between lessons. |
| Bezeen | A field-owner's son: he hunts frogs in the mill ditch, carries in the evening water and eats at noon with his father at the mill house. |
| Peeteen-Jaz | He washes at the wash-house and gives the watch its clean shirts in the court near the Old Keep. |
| Shameel | She sews at home in the morning and measures customers in the market in the afternoon. |
| Oleed-Tan | He presses while his stones are hot, and he is old, so he sits in the shrine court when they have cooled. |
| Weela-Vei | She carries cloth from the dye trough to the cloth shop and back to the laundry. |
| Mehz-Ra | She looks for a rescue crew in the market, runs the diggers' store from one, and asks the boat crews at the dock steps after supper. |
| Tumbles-In | He buys the tavern's fish in the weigh yard and carries plates from noon until midnight. |
| Hoteema | She sweeps the granary before it opens and gives the spilt rice to the birds in the yard. |
| Teel-Asha | She counts the sacks in from dawn, and feeds the granary's cats when the yard closes. |
| Ruxeel Peeza | He sells the city's rice at the granary from seven until six. |
| Vexu | He is of the night watch, on the fort road until midnight and at the toll arch until dawn. |
| Shalku | She washes in the yard cut in the morning and sells unclaimed clothes over the wash-house from one until six. |
| Nerile Vedas | She sells iron and cloth at her stall until noon and from her house after one. |
| Marelle Vethan | She cuts robes, and she tries each new one by climbing the shrine steps in it. |
| Telvor Vethan | He presses what his wife cuts and tries to sell hats in the market. |
| Ree-Nakeel | She embroiders hems at the cloth shop and eats her noon meal by the water to rest her eyes. |
| Weighs-Twice | He weighs for the city at the public balance from eight until six. |
| Jeelus-Mei | He waters his herb boats by the dock lane before the sun is high and pots plants in the garden shop after noon. |
| Taneesh | She hangs and turns the herbs at the garden shop, and hears the singing in the speaking hall. |
| Hloris Dravel | She lets rooms and meets her tenants in the blue arcade by day. |
| Tedryn Dravel | He reads family papers in the reading room until one and sells books from two until six. |
| Shaleen Threeth | She runs the paddies, from seven until six, and looks at the ditch gates before the work starts. |
| Galyn Threeth | He owns the fields, watches his rice weighed and dines at the palace. |
| Cuts-Her-Own-Row | She is a Vicecanon: she walks down to the paddies first, sits at the recess until one and at the office after two. |
| Paalu | He grows herbs in tubs on the upper pass and sells them in the garden shop from one until six. |
| Ilvesa Marn | She drills pearls by day and by lamplight, and shows them to buyers in the blue arcade. |
| Jaseen-Lu | She cooks for the gangs in the grain yard until three and sells what is left at home until six. |
| Stands-To-Noon | He is foreman of a saltrice gang and works the gang's hours. |
| Mahkeel | He hauls nets with his uncle, shoots at a mark when the catch is in and hangs the nets at home. |
| Hixu-Tal | He fishes, so he is at the boats before it is light. |
| Tuleema | She sells her brother's catch in the weigh yard until six. |
| Weeds-By-Hand | She cuts saltrice from six until six and eats her supper at the gang house. |
| Paleek | He cuts saltrice from six until six and goes to the gang house for his supper. |
| Hoxhi | He works off an Owing, so he starts before the gang and stops after it. |
| Setzu | He lifts his eel traps at dawn and baits them at dusk. |
| Marassa | She smokes eels on the drying lane in the morning and sells them at home from one until six. |
| Mere-Toh | He carries sacks in the grain yard until six. |
| Ruuma | She cuts saltrice and mends the ditch gates until six. |
| Slow-Rain | She weaves on the rush walk in the morning and sells at home from one until six. |
| Mudreen | He watches the counting-house door from seven until six. |
| Sheelith | Her hip has ended her carrying: she makes the soup and sits on the dock lane. |
| Old Tarreth | He is a hundred and nine and past cutting: he tells what he remembers on the dock steps from ten until four. |
| Okeel-Shan | He mixes glazes by day and fires the kiln in the evening. |
| Skeleeth | She throws pots in the ware shop and takes the finished ones down to the weigh yard. |
| Bruxa-Lo | He packs pots for the ships and sees the crates down to the dock lane. |
| Skuleez | She buys hides at the Salt House in the morning, sells leather at home after one and counts her hides at the quay store at closing. |
| Llandris Omaryn | She is the grandmother of the court: she sits with her dead in the morning and on the east steps after three. |
| Alvura Senn | She teaches singing in the speaking hall and sings there in the evening when the lessons in argument are over. |
| Xeebin | He sweeps the speaking hall, looks after the papers above it and opens it for the evening. |
| Long-Under | He dives from the public berth until six. |
| Ozi | She polishes her father's buttons with sand and sells them on the dock steps near her mother. |
| Nakuma | She mends nets on the dock steps in the morning and sells wreck jewellery from one until six. |
| Never-Short | She helps people out of the boats on the arrival quay, and teaches in the tavern from ten until four and from six until one. |
| Faldren Othril | He runs the boats and the ferry bench is never empty: main quest 7 sends the player to him at any hour, so he eats at the bench and does not go home. |
| Tsleemu | He carries cargo off the ships in the morning and passengers' bags at the arrival quay after noon. |
| Reez-Amu | She loads ships from six until six. |
| Ottil | A dockhand's son: he catches the ropes of the boats that come in, and sits with the boatman before supper. |
| Neemuz | He cuts reed along the rush walk, sells the healer his leeches at one and bundles the reed at home for the basket maker. |
| Chaleena | She weaves bird traps with Asheema and tries them at the public berth. |
| Asheema | She weaves where she can watch the ships and sells at home from one until six. |
| Varis Dreloth | He lives behind his counter and sells from eight until seven. |
| Neeshi | The weavers' daughter: she plays outside their door and winds thread for the loom before supper. |
| Hezeen-Ka | He works the loom's pedals through the weaver's shop hours. |
| Ixmal | He dyes at the trough in the morning and sells in the cloth shop from one until six. |
| Falura Nethan | She weaves and sells at her loom from seven until six. |
| Dayna Ulvarys | She does sums for her uncle in the morning and slips off to the boats at noon. |
| Adrise Nethan | She spins thread for her niece's loom and reads the knots to her neighbours in the street. |
| Weema-Sul | She teaches at her bench until noon and seals hulls on the punt lane after one. |
| Gulsa-Ma | He carries sacks up the granary ladder and sleeps on them after his noon meal. |
| Votha-Jin | He steams and bends planks beside the boat builder on the punt lane. |
| Keelo | He poles the punt at the public berth until six and sits near Never-Short in the tavern. |
| Dram Kezu | He builds on the punt lane in the morning and sells from his workshop after one. |
| Ervyn Cardruhn | He trades at the stall until five and at the house until eight. |
| Meekus-Ra | He writes labels at the shipping desk and drinks alone at the tavern after six. |
| Felisa Arethan | She sells spells from nine until eight and walks on Crown Lane before bed. |
| Ashti-Meel | She runs an inn that never shuts, as Skyrim's innkeepers do, and sleeps standing at the bar. |
| Rovo Drinith | He buys what others will not, in the store after one and in the dark of the hide yard until midnight. |
| Bralsa Hlerith | She buys clay and dye in the brokers' hall and sells in the ware shop from two until six. |
| Jeer-Moza | He brokers stone beside the balance and sells bows at the timber yard from one until six. |
| Quintus Marel | He leads his morning service, serves at the lodging table from one and sits in the court on a dry evening. |
| Captain Hresh-Vaan | She is at her desk until noon, walks the market after it and looks in on the corporals' floor at night. |
| Mathyn Oril | He is at the counter until eight and walks in the shrine court after it. |
| Wise-In-Winter | He looks after the reading room, which stays open into the evening. |
| Galdres Andas | He is in the shrine from seven until seven and walks in the court with his sermon after supper. |
| Savren Dulo | He sweeps the court until six and works at his reading after supper. |
| Mirise Oren | She sees the hurt at the priests' house until noon and at the fever house from one until seven. |
| Kevur-Tano | He cooks the crew's breakfast, works on the quay and eats ashore after five. |
| Idreen Sar-Vaya | She is master of the ship and will not leave it, and she sleeps badly in port. |
| Dumak-Ta | He runs the deck from six in the morning and sleeps aboard. |
| Zish | She stands the ship's night watch, so she sleeps until noon and talks in the tavern before it. |
| Selvura Hlaren | She buys in the brokers' hall in the morning and receives at the lodging house from two until seven. |
| Suzeema | She cleans the palace rooms before the callers come and beats the carpets on the palace walk at eleven. |
| Quen-Sulei | She is the Vicecanon's factor until four, teaches in the speaking hall until six and spends the evening in company. |
| Nevena Xal-Tuun | She is a Vicecanon: the office in the morning, cases from three, and dinner with guests. |
| Arvyn Telothri | He runs the palace rooms from eight until he puts out the lamps. |
| Publius Voren | He is a retired toll clerk who tidies the old toll papers at eight, watches the carts all day and plays dice with the guard at the toll post after supper. |
| Cassia Voren | She is at her desk from eight until six. |
| Llaros Seloth | He mends rope in the lane until noon, sells indoors until six and watches the lane from his window. |
| Ralyne Seloth | She twists wicks at home all day and stays up while her uncle's guests are in the house. |
| Dovyn Seloth | A wick maker's son: he is sent to the market while the house sleeps, and twists wicks for his mother before supper. |
| Kavos-Jee | He walks the counting-house yard from seven at night until six. |
| Sathis Ulvarys | He runs the counting-house day and evening. |
| Ildrene Moril | She sells from eight until seven and lives over her candles. |
| Bends-the-Bar | He works the yard forge in the morning, sells in the shop until eight and goes for his drink. |
| Tekka-Zhu | A day spear of the watch, in the market until noon and on the claims stair until seven. |
| Ondres Vanel | A day spear of the watch, at the Water Gate until noon and among the boats until seven; he eats on the quay because the barracks are too far. |
| Dezhal | A day spear of the watch on the west wall, who teaches the shield in the practice hall from five until seven. |
| Luzeen | Of the night watch, in the hide yard until one and by the ships until dawn. |
| Bezul-Kar | A day spear of the watch, at the recess until noon and on the palace walk until seven. |
| Ajeela | A day spear of the watch: the gangs go out before dawn, so she is at the Coldbrine gate from five, and in the wagon yard after noon. |
| Nuleesh | Of the night watch, with a lamp on the upper lanes; she sells and teaches at the lamp store from two until six. |
| Hazeed-Muz | Day shift outside the Great Gate. |
| Selvil Oran | Night shift outside the Great Gate. |
| Chuna-Vesh | Day shift inside the Great Gate. |
| Raxul-Tei | Night shift inside the Great Gate. |
| Tashala | Day shift at the Water Gate, with her noon meal at the post because the barracks are too far. |
| Dralsi Vaan | Night shift at the Water Gate, with her midnight meal at the post. |
| Mach-Zeel | Day shift at the Coldbrine gate, with his meal at the post. |
| Eekush | Night shift at the Coldbrine gate, with her meal at the post. |
| Ragged-Crest | Day shift in the Stone Market, with his meal at the post. |
| Jeen-Taweel | Night shift in the Stone Market, where she plays to the guar after her midnight meal. |
| Drom-Keesa | Day shift on the dock, with her meal at the post. |
| Boreth Sal | Night shift on the dock, where he faces the water and eats at the post. |
| Vuldreth Hlor | Day shift at the palace door. |
| Ikasha-Nei | Night shift at the palace door. |
| Xal-Netek | Day shift in the barracks, and after noon he drills the watch with net and spear in the practice hall. |
| Tuleel-Shai | Day shift in the barracks, and then practice, because he is the youngest. |
| Usheeja | Night shift in the barracks and the practice hall. |
| Sheen-Dalu | Night shift at the Old Keep's door. |
| Thalvi Morn | Night shift at the toll clerk's, where she throws knives when the road is empty. |
| Lizana-Tul | The harbour round by night, with her meal by the yard cut. |
| Oosha-Beel | The wall by night, first the west rim and then the upper pass. |
| Neervo Dalas | The market round by night, with his meal at the grain bend. |
| Tasuma | The west round by night, the wagon yard first and then the gable row. |
| Hides-His-Limp | A standing post on the wall at all hours, as half of Skyrim's city guards have. |
| Okaweel-Ku | A standing post at the Old Keep's door at all hours, as half of Skyrim's city guards have. |
| Weejum-Lar | A standing post at the toll clerk's at all hours, as half of Skyrim's city guards have. |
| Kud-Rasha | A standing post on the harbour at all hours, as half of Skyrim's city guards have. |
| Gam-Joosk | A standing post in the wagon yard at all hours, as half of Skyrim's city guards have. |
| Mirelu Thenim | A standing post in the market at all hours, as half of Skyrim's city guards have. |
| Teeleem | The weavers' son: he holds the thread for his great-aunt in the morning and plays in the gable row after his dinner. |
| Salyne Drathi | She cooks at the Tear House: she buys crab in the weigh yard and has dinner on the table from two. |
| Ushmeek | The palace cook: he buys in the market at ten and has dinner ready for the guests at six. |
| Geeth-Olan | He mends the west wall, one stretch in the morning and the next after noon, and looks over the broker's stone when he stops. |

## 2. People and services

Four people were added, each because something already written asks for them. No bed was filled for the sake of a count.

| Person | Asked for by | Bed |
|---|---|---|
| Teeleem, the weavers' adopted son | Falura and Ixmal speak of their children, and the house had one child | Canal26 |
| Salyne Drathi, cook at the Tear House | Selvura Hlaren speaks of her cook, and her lodging house sells a good dinner | Canal26 |
| Ushmeek, cook of Thorn Palace | The Vicecanons and the field-owners dine there every evening | Thorn Palace |
| Geeth-Olan, mason of the city wall | The planning note `thorn.stone-sold-to-thorn-builders` owes a mason who speaks of the stone | Chapel Lodgings, upper floor |

- **Beds.** The brief counts three free beds in Canal26 and one in Canal28. Measured against the rooms' own files, Canal26 had two free and Canal28 none.
  One bed at the Chapel Lodgings stays free, because Quintus Marel lets it.
- **Services.** Each of the 57 gives has one giver at work in its hours, but for the saltrice in the paddies, which is a harvest.
- **Talk owed by planning notes and never said** is written: Nuleesh (the lodger over her lamps and the buyer's gold), Ildrene Moril (the families who walk
  out to Kharraluhl), Jeer-Moza (chalk), Varis Dreloth (the steward's ring).

## 3. Traders' stock

Every trader's list was read against the seller. These goods were promised by the record or by the seller's own words and were missing: raw saltrice at
Ervyn Cardruhn's, Mathyn Oril's and Ruxeel Peeza's, resin at Mathyn's, hoods at Shalku's.

`stock.rules thorn` does not run fairly without the game's catalogue: its three rules on use and food find no item at all here and report 36 breaks.
With the base rows taken from `items.json` instead, every list passes. The one line left is the pickaxe Weighs-Twice sells, which the rule's word list calls a tool; the
lead's run with the catalogue settles it.

## 4. Law

- The sentence, its three spots and the chest stand as the skill asks: work spot to release 432 units (at least 384), mat 134 from the work (96 to 256).
- The watch's shared talk now says whom the captain answers to, where an Owing is worked and where stolen goods are kept.
- `design.md` has the section "The law and the watch": who judges and when, the officers' rooms, the sentence, and each hall's open and private rooms.
- No hall gives the player a member's bed, chest or key, because the player can join no body that has a hall here.
- `promises.jsonl` has a row for the Owing, its spots and the chest.
- The fort's cell is the fort's and nothing in the city sends anyone to it.

## 5. Records, promises and quests

What disagreed, and what gave way. In each case the talk or the design page did, because they are the cheapest.

| What was said | What stands | Settled |
|---|---|---|
| Shops, rooms and homes "on the canal" | The kit has an inlet, a quay and basins, and no canal. "Canal" is only in its room ids | Fourteen lines and three life stories name the inlet, the street or the door instead |
| Shops by old names (the hide and salt store, the mill house, the fever house, the diggers' store, the lamp store, the cloth shop) | The names on the doors | The lines say the door's name |
| The Vicecanons' office | Its door reads "The Evidence Room" | The directions say so |
| Hours in people's own lines and their neighbours' (Tedryn, Ashti-Meel, Slow-Rain, Skuleez, Vexu, Never-Short, Rovo, Ervyn, Nerile, Jeer-Moza, Selvura, Ixmal, Quintus, Paalu, Mirise) | The day in `people.jsonl` | The lines follow the day |
| "The stair to the claims room", "the mill alley" | The Claims Stair; the Cutters' House near the Coldbrine gate | The lines name those |
| Boats to Archon and Seafalls | They sail one way until those cities are built | Faldren says that he cannot promise a boat home; `design.md` says why. Take his line out when both cities have boatmen |
| `design.md`: 88 people, the Owing's mat at the Coldbrine gate, the public balance and the Hearing on the market square | 155 people; the mat at the paddies' edge by the south road; the Brokers' Hall on the square and the Hearing over the Vicecanons' office | `design.md` corrected |
| `promises.jsonl`: homes and workplaces under old names | The door names and the new days | The rows point at the day itself, so they cannot fall behind it |
| Main quest 7 at Thorn | The boatman at the bench at every hour, the landing, the bridge, the water gate, the grain scales, the carved stone, the left turn and the southern gate all stand | Nothing to change |
| The place record's gives | See the hand-back list: four words in a file that is not this session's | Handed back |

A reader who was given no reasons read every line of the city's talk against the days, the doors and the design. It found 23 rows; each was checked
against the files and settled.

## The rules checked again

Every row of the table at the top was read again after the last change: no bed was filled for a count, nobody stands idle all day, no hour takes more than
37 to bed, the main quest's boatman is there at all hours, nothing is levelled, there is no cell and no Jarl, no old line was changed except where it was
false of the city, and no file outside the brief's list was touched.

## Handed back

**To run after the merge, in this order**

1. `python3 -m tools.newworld.refresh`. The database tables were not mine to write. Until it runs, `promises thorn --check` reports the four new people and two
   changed life stories. In a scratch copy with the tables loaded it passes with no fault.
2. `python -m tools.places demographics recount thorn`: the record says 151 people, the cast is 155 (Argonian 113, Dunmer 39, Imperial 3).
3. `formids.json` rows, faces and possessions for Teeleem, Salyne Drathi, Ushmeek and Geeth-Olan. `talk_check` names those four and nothing else.
4. `stock.rules thorn` with the game's catalogue.
5. The brief's own list (draft check, build, spots on the mesh, reach, talk in the plugin, idles). `life check` has one fault left, no idle markers.

**Words in files that are not mine**

- `newworld/sources/research/places/northeast.json`, thorn: the Speech trainer is "a Vicecanon's factor in the market" and works in the Vicecanons' office; the
  grindstone and the armour workbench are "in the smith's yard" and the programme has them in the West Forge; "the watch's lamp store" is the Lamp Room.
- `newworld/sources/programmes/thorn.json`: the Owing's let-go spot is given at the Hearing and stands on the south road.
- `newworld/sources/ties/`: `thorn.stone-sold-to-thorn-builders` can name Geeth-Olan in `people`.
- `tools/places/arrest_talk.json`: the native law's words speak of the elders. At Thorn the Vicecanons judge.
- The traders' list notes in the stock source that give the population as 88 are outside the lists.

**Not possible from here**

- Pearls for Nakuma (`Skyrim.esm:0854FE`, `085500`) and salt for Skuleez (`Skyrim.esm:034CDF`): `items.json` lacks them, and `stockdb items` needs the game's files.
- An evening at the Hist: the record says that the Argonians worship there, and no spot near it is in the people file.
- Locks on the private rooms listed in `design.md`: they are rows in the rooms' own files.
- 33 gives wait for their furniture (`serves thorn --owed`), and three point sounds and the idle markers wait for the rooms.
- Faldren's bed is the one Tsleemu sleeps in. They never clash, because Faldren never lies down.
