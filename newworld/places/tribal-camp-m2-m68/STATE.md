# Karsh-Naal Camp (tribal-camp-m2-m68): state

**Hostile camp.** Every guard attacks the player on sight; nobody here is spoken to, traded with or walked up to.
Its people get no talk and no talk check (always hostile).

**What it is.** A camp of tribeless Naga in the Valley of Storms, held for the Unbound, who pay the Naga to guard the
sap their crews draw. Its record's disposition is **hostile** ("a camp whose own people attack"). MN04 (Where the Jars Go)
is set here: Sesk is caged at the west edge, and the key is on Jeeta-Sakka at the longhouse fire. Its source is
Ree-An-Wo (King of the Murkmire), carried whole; the longhouse and its cellar come from Dushnikh Yal. It has no
native law.

**Owner.** Notes n1 and n2 answered 2026-11-29. Populations ruling 2026-12-04 applied and landed (0e09bc140): six.
- Jeeta-Sakka (day, 9-21) and Mazh-Teel (night, 21-9, sleeps in the longhouse by day; shown as "Guard") patrol the
  fire's south side, built as bandits that challenge at range (aggro radius 2048/1024/512). MN04 has guard-1 only.
- Hesseth (counts the jars) and Vuxalt (bone shrine) fight too, as every member of a Skyrim bandit camp does, with their
  flint and bone knives: with the two guards and guard-1, five fight. None of them is spoken to.
- Sesk stays caged. Druuz, Ozhi-Rak, Nakhoo and Sileeth went with beds, stock and p10/12/14/16; story DB refreshed.

**Quest lane.** Jeeta-Sakka is MN04's hostile Jeeta-Sakka; hostiles are built as Skyrim's bandits.

**History (details in git log and ledger.jsonl).** Signs: one Naga bone chime at the longhouse door, nothing else
(tribeless, the Unbound secret). Walks 1-3 done; F017 closed, F019 not a fault, F020 cured. Cage, rocks, boat, dress
settled for #118 items 28, 29 (2026-12-04).

**Pass #128 (2026-12-15; report ~/.argonia/state/karsh-naal-128.md).**
- 31 done in f9da59c38 (not landed yet): Lost Legends (quest script) taken out; the split takes every item with its
  maker's story script out of every place (records.py VMAD, split.harmless_scripts, test, place-stock skill).
- 30: reward stocked in f9da59c38: pay chest 097E36 + Naga scale cuirass; 097E90 T2 Apprentice, 60 gold, Naga-Kur
  helmet; cellar 067899 T2, 60 gold, 2 Hist sap; all no one's. Empty chest names (FULL) are the barge lane's cure:
  after it lands confirm Stock001-006 named (esp_full.py in the report's scratch).
- Checks: helstrom and outpost-m6 24/24 green on this change; karsh check5 running (draft check ok for the lane,
  15 faults already red on main: longhouse shelf 097E3E moved (22,9,0) and its 15 things left where it was).
- Landed f719a9925 (31 cured, 30 stocked). Successor pass (2026-12-15 pm):
  - 25 bare: done 7f488f9ee (`draft bare` then `--only` the 46 mud_track rows: 42 twins, 4 let go; 6 added).
  - Tool fix: `python3 -m tools.places` re-execs in ~/.argonia/venv (system python3 lacked scipy, aiohttp).
  - Longhouse table 097E3E's 15 things moved with it (22,9,0), f798ce3b2; seen sitting on it.
  - 25 ring by hand 8d4dd6bc1: 16 rock piles + 14 ferns at 3-10 m, 10 ferns at 10-20 m (spots in the river or
    under the south cliff dropped, four rocks re-placed on dry ground); probe --all 0.
  - 30: the name cure is on main (0324f8747); confirm Stock001-006 FULL in this tree's built plugin.
  - Next: full check (job karsh128b-check), then 30 confirm, land.
- Takeable rows (#128 item 9), pass 2026-12-15 night: 10 swaps (agent-20261215T200024): longhouse spit pots
  097E79, 0EBA37 -> Saxhleel Pot (item); ruins pots 06791F, 067920, 097E9F and cellar 0678B5, 0678B6, 0678BC ->
  Skyrim's RuinsPotNNStatic of the same model; 099E68 out (falls check); cellar rag 0C809B -> Rag (item). Spit pot 097E6C over the longhouse
  fire kept: its model holds two bhkLimitedHingeConstraint (swings on its hook); the check now passes it. Owed list empty.
## In-game list (next lay)
- All five attack on sight (hostile camp, no law): Jeeta-Sakka by day 9-21, Mazh-Teel by night 20-9, guard-1 at the
  fire, Hesseth and Vuxalt from the longhouse; stand at the fire's edge and count five fighting.
- The longhouse door with its bone chime; the cellar door locked (key 06566A). No talk check: nobody is spoken to.
- Stands: cage -45150,127636 W and -45518,127250 N; north rock -45900,129100 E; bank -46700,128900 E; south
  bank -44750,123500 NE; boat -46868,127456 from above.
