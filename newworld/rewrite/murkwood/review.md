# Murkwood and Blackwood: the readers' last table

Seven readers with fresh context, given none of the author's reasons, read the finished records in four rounds. All seventeen places pass as
they stand at commit `c0abc81bd`. `records.json` and `ties.json` have not changed since. The ideas passed a reader of their own before.

## Passed in the third round and not changed since

| Place | 1 form | 2 one documented thing | 3 hard facts | 4 maker, reason | 5 act, give | 6 magic | 7 tone | 8 whose, where | 9 story from form | 10 buildable | 11 name | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Forty Doors | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Umpholo | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Bled Root | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Medusa Fig | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Black-Bone Ferry | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Leaning Stakes | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Wamasu-Uxith | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| The Spine | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Tumbled Xanmeer | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |

## Passed in the fourth round, after the last sentences were cured

| Place | 1 form | 2 one documented thing | 3 hard facts | 4 maker, reason | 5 act, give | 6 magic | 7 tone | 8 whose, where | 9 story from form | 10 buildable | 11 name | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Moonstone Hill | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Lightning Mast | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Nemeon | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Clay-Face Mere | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| White-Tooth Mound | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Shard Hills | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Spear Willows | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |
| Thtithil-Gah | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | PASS |

The magic of the places, as the readers judged it: Bled Root has a behemoth, Leaning Stakes the unstaked dead, Wamasu-Uxith the eggs that
flicker and Medusa Fig a medusa's look. Each is a power that the lore documents, at a place where the review allows one. The dead who only
fight, at White-Tooth Mound and Shard Hills, are not counted. The other places have none.

MN13, MN15, House Cardruhn 9 and 11, Sisei-Xul 8 and 11 and the Chainbreakers' safe house at Umpholo were read against these places and work.

## What the earlier rounds found

- Round 1: Shard Hills told Moonstone Hill's story again, and Black-Bone Ferry read like Lightning Mast. Shard Hills was given other people
  and another trouble. The ferry was told by its rubber. The rest was wording and small contradictions between sections.
- Round 2: two of seventeen passed. The rest had a sentence or two each. The clay of Clay-Face Mere came from the wrong gallery.
- Round 3: fourteen passed. Lightning Mast, Nemeon and Clay-Face Mere had one unclear sentence each.

## The checks

Run in a throwaway worktree of this branch, level with `origin/main`, with this folder applied.

| Check | Result |
|---|---|
| region_rewrite check | 17 of 17 written, 0 faults |
| region_rewrite apply | 17 records put in, every passage found |
| place_record check | 17 read, 0 faults |
| prose_lint | 0 hard hits, 3 warnings read: the word "courier" twice and "letter" once, all literal |
| place_names check | 17 read, 0 faults |
| discovery check | 17 read, 0 faults |
| place_designs check | 259 places, every outline its own |

`place_designs` still reads the old outlines on `main`. The new ones were therefore compared by its own measure with every place of the
province and with the new records of six other regions: the closest pair is 0.77, and the closest near neighbours are 0.68 (limits 0.80 and 0.70).

## What the readers could not check

UESP refused them the pages Lore:Medusa and Lore:Argonian. They checked those two claims against `story/lore/` and
`docs/research/places-of-wonder.md`. `decisions.md` says what the author read of them on UESP.

## Left as they are

The readers marked these as taste. None of them fails a place.

- Clay-Face Mere: the smoke in the eyes is not explained, nor who put the caravan's goods in the old totem's lap.
- Lightning Mast: "joint" is a bone in one sentence and a fastening in another.
- Shard Hills: four hills have a kiln door each, over three halls.
- Leaning Stakes: ten tall stakes, where the review said a few. Ixu-Maan's cone of stakes has another outline altogether.
- Tumbled Xanmeer: the Nisswo-kings are named by the necklace alone.
- The Spine, White-Tooth Mound and Tumbled Xanmeer are three Naga bands, each under a landmark of another kind.
