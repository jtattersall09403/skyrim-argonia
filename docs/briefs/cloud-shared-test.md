# Cloud brief: the shared test, a small change costs a small test (card ask:shared-test-once-and-for-all)

## Read first, whole, and obey
CLAUDE.md; docs/design/consistency.md; docs/rulings-for-current-work.md; .claude/skills/README.md and the skill that owns each item (place-system routes them). The owner, #131, 2026-12-25: "the 90% quality bar always applied only to the building (interiors and exteriors) and dressing and furnishing. Quests and people and dialogue and services and stocking and navmesh etc etc as usual just need to be delivered to my specifications with no known gaps or issues." Scope (owner, chat, 2026-12-25): "Your responsibility is to deliver up to the end of main quest 7 (the one that goes to the pale harvest), not the whole game!" Nothing for main quests 8 to 19.
You have no game files, no build, no studio, no play machine: never run a placing run, a build or a world step. Decide from the files, write each decision with its reason in your decisions file, carry on; never wait.
Also read whole: docs/design/gate.md, docs/design/staleness.md, docs/design/process-history.md (add its row in the same commit as any change to how work is checked), docs/design/what-your-change-is-tested-on.md.
The owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible".

## Item
Three kinds of commit have never been shown to cost only their own steps: one place's change, a data source change, a world source change. In the selection code make each select only the steps that read what changed, and prove each by a unit test. Timing runs stay local: do not attempt them.

## Files you own
tooling/ready_build.sh, tooling/judged.py, tooling/tests/test_ready_build.py, docs/design/staleness.md, docs/design/gate.md, docs/design/process-history.md. A local agent works elsewhere in tooling/: touch nothing else there.

## Checks
pytest tooling/tests/test_ready_build.py; make land GATE_BASE=origin/main.

## Done means
For each of the three kinds a unit test shows only the steps that read the change are selected.

## What was measured before (the earlier lane's table)
## 5. Before and after, by kind of commit

Before: real rows of ~/.argonia/state/shared-test-runs.jsonl (commit, date) unless "old rule" is said. After: a
replay on the scratch tree (label; rows were in ~/.argonia/scratch/shared-test-128b/r/replays.jsonl, deleted with
the scratch) or a real row; "no pass" is `tooling/judged.py`'s rule, read for a sample path with `judged.reads()`
and pinned by tooling/tests/test_ready_build.py. Wall seconds; "cpu" is processor seconds; "w" is waiting for memory.

| # | Kind of commit | Before | After | After is |
|---|---|---|---|---|
| 1 | Prose only (docs, a place's STATE.md) | a pass each landing: 67 to 234 s (12-13, eight rows), 131 to 578 s (12-15 morning, five rows) | no pass, verdict carried: 174 s, 0 cpu (7f10da692; the unit tests alone, one of them a red rerun cured since in bbb50d974) | real row |
| 2 | One place's refs | Helstrom 1,082 s, w 301 (d9f8f200c, 12-14); 4,229 s, w 4,456 summed over children, cpu 2,101 (e5624c8cf, 12-15); a small place 931 s (45b94d353), 1,775 s (1c56a9427) | not measured (the replay was stopped for the trial) | - |
| 3 | One quest record | 602 s (98574c709), 1,226 s (c88ba319a), 1,798 s w 280 (0787c9e97), all 12-14; on the replay tree with the old five processes the quests part alone 1,833 s, w 928, cpu 436 (forms-a) | 887 s, w 23, cpu 400: every quest seeded, read back, checked, the world checks run (many-a); the quests part 555 s, cpu 377 | replay |
| 3b | A story row or place ledger that moves no form | every scene and quest seeded: 1,621 s (b700e5bf8, sources.jsonl), 875 s (7ca909e98, rulings.jsonl), 1,445 s (ca0a37849) | no seed: the forms steps alone, 8.7 and 11.8 cpu when they run; the pass after ran no step, 48 s (many-b). Not replayed as its own change | steps measured, kind not |
| 4 | A tool nothing reads (no version bumped) | 872 s, cpu 44 (7ca87eb28); 602 s, cpu 46 (5eba38478); replay of the old code 1,380 s, cpu 191 (base1) | no pass (code is outside the digest); a pass run all the same: 34 s, cpu 14 (cure-b); 48 s, cpu 33 (many-b) | rule and replays |
| 5 | A tool a step reads (version bumped, a few steps remade) | 1,380 s, cpu 191: markers check, faces, doors cache remade (base1, old code) | 257 s, cpu 143: the same steps and two more remade (cure-a, same tree) | replay |
| 6 | A skill file | old rule: a pass each landing, as row 1 | no pass | rule |
| 7 | A test file | old rule: a pass each landing, as row 1 | no pass; the unit tests the change reaches, inside the 174 s of row 1 | rule and real row |
| 8 | A data source (newworld/sources) | 1,226 s (c88ba319a, sources_mined.jsonl and story rows, 12-14) | not measured | - |
| 9 | The plugin's C# | 693 s (84877a5b3), 689 s (cc81fe176), 3,929 s w 1,399 (145c18a61), all 12-11 | no pass unless a version is bumped; the tool built once per source, 164 s (bin.sh, measured); a bumped pass not measured | rule; pass not measured |
| 10 | A world source, or every place | 10,824 s, w 3,338 (e204c71ef, 12-15); 3,245 s, w 1,180, cpu 1,175 (2f6bb1d23); 3,861 s, w 1,924, cpu 1,542 (c5b11e519, batch one in, batch two not) | not measured | - |

Target of the brief against this: nothing remade under 120 s: met in replay (34 s, 48 s), no real row yet. One
place's change costing that place's check and little more: not shown. A tool change costing what reads it: shown
for the rule (no pass) and for a few steps (257 s against 1,380 s).

