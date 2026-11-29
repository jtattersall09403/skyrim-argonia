# The need trawl: the story and the quests

Set: the 19 main-quest records (`newworld/story/quests/main/mn01.yaml` to `mn19.yaml`, their `things`, 93 rows), the nine
story lines (`newworld/story/data/db/story_line.jsonl`) and their plot files (`story/design/quests/lines/*.md`, searched
for banners, emblems, signs, insignia, uniforms, halls and lodges). Only things whose look is in question are rows;
keys, notes, potions, chests and named reward gear on held armour are left out (they are held and fit).

| record | thing | quote (a few words) | where (file:line or field) | verdict | held piece or rewrite target | why (the hard requirement, or why it can go) |
|---|---|---|---|---|---|---|
| MN19 | the Eye of Argonia (the artefact) | "an amulet on a flawless garnet's look" | mn19.yaml things: thing.mn.eye-of-argonia | VIBE (strong) | held stand-in: Skyrim's flawless garnet | The main quest's title object and last reward. A shop gem says nothing of the Hist or the Kings; a unique piece would be the most memorable thing in the game |
| MN19 | the Eye on its plinth among the roots | "a flawless garnet of Skyrim's scaled up on King of the Murkmire's pedestal, among the roots" | mn19.yaml things: thing.mn19.eye-plinth | VIBE (strong) | held stand-in: garnet scaled up on a KotM pedestal | The climax: the room where the roots of every Hist meet. A scaled-up gem on a pedestal is the weakest image at the strongest moment |
| MN06 | the glass Eye (the fake) | "Skyrim's flawless garnet under our name" | mn06.yaml things: thing.mn06.glass-eye | HELD | flawless garnet | A fake should look like a gem: fits. If the true Eye is made, the fake should be a cheap copy of it |
| MN06 | Old Silver Setting | "Old Silver Setting" | mn06.yaml things: thing.mn.eye-setting | VIBE | a held silver ring or amulet | Made alongside the Eye at almost no cost: the empty setting the Eye fits |
| MN13, MN17, MN18 | the Kings' Gate with three sockets | "King of the Murkmire's Xanmeer gate pieces with three of its crystal pedestals set in it" | mn13.yaml things: thing.mn13.gate | HELD (composed) | KotM Xanmeer gate pieces and crystal pedestals | Composed from held pieces; works |
| MN14-MN19 | the three Seal-Stones (of Blackrose, of Gemin, of Vorannuhl) | "a quest item on King of the Murkmire's crystal" | mn14.yaml things: thing.mn.seal-stone-thief | HELD | KotM crystal | Fits; a carved version would add little |
| MN15 | Tablet of the Kings | "a readable on King of the Murkmire's carved tablet" | mn15.yaml things: thing.mn15.kings-tablet | HELD | KotM carved tablet | Fits |
| MN11 | Kings' Marker Stone, "seven towers standing in water" | "The stone is carved with seven towers" | mn11.yaml things: thing.mn.marker-stone | HELD | a KotM carved stone | The text promises a carving of seven towers the held stone does not show; the text can say "worn carving" (REWRITE of one line) |
| MN07, MN09 | Kothringi Keystone | "Here There Be Monsters' Kothringi keystone amulet's mesh" | mn07.yaml things: thing.mn.keystone | HELD | HTBM keystone amulet | Fits |
| MN03 | the Sealed Scar on a young Hist | "grey paste filling a closed cut (Skyrim's clutter under our name)" | mn03.yaml things: thing.mn03.sealed-scar | HELD (composed) | Skyrim clutter on the trunk | Look only; works |
| MN02 | the sick Hist | "Jal-Veesa's Hist" | mn02.yaml things: thing.mn02.sick-hist | HELD | the "sick Hist bark" block, as built | As built at Jal-Veesa |
| MN19 | the dead Hists | "Dead Hist" | mn19.yaml things: thing.mn19.dead-hists | HELD | dead-tree statics with the sick-bark block | Fits |
| MN18 | the Root's chamber | "the door at the far end of the guardian's hall into the Root's chamber" | mn18.yaml things: thing.mn18.far-door | VIBE (strong) | held: the West Xanmeer's inner rooms, KotM root-hall kit | The heart of the main quest: where every Hist's roots meet. The held root halls are tunnels; a chamber of great roots around the Eye would carry the ending |
| MN05, MN13, MN17 | Toh-Reel-Ka (the order) armour | "Sign of Cipactli's light Argonian armour, under our name"; "Stormhold Warrior Armor" | mn05.yaml things: item.mn05.voh-vastei-armour | HELD | Sign of Cipactli light armour, Stormhold Warrior armour | Fits; an order badge on it is not promised |
| main | Toh-Reel-Ka's presence (the order's sign) | "the order's handler" in Helstrom | mn05.yaml premise | DROP | none | The order is secret by its story: no banner is promised or wanted |
| pirates | Bramman's Brethren's flag at Rainbreaker Keep and Marque Landing | "Rainbreaker Keep, the Brethren's keep on Skeith Isle" | pirates.md:367 | NEED (cheap make) | Incaendo's banner models, held | A pirate keep and landing must fly the Brethren's colours (the place trawl for the east coast found the same two rows). A flat emblem painted on a held banner and flag model |
| merchants | the Topal Bay Company's sign and flag at its factor houses | "a house of Imperial merchants" | story_line.jsonl merchants | NEED (cheap make) | Incaendo's banners; Imperial shop signs | A trading company is recognised by its mark over the door and on its ships and crates; none held. Flat emblem on held banner, sign and crate-stencil models |
| house-cardruhn | House Cardruhn's banner in its houses | "a Dunmer trading house of necromancers" | story_line.jsonl house-cardruhn | REWRITE | held Dunmer house banners (Hlaalu and Telvanni banners in the held packs) with a flat emblem | A Great House-like family: a held Dunmer banner with our emblem |
| lamps | the Lampbearers' lamp sign at their posts | "a faction of detectives" | story_line.jsonl lamps; lamps.md | NEED (cheap make) | a held lantern as the sign's shape; banner with a lamp emblem | Their name is their sign; a lamp emblem on held banners and a hanging lamp sign |
| thieves | the Eelskins' mark in their hall under Pusbottom | "their hall hidden under Lilmoth" | thieves.md:22 | VIBE | a chalk or carved mark decal | A hidden guild leaves a scratched mark, not a banner; a decal is enough and cheap |
| shadowscales | the Shadowscales | "an order of Argonian assassins" | story_line.jsonl shadowscales | DROP | none | Secret by nature; no sign promised |
| sisei-xul | the Sisei-Xul's sign at their grave-singing and healing places | "an Argonian order of healers, makers and grave-singers" | story_line.jsonl sisei-xul; sisei-xul.md | NEED (cheap make) | a flat emblem on held Argonian tapestry and banner models (KotM `ALPAClutterTapestry01`) | An open order whose houses the player must find and recognise |
| chainbreakers | the Chainbreakers' sign | "a band that frees people held in owed labour" | story_line.jsonl chainbreakers | VIBE | a broken-chain mark as a decal | Hidden band; a mark only the knowing see, cheap |

## Kinds

Counted from the table above.

| kind | HELD | REWRITE | DROP | NEED | VIBE |
|---|---|---|---|---|---|
| main-quest artefact or its room (the Eye, its plinth, its setting, the Root's chamber) | 1 | 0 | 0 | 0 | 4 |
| quest objects composed from held pieces | 8 | 0 | 0 | 0 | 0 |
| armour of an order | 1 | 0 | 0 | 0 | 0 |
| faction banner, sign or mark | 0 | 1 | 2 | 4 | 2 |

The four faction NEEDs are all one cheap make: a flat emblem for each faction, painted onto held banner, flag,
tapestry and sign models.
