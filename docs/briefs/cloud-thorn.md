# Thorn: what a cloud session can finish (Thorn intake a95e9752acf36737c, 25 Dec 13:05Z)

Branch `cloud/thorn`, made from origin/main (Thorn's text files there are the current ones but for the one people row below). Push early and often; I merge it into `thorn-alone` and run the local checks.
Read first: CLAUDE.md; docs/rulings-for-current-work.md (people, law, stock, records); docs/design/consistency.md; newworld/places/thorn/{STATE.md,design.md,place.json}; newworld/sources/people/thorn.json. Opus 5.6, medium. Your own reader; never wait on me.

## Yours to own while you work
newworld/places/thorn/people.jsonl, promises.jsonl, quests.jsonl, design.md; newworld/sources/people/thorn.json; newworld/sources/stock/places/thorn.json (traders' lists only); the place's talk and law sources.
(I have one edit in people.jsonl: Faldren Othril, 3EM1J1REVEACSD7E6G3NGPX9FS, gains "bed":{"space":"Canal24","ref":"LAYF8A3BE722CPLACE"}. Make the same edit.)

## Not yours (mine or the furnishing owner's)
newworld/places/thorn/spaces/**, place.json, land.jsonl, paint.jsonl, clear.jsonl, formids*.json, copyids.json (never), kit_*.json, edges_owed.jsonl, stock rows of chests in rooms, anything of fort-thornmoth, tools/**.

## Items
1. **Days (routines 33).** 151 people, all with 24 hours. Skill place-npcs. Nine do nothing but eat, sleep and wander, eight never sleep, seven never eat: judge each by who they are and give a day of work, meals and an evening worth watching; the seven 24-hour guard posts stay (Skyrim's own measure). Start hours staggered, no whole household moving in step. Use only spaces, spots and bed refs already in the file: no new spot, no new ref. Done: every day has a reason from the person's trade in newworld/sources/people/thorn.json, 24 hours each, and nobody's work window falls outside their shop's open hours. (The idle markers in rooms need game files: mine.)
2. **People and services (95, 98).** Skill place-npcs, place-people. Canal26 has 3 beds, Canal28 and ThornPalace 1 each with nobody (four people to an interior was the stop then). Decide by need of trade and story, never to fill a count; whoever is added gets identity, day, talk (written once, lints only) and a base like their neighbours'. Every service promised in place.json has one giver at work in its hours. Done: `python -m tools.places promises thorn` 0 faults.
3. **Traders' stock (95).** Skill place-stock. Each trader's list authored for that seller, most of it of use to the player, nothing levelled or random, Argonian and Dunmer goods as the city's trades have them. Done: `python -m tools.places.stock.rules thorn` 0 breaks, if it runs without game files; else say so.
4. **Law (75).** Skill place-law. The Owing stands by the south paddies. Check the sentence, who the watch answers to, where its officers work, the guards' talk of it, the stolen goods chest's promise and the members' doors of the halls; write what is missing as rows and lines. The fort's cell is the fort's.
5. **Records, promises and quests (95 each).** Every claim of the place record, lore, quest MN07 and its lines against what stands in people.jsonl, place.json and design.md (kit names, rooms, services, the ferry from the public landing, the boats to Archon and Seafalls that sail one way until those cities are built). Skill place-research, consistency.md: the cheapest gives way. Done: a list of what disagreed and how each was settled in your last commit message.
6. **Furniture words.** None needed: the furnishing owner has all 87 rooms' words staged from 90025c62.

## Checks that need game files or a build: mine after the merge
draft check, build, the spots on the walking mesh, reach, talk in the plugin, idles.

## My own queue, whole checks cut
Whole draft check once, before the one landing; everything between by `draft check --only`; the outdoor run (thorn-out2) and the rooms' intake (thorn-r87) are running now.
