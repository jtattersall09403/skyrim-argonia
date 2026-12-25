# Cloud brief: a doorway whose floor is solid but not drawn is reported

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/what-your-change-is-tested-on.md; .claude/skills/README.md; .claude/skills/place-kit-finish/SKILL.md; .claude/skills/place-kit-rooms/SKILL.md; in the kit repository (jtattersall09403/codex-city-kit-builder) its own rules and tests/test_lite_walked.py. The owner, chat, 2026-12-23: "consider if there is a general case to fix across other kits or reusable codebases, and/or a general principle to add to/update in the relevant skills". The owner, 2026-12-11: "We must do this every time we find one of our skills causing a fault" (the step that produced the fault is rewritten, never a line added beside it).
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-walked-doorway-decisions.md, carry on; never wait. Change no other file than those you own. Work on the branch cloud/walked-doorway and open one pull request into main. Have a reader subagent of your own read the change with no reasons given, and cure what it finds.

## Item
`kits/core/lite/walked.py` of the kit repository walks the DRAWN surfaces, then asks whether each walked point has a solid under it. A doorway whose floor is solid but not drawn is a gap in what is drawn: the walk ends there or goes round it, and nothing is said. Ysan's hall had one; the kit's cure is commit b2235483: read it first.
1. In the kit repository, on a branch `build/walked-doorway` you make from its main: a fourth fault in walked.py. Over every place where a person can stand on a SOLID (flood the solids' tops from the same seeds, with the same step and headroom) something is drawn within the skin of that top, or the ground carries it. A solid with nothing drawn over it, wide enough for a foot and joined to the walk, is a floor nobody can see. A solid set a little inside or under its stone, a sill, a kerb, a solid over the head and the game's own ground under a road are not faults: run the check on every export the kit repository holds and look at each row it reports; a false one is cured in the check, a true one is listed.
2. It runs in `check` (before an export) and in the command on the last export, with the words of the other faults: what, how many points, one place.
3. A test with a made-up doorway of each kind: drawn and solid; solid, not drawn; drawn, not solid.
4. The general case: does `python -m tools.kits.economy.walked` in this repository, which walks a built place, see the same fault? If not, the same check there.
5. The principle into the skill that owns the step: the kit repository's own rules for whoever builds a room or a doorway, and in this repository the step of place-kit-finish that runs the walk check (it says what the check finds). Rewrite the step, add no history.

## Files you own
in the kit repository: kits/core/lite/walked.py, tests/test_lite_walked.py and its rules file that owns room building; here: tools/kits/economy/walked.py, tools/tests/test_kit_ground_walked.py, .claude/skills/place-kit-intake/SKILL.md (the walk check alone), docs/briefs/cloud-walked-doorway-decisions.md.

## Checks
pytest on the test files above; make land GATE_BASE=origin/main.

## Done means
The three made-up doorways give the right answer; the hall of Ysan before b2235483, if its export can be had from the branch's history, is reported and the hall after it is not; the true findings over every export are in the decisions file with the kit and the piece, for the sessions that own those kits. One pull request in each repository, each naming the other.
