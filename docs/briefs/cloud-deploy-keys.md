# Cloud brief: three steps of the shared test read only what they use

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/staleness.md; docs/design/what-your-change-is-tested-on.md; the module docstring of tools/cloud_inputs.py. The owner, chat, 2026-12-25: "check what is currently running on the build machine and move to cloud sessions anything that can be. That is the standing rule going forward as well, so things don't queue for the build machine unless they absolutely have to". The owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible".
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-deploy-keys-decisions.md, carry on; never wait. Change no other file than those you own. Work on the branch cloud/deploy-keys and open one pull request into main.

## Item
Handed back by the shared-test session (docs/briefs/cloud-shared-test-decisions.md, read it whole). In infra/gpu-box/places_deploy.sh: (1) the faces step is keyed on the whole places plugin (`faces_in`), so any place's change makes every face again: key it on what tools/places/faces.py takes from the plugin; (2) `quests-world` runs twice as the plugin's PATH is in its key: key it on the contents; (3) the seeds read every people source whole (`QUEST_DATA`): key each on the rows its quests and scenes name.
Never edit how a step runs, only what it is keyed on, and never leave out a thing it reads: list every file each step opens, from its code, in the decisions file, with the line that reads it. Where the code cannot settle it, keep the wide key and say so.

## Files you own
infra/gpu-box/places_deploy.sh, tools/places/faces.py (inputs alone), tooling/tests/test_ready_build.py, docs/design/staleness.md, docs/design/shared-test.md (step 2: say what each key reads), docs/design/process-history.md (a row), docs/briefs/cloud-deploy-keys-decisions.md.

## Checks
pytest on the test files above; make land GATE_BASE=origin/main.

## Done means
For each of the three a unit test: a change the step does not read leaves its key alone; one it reads moves it. The timing of three real commits stays with the build machine.
