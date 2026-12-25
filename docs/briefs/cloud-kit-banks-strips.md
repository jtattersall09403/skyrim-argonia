# Cloud brief: the ground tool never sinks shore it has just worn down

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/what-your-change-is-tested-on.md; .claude/skills/README.md; .claude/skills/place-kit-intake/SKILL.md. The owner, chat, 2026-12-23: "consider if there is a general case to fix across other kits or reusable codebases, and/or a general principle to add to/update in the relevant skills". The owner, 2026-12-11: "We must do this every time we find one of our skills causing a fault" (the step that produced the fault is rewritten, never a line added beside it).
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-kit-banks-strips-decisions.md, carry on; never wait. Change no other file than those you own. Work on the branch cloud/kit-banks-strips and open one pull request into main. Have a reader subagent of your own read the change with no reasons given, and cure what it finds.

## Item
`python -m tools.places.kit_banks` works in rounds: `worn` wears a crest of shore down to dry ground at 8 units, then `slivers` takes a thin strip of low land under the water where OUR change made it. A round's own wearing counts as our change (`ours | (D + step != 0)`), so `slivers` sinks ground that was the province's own and that `worn` lowered a moment before. Measured: Ysan cell 54,32, vertex 3,2 went from 80 to -40. `draft check --only land` then says "moves the ground across the waterline" (tools/places/draft/check.py, section 8). It was set by hand to stay dry; running `--write` again may sink it. Gideon has 15 vertices of the same kind.
1. In the tool: ground that stands dry with none of our rows on it (the province's own, before any change of ours) is never taken under the water by any step, this run's or an earlier one's. A strip our own changes RAISED out of the water still goes back under. Where `worn` would leave a strip `slivers` may not take, `worn` leaves it another way (less lowered, or graded with its neighbours): no crest and no strip is left, and nothing crosses the waterline.
2. The tool judges its own result by the very rule of the draft check before it writes (one shared function, used by both, not two copies), and writes nothing that breaks it.
3. The exception in the draft check: section 8 lets every row whose `why` is `kit_banks.WHY` cross the waterline at a kit place. Read why (git log -S), and narrow it to what is still needed once 1 is in, so the check sees this fault at every place made from a kit.
4. The general case: `kit_land.lowered`, `kit_spikes.lowered`, `kit_ends`: does any of them take dry ground of the province under water, or raise its water dry? Prove each by a test, cure what does.
5. With `tools/cloud_data/land/<place>.npz` (the branch cloud/land-window reads it; main does once that is merged) list, for every place with such a file, the vertices already written that cross the waterline: place, cell, vertex, from, to, in the decisions file. Gideon's 15 should be among them. Change no place file: the lanes that own the places do.

## Files you own
tools/places/kit_banks.py, tools/places/kit_land.py, tools/places/kit_spikes.py, tools/places/kit_ends.py, tools/places/draft/check.py (section 8 alone), their tests in tools/tests, .claude/skills/place-kit-intake/SKILL.md (the ground step), docs/briefs/cloud-kit-banks-strips-decisions.md.

## Checks
pytest on the test files above; make land GATE_BASE=origin/main.

## Done means
A made-up shore with a crest that wears to a strip: main's tool sinks it, yours leaves none under water, no crest and no strip. A strip our own rows raised still goes under. A second run of `--write` changes nothing. The shared rule has its own test. The build machine then runs Gideon, Giovesse and Ysan.
