# The six small places: rules and decisions of the cloud session

Brief: [cloud-outpost-m6-m66](cloud-outpost-m6-m66.md). The rules that bind this work come first, then each decision with its reason.

## Rules

1. Only the files under "Yours" in the brief, and this one, are changed. What is found wrong elsewhere is reported, never edited.
2. Rows are changed in place and in order; every other row stays as it is (F-no-whole-redraft).
3. Nothing new is made up: no new fact, tie, person or promise. A note or a reason rests on the design, the promises, the people or their lines (E-extrapolation-not-invention; consistency.md).
4. A person's stock follows from who they are; most of a seller's list is of use to the player and fits the seller (sellers-stock-useful, stock-fits-seller-and-useful).
5. Nothing stands above the place's ceiling or its owner's means, and nothing is levelled (stock-capped-by-wealth, F-no-levelling).
6. Only items whose form id is already in `newworld/sources/stock/**`; nothing Nordic is added; no mod file is committed.
7. Writing: "keep" and "hold" only literally, no "name" as a verb, no thing that acts, "but" for a contrast, no two nouns butting together, no squeezed sentence, no closing line for effect (owner-bar "People and talk", style-core).
8. No claim about Skyrim or the engine without its measurement (P-measure-every-skyrim-claim).
9. Record prose is read by a `reader` agent, never by its writer. Dialogue is not touched here.
10. `stock.rules` gives 1 break at Urvyn Farm (useful), 0 at Giovesse and 0 at South Watch before the first change; no count rises.
11. The bar of 90 is for buildings, furnishing and dressing; stock and records have no known gap. No building work is done.

## Decisions

1. **Hist-Deek Fen's notes** (item 1). `idea` rests on the record's `people` and `present` notes and Heem-Jasa's own lines; `conflict` on the three people's situations and the arrival scene; `arrival` on `arrival.json`, `approaches.json`, Paa-shei's noon hour at the tree in `people.jsonl` and the arrival scene, which already cites this note.
2. **The sign-off.** `place_record check` reports that the place's `notes` changed, because the place is on the `kept-destinations` list. The brief orders the three notes and `place-plan` asks them of every drafted place. They are added after the seven notes that stood, and no word of those is changed. They stand in a commit of their own, so the lead can take that commit out. The check itself is not touched.
3. **The tables.** `tools.newworld.refresh` cannot run here (it reads `out/newworld/symbols.json`, which is not in the repository), so `newworld/story/data/db/` still lacks the notes and `tools.places.character` still prints 3 faults until the lead runs the refresh. The same check function run on the source's own notes gives 0. The promise check leaves these three aspects out by its own list (`NOTE_SKIP`), so it passes as before.
4. **Giovesse's barrel** stands beside the dressed stone "for the tools", and the squatters dig the castle for stone and iron, so it has their pick in it. Its three Gaol urns stay empty, each saying why: the castle is a ruin and Neetra-Lai wants the undercroft left shut. The sharp give stays the gaoler's chest.
5. **South Watch's two barrels.** "He rests the bow on it" stands 63 units from Marus Venatus's post, so his spare bolts are in it. "Its fellow" stands beside the brandy barrel, so it has a bottle of the same.
6. **Urvyn Farm's four.** Each has small T1 things of the person who uses it: Meesu's bag for the cart, a hackle-lo leaf, his basket strips, Talzeel-Dal's smoked eel. No coin, because the household's money is in its one store. The two house tables' spots are in the source game file, so their reasons do not say where they stand.
7. **Weelasha's list stands** (item 3). By record type (`items.json`), all ten rows are of use: seven are food or drink with an effect, two are ingredients (raw saltrice, hackle-lo) and one is a torch. Three rows are beyond food, where an innkeeper needs two. The list has the give's cooked eel, saltrice and drink and everything she says she cooks; the torches and ingredients are allowed by her `deals: trader-general`. Every row is T1, inside the farm's ceiling. The break printed here ("0 of 10") comes from the missing game files.
8. **The reader.** One `reader` agent, given no reasons, read the notes, the stock rows and the six STATE files. Every fault it found is cured but one: the barrel's own words in Giovesse's `refs.jsonl` ("an empty barrel stood on end for the tools"), a file that is not this session's.
