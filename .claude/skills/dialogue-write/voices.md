# Voices of the ten races

Any speaker and any player can be any of the ten playable races. Each card gives the measured Morrowind
baseline (from `$ARGONIA_PRIVATE/dialogue/morrowind/morrowind-full.json`: share of contractable phrases contracted,
mean sentence length, self-reference) and how we use it. Numbers are measurements, not quotas; a person's
own sheet (formality, chattiness, backstory) moves them. Look up example lines by race in the corpus; do not
paste them into the repo.

| Race | Contracted | Sentence | Self | Address and manner |
|---|---|---|---|---|
| Argonian | 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. |
| Dunmer | 46% | 8.2 (longest) | I | "Outlander" for anyone not Dunmer, by far their commonest address; formal service phrasing. |
| Imperial | 85% | 7.7 | I | "Citizen" to Imperials; polite service formulas; colonial and official in Black Marsh. |
| Khajiit | 18% | 5.4 | Third person: "this one", "Khajiit knows" | "Friend"; their own idiom; rarely contract. |
| Nord | 89% | 5.3 | I | Blunt, hearty greetings. No Skyrim references at all (decision 0006: no Sovngarde, Dragonborn, dragons, Skyrim places). |
| Breton | 90% | 4.4 (shortest but one) | I | Brisk and busy; "friend". |
| Altmer | 87% | 4.9 | I | Cool and superior. |
| Bosmer | 88% | 4.9 | I | Casual; "stranger". |
| Orc | 46% | 4.1 (shortest) | I | Blunt and few words. |
| Redguard | 87% | 6.5 | I | Brusque when busy; "greetings"; plain. |

## Length by kind

Words per response in Morrowind, by kind of line (median and 90th percentile). The kind of line explains about half
of a reply's length and the speaker about a third: named speakers' mean topic reply runs from 16 to 58 words.

| Kind | Median | 90th percentile |
|---|---|---|
| Greeting | 6 | 11 |
| A topic of local knowledge (self, place, work, news) | 26 | 70 (15% are 60 or more) |
| Directions | 52 | 84 (40% are 60 or more) |
| Rumour | 36 | 72 |
| Service | 23 | 74 |

Greetings by race run from about 4.5 words (Argonian) to 7.6 (Redguard).

Skyrim shows an answer a response at a time. Words per response (10th, 50th, 90th, 99th percentile) and responses
per answer:

| Kind | Words per response | Responses per answer |
|---|---|---|
| Greeting | 3 / 12 / 19 / 26 | always 1 |
| Topic | 7 / 17 / 25 / 29 | 1 / 1 / 3 / 4 |
| Quest line | 6 / 15 / 24 / 29 | 1 / 1 / 3 / 4 |
| Directions | 8 / 17 / 24 / 29 | 1 / 2 / 3 / 5 |
| Rumour | 13 / 20 / 24 / 26 | 1 / 1 / 1 / 2 |
| Scene | 4 / 11 / 21 / 27 | 1 / 1 / 1 / 2 |

A response is at most about 150 characters (topic answers 88 at the median, 131 at the 90th percentile), cut at a
sentence end. Townspeople mostly greet from a shared pool of about three greetings (up to ten); named people with a
role have their own.

## Speaker and listener

- **The race name a speaker uses** for the player is the speaker's word, not always ours: Argonian speakers
  in Morrowind call Imperials "Cyrodil". Write the word the speaker would use, in a variant line per player race
  where it changes (no macros).
- **Write listener variants only where the line changes.** A greeting or a line with an address term needs a
  variant per listener group the speaker treats differently (at least: same race, and others). A topic
  answer about the weather needs none.
- **What a speaker thinks of the player's race** comes from the culture sheets (the speaker's opinion with a
  lean per race), never from the writer's guess. Black Marsh history the sheets should carry: Dunmer slaving
  (House Dres) and the Argonian invasion of Morrowind; the Empire's roads and garrisons; Khajiit and
  Argonians as fellow outsiders in Morrowind.
- **Faction and rank:** same faction, greet by `[player rank]` and share what members share; rival faction,
  colder and less on faction topics; stranger, the default.
