# Okuwun-Rahei: a third reader's report, for the session that holds the records

Two sessions worked on this branch at once. The records on it are the later session's. This report was made on the earlier session's
text (459240f7), so each line has to be checked against the record as it now stands before it is used.

The earlier session's cures for these faults are in `records.json` and `ties.json` at commit 08764cb3. There the brief's checks show
0 faults, but no reader has passed the cures. That session has stopped writing records.

Not faults, by a ruling or a fixed table: Seafalls as houses of ships and clams (the region page's reviewer's ruling), which places sell
Illusion tomes (`newworld/sources/magic/sellers.json`), and siting, band and terrain need ids (the brief).

## The report

10 of 18 FAIL (rulings recall run; no files written in the repo). Every record has exactly one unsourced row. Every old string in words.json matches its file. I opened the cited repo lore and Lore:Dunmer on UESP (it does name ancestral tombs).

| place | verdict | fault and cure |
|---|---|---|
| Saltstack | FAIL | Contradiction, three accounts of the dead man: the summary says the wall fell and uncovered him, `present` says it fell on him, `under` has him standing grown into the wall. "Grown over to the chest" also cannot leave his boots showing. Cure: one account (the wall fell on him; his boots show under the fallen salt). Rule 10: cutting out and carrying a body has no block; give the act a block or change what the family asks. |
| Smoking Byre | FAIL | Contradicts Chainbreakers 6, "The two adults inside see poorly and sleep from dusk": the record now has householder, wife, grown son and two hands. Cure: drop the hands, or add the quest line to words.json. Also rice harvested in a "salt meadow". |
| Gaweja | PASS | Sentence hits only. |
| Capstan House | FAIL | The gloves lie "on the table" of a house lying on its side with "its furniture on the wall". The shell custom gives no reason a player can see (style-core, rules 7 and 9). Cure: gloves in a sea-chest or locker; say what she listens for, or cut it. |
| Uxith-Tzel | PASS | Sentence hits only. |
| Hackwing Nest | PASS | None. |
| Ald Sethan | FAIL | Rule 2. The citation is about Daedric shrine vaults, not the thing used. The row admits a second change ("part of our one step"), then the unsourced row puts the vault under a river. Cure: cite what documents a Velothi family's vault or tower, and keep one change. |
| Maren Tomb | PASS | Minor: the new Shadowscales line says Khiar calls the light "spell-fire"; the records say it is believed to be the dead's. |
| Xibcan | FAIL | Rule 8, twin of Icalca: both are Agaceph raft places, the eldest wants a dead or lost rider's or raft-pole back, both sell Illusion tomes and scrolls. The trader give is word for word Yina's. Cure: a different errand and goods in one of the two. |
| Icalca | FAIL | Same pair; cure here or in Xibcan (the raft-pole tie with Gaweja is Icalca's). |
| Joxhi | PASS | The figure "never to be touched" has no visible reason (hit below). |
| Khiar | FAIL | Rule 4: a full ship was fired on a cape where "no trees grow", and no fuel is named. Cure: name it (peat, drift timber or reed). "She has a flaw" reads as the trader. |
| Redclay Watch | FAIL | Rule 8, twin of its neighbour the Lighthouse: the villagers kill wamasu and stretch the hide over the top of their building. Chainbreakers 8 says the tent "has no interior"; `made.interiors` counts the tent. Rule 2: drum to mound changes both size and material. Rule 10: "take him to Aroxhu" is an escort and there are no companions. Cure: tent not an interior; the prisoner leaves behind a fade; state one change. |
| Renhu | PASS | Minor: "sixty years" of loot from torn boats sits against sixty years of fed, peaceful dreugh. |
| Seafalls | FAIL | The unsourced row carries two changes, ships as houses and giant clams as houses; no source documents giant clams. Cure: drop the clams or cite them. Design voice in a `rests`. |
| Seafalls Lighthouse | FAIL | Twin of Redclay (wamasu hide over the top). Cure: roof the hood with ship timber and keep the organ lamp. Its interior fight is mudcrabs, the same as Capstan House nearby (rule 8). |
| Andalas Manor | FAIL | A "dry vault below" flooded low rooms and below the urns. "They will not take one back, whatever is asked" is a riddle (rule 7). "Opens to the family tablet, which is somewhere in the heap" does not parse. Cure: put the vault at the high end or say what keeps it dry; rewrite both sentences. |
| Yina | FAIL | The attic is dry with a skylight, yet the slates are "just under the surface", so the skylight is under water. Cure: ridge and skylight stand above the water. Also the need for a mooring at Ald Sethan's bank tower sits on Yina, and the Ald Sethan record has no mooring. |

**Across the set**
- Rule 8, trouble: "a beast has got into X" recurs at Byre (rats), Gaweja (centipedes), Uxith-Tzel (snakes), Icalca (crocodile), Redclay (alits), Seafalls (slaughterfish), Capstan (mudcrabs), Lighthouse (mudcrabs) and Yina (eels). Change several.
- Saltstack and Joxhi summaries share one shape: a wall or piece falls and uncovers something.
- Boss chests at Ald Sethan, Maren and Andalas are near copies ("elven arms, jewels...").
- Most `people` notes end on a guest or stranger custom (style-core 16).
- ties.json `said` points at `/hooks` and `/faith` notes that the new records do not have.
- ties.json `khiar.mazurath-glow` names `khiar/dangers` and `khiar/history`; neither mentions the light. The Khiar record never says what the village believes about it.

**Sentence hits**
- Saltstack / history: "The flat gives no other timber" -> "No other timber is found on the flat"
- Saltstack / lore: "on a flat that gives a builder nothing else" -> "on a flat where a builder finds nothing else"
- Smoking Byre / what: "barn that smokes like a hill" -> "long turf barn full of smoke"
- Smoking Byre / summary: "a fire that burns out in the bank" -> "a fire lit in the bank outside"
- Gaweja / under: "The first street has the village for its roof." -> cut (the summary says it); open on "The doorways of the first street stand open"
- Capstan / people: "She listens to a shell for her mother each evening and will not be spoken to while she does." -> "Each evening she holds a shell to her ear to hear her mother, whose memories she believes the sea carries. She does not answer until she has done."
- Capstan / history: "The shingle is long enough to stretch a full net." -> "They settled here because a full net can be stretched on the shingle."
- Uxith-Tzel / people: "They cut nothing from the root and speak low beside it." -> "They speak low beside the root." (`look` already says it is uncut)
- Uxith-Tzel / present: "She also wants to know what has been done to her eggs." -> say what she suspects, or cut
- Hackwing / look: "The ground is white, and beaks clack overhead." -> "Droppings have whitened the ground. The birds clack their beaks overhead."
- Ald Sethan / present: "The river hums over the vault, loudest at the door." -> "The water running over the vault makes a hum, loudest at the door."
- Xibcan / summary: "A dead rider's raft joins the cone, and the living sleep inside." (tag-line) -> "When a rider dies, the others lash the raft to the cone. They sleep inside it."
- Xibcan / look: "Red, yellow and violet come through grey trees." -> "The red, yellow and violet paint shows through the grey trees."
- Xibcan / people: "a guest who sits on one has to be told" -> "a guest who sits on another's raft is told to get off"
- Xibcan / dangers: "Intruders are stopped with a spell." -> "The Agaceph stop intruders with a spell."
- Icalca / look: "The lake is flat enough to double them." -> "Each tower is mirrored in the still lake."
- Icalca / people: "They speak only above the water, because voices carry through the sleeves." -> "They are silent in the bells, because a voice carries through the sleeves to the others."
- Icalca / economy: "Rafts from Hirecan bring others in exchange." -> "Rafts from Hirecan bring other books in exchange."
- Icalca / summary and history: rot and the dry bells are told twice -> cut "A dead mission's library rotted on land." from the summary
- Joxhi / look: "House fronts look out of the pit wall" -> "House fronts are cut into the pit wall"
- Joxhi / people: "A clay figure, never to be touched, marks where each digger died." -> add why it is left alone
- Khiar / what: "ship that is one fired pot" -> "full-sized ship of fired clay"
- Khiar / present: "but she has a flaw somewhere in her side" -> "but the hull has a flaw in one side"
- Khiar / history: "Neither worm nor rot can eat a clay hull." -> "A clay hull does not rot, and worms cannot bore it."
- Khiar / summary, look and history: the row of ever larger boats is told three times -> keep it in `look`
- Redclay / what: "watch post that is one drum" -> "watch mound built as a war drum"
- Seafalls / lore: "so signs come easily; the player is told them in talk and text" -> "so signs come easily to them"
- Seafalls / under: "where the shoals are scratched on the insides of shells" -> "where charts of the shoals are scratched inside shells"
- Seafalls / present: "A ship at the landing has a cargo unlike her master's story." -> "The cargo of a ship at the landing is not what her master says it is."
- Lighthouse / look: "By day the hood could be an animal crouched there." -> "By day the hood looks like a crouching animal."
- Andalas / look: "It could be a cliff until the windows show, all of them aslant." -> "From a distance the black wall looks like a cliff. Nearer, rows of slanting windows show."
- Andalas / look: "Floors rise like roofs" -> "The floors slope as steeply as roofs"
- Andalas / people: "so that its dead stay in it. They will not take one back, whatever is asked." -> "so that the dead stay there." Then say plainly what the second sentence refuses.
- Yina / people: "who breathe water as all their kind do" -> "who breathe water"
- Yina / people: "Going below without being asked is like walking into a bedroom." -> "A stranger goes below only when asked."
