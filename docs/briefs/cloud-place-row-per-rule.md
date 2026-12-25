# Cloud brief: the draft check keeps a place's rules one by one, and a carried place's walking mesh reads only what it walks on

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/staleness.md; docs/design/what-your-change-is-tested-on.md; the module docstrings of tools/cloud_inputs.py and tools/places/draft/rowcache.py. The owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible". The owner, chat, 2026-12-25: "so things don't queue for the build machine unless they absolutely have to".
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-place-row-per-rule-decisions.md, carry on; never wait. Work on the branch cloud/place-row-per-rule and open one pull request into main.

## Item 1
`tools/places/draft/check.py` `_place_rows` keeps everything the draft check says of a place as a whole in ONE kept row (`_check(place, bundles, places, None, "place")`). One plant moved at outpost-m13-m65 costs 54.6 s of processor against 6 with nothing changed; a space added to one person's talk costs 56.3, most of it doors (19.3), obvious (4.8) and units (2.5), none of which reads talk.
Keep each rule's findings as a row of its own through `rowcache`, so that a rule is read again only when a file it read or a function it ran has changed. Shared inputs (the scene, the bases, the spaces as built) are made lazily, once a run, by the first rule that asks, and never by a rule whose row stands: with nothing changed, none is made. The findings come out in the same order with the same words. `--only` runs the same rows.

## Item 2
`tools/places/build.py` near line 2603: a source-carried place's outdoor walking mesh calls `srcnav.place_carry(pid, places)`, which reads the whole place, so at helstrom, jal-veesa, outpost-m13-m65 and proving-ground any change of the place makes the mesh again (about 124 of the 146.8 s of a build after one plant moved). Give the kept mesh row only what `place_carry` takes from the place: its one transform, its zones, the rows a walker meets. Where a field of a row is not read, it is not in the key.

## Files you own
tools/places/draft/check.py, tools/places/draft/srcnav.py, the mesh row's function in tools/places/build.py, their tests, docs/design/staleness.md (their rows), docs/briefs/cloud-place-row-per-rule-decisions.md.

## Checks
pytest on the test files of those modules; make land GATE_BASE=origin/main.

## Done means
Tests with a made-up place: a change of a talk file reads no rule but those that read talk; a moved plant leaves the doors' row standing; nothing changed makes no shared input; the findings of a whole check equal those of the check before the change, order and words. For item 2: a moved plant that no walker meets keeps the mesh row; a moved wall makes it again. The build machine then compares kept against fresh with ARGONIA_ROWCACHE_VERIFY=1 at outpost-m13-m65.
