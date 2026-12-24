# Chixathe Mesa and Ultherus Swamp: the last reading

Two readers with fresh context read all sixteen finished records and their ties, and each judged eight. They were given places-of-wonder.md, the
research pages, the region's page, the writing rules and the records, and none of the author's reasons. All sixteen places pass and no two of them clash.

An earlier session had passed all sixteen. These readers failed all sixteen the first time, on faults that had been missed: bodies that nobody can
carry in the game, an outline twice as tall as its text, two troubles that any place could have, and unclear sentences. At the second reading eight
passed and at the third the other eight did. The third reading named three small points that no verdict rested on (one phrase of Winged Rock and two
ties). They were taken in the reader's words and were not read again.

The columns are the eleven questions of `docs/research/places-of-wonder.md` in order. Every answer is a pass; the words are a short
summary of what the place answers with.

| Place | Verdict | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sawbeak Cliff | PASS | rim, holed white head; heard before seen; yes | hackwing roost (holed cliff) | river-cut limestone; no stone built | river and birds; history note | climb, fight; Sawbeak sword | none | dry: meat to birds | only holed bird cliff | yes, needs the shaft | held hackwings, static rock | quarrymen; English |
| Hirecan | PASS | inside, drowned stair; raft fence on rim; yes | Agaceph loot Umpholo; illusionists (tribes.md) | water breathers; cut rock | Agaceph; history | dive, shelf rescue; amulet, lessons | Illusion teaching | dry: door taken away | only terraced sinkhole library | yes | one water level; static | map name |
| Daystone Cut | PASS | inside, under pool; crane; yes | Ayleid ruin under a quarry (Barsaebic) | old stone, others' build; Stone-Sleepers quarry | Ayleids; history | swim, enter; circlet | welkynd light | grim, dreams | only theatre | yes | undead, static | quarrymen; English |
| Cypress Edge | PASS | rim/afar, deck over air; yes | Root-Folk grafting | living wood; no stone | family; history | climb, fight; bow | none | dry | only cantilever tree house | yes | static boughs | carters; English |
| Sunken Grove | PASS | inside, sinkhole; smoke, lamps; yes | Swallowed Grove chamber | ancients' stone left shut | Argonians before Duskfall (room); elder | descend, kill; axe | none | dry | only village round a pit wood | yes | held creature | carters; English |
| Ayiin | PASS | afar, roar and cloud; yes | Xul-Haj water gates (Lore:Argonian) | Stone-Sleepers mend, cast nothing new | first Argonians; history | pull bars, kill; collar | none | dry | only falling-water pyramid | yes | falls are held effect | map name |
| Balormaak | PASS | inside/afar towers; yes | silt strider travel | Velothi stone, another people's | Velothi; history | climb, fight; boots | raised captain | grim | only high doors | yes | static | map name |
| Undercut Hill | PASS | afar, daylight under hill; yes | Stone-Sleeper quarrying | rock cut, nothing raised | Oxayo crews; history | rescue, kill; maul | none | cairn custom | only hill on legs | yes | static, held spiders | crews; English |
| Jawbone Kiln | PASS | rim, jaw on chalk; yes | swamp leviathan bones | lime, bone | leviathan and burners; history | walk in through the jaw; bring out a skull, necklace | none | handprints | only kiln in a skeleton | yes | static | per record |
| Noota Nara | PASS | afar, black road and spear; yes | dragon killed before 2E 864 | clay, glass | dragon and people; history | trade; fetch salts | dragon scorch | spear touched | only glass trench | yes | static | map name; mn needs met |
| Leaning Tree | PASS | afar, diagonal trunk; yes | Root-Folk works | wood | Root-Folk; history | fight in the hollow; ring, bow | none | poles | only leaning tree | yes | static | per record |
| Oxayo | PASS | afar, toothed drum; yes | Stone-Sleepers' stone craft | stone by the people who never gave it up | masons; history | fetch eggs | dreams | dry | only toothed tower | yes | static | per record |
| Winged Rock | PASS | afar, winged pillar; yes | Sarpa winged kin | sewn wings on rock | Sarpa warband; summary, history | cross the bridge; mantle, badges | none | grim | only wings | yes | static wings | per record |
| Myroleon | PASS | rim, red patch high; yes | dragon's-tongue poison | fieldstone, Kothringi houses | Kothringi, Chime-Keepers; history | trace buyer | none | thanks to Z'en | only hung garden | yes | static, drip | map name |
| Three Caps | PASS | afar, mushrooms; yes | giants fell the fungus | living fungus | boatmen; summary | saw open the door; hood, amulet | glowing caps | dry | only mushroom lodgings | yes | static | per record |
| Fly Racks | PASS | afar, red haze; yes | bog blight meat smell | cattail, timber | Tumnatu; history | clear spiders | none | Sithis fed | only fly wall | yes | haze is held effect | per record |

## The checks

Run on the records put into a scratch copy of `main` as it stood on 24 December 2026.

| Check | Result |
|---|---|
| `region_rewrite check` | 16 of 16 written, 0 faults |
| `place_record check` | 16 read, 0 faults |
| word limits (`place_record.written`) | 16 read, none over |
| `place_names check` | 16 read, 0 faults |
| `prose_lint` | 464 fields, no hard hit, 8 warnings read and left |
| `discovery check` | 16 read, 0 faults, but the tool still takes a place's idea from the old designs table. See below |
| `place_designs check` | 259 places, every outline its own, with these outlines put in by hand |

`discovery` does not read the new form yet, so its rule functions were also run on the new records' own words, with `what` as the idea and
`made.crown` as the landmark. No place shares its idea, its sharp give or its summary with another in the province. Nothing speaks of office
work and nothing moves. Six hits were read and left. Two crowns, "one leaning spear" and "two half-raised wings", are short enough to trip a rule
made for a whole phrase. Four pairs of crowns share a word or two, such as "leaning" or "wings", and name different things.

Every citation of these places in the people sources, and every source that a tie names, was also resolved against the new records: none is dead.
The sentence above on `discovery`'s own rules is of the earlier session's run.

Not run here, because they need the game's files or the build machine: `make land`, the plugin's build, the database and the Atlas.
