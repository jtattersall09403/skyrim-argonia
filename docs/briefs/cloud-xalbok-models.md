# Cloud brief: the eleven models of Xal-Bok

Two repositories stand side by side: codex-city-kit-builder, where you work, and skyrim-argonia, which you only read. You have no game files and no play machine. Decide from the files, write each decision with its reason in `docs/identities/xal-bok/decisions.md` of the kit repository, and carry on. Never wait for anybody.

## Read first, whole, and obey
In skyrim-argonia: CLAUDE.md; newworld/proposals/issue-169/kit-parts.md (what each model starts from, with measured sizes); newworld/proposals/issue-169/paper/xalbok/design.md and plan.json; newworld/proposals/issue-169/owed-place.md, section 2; docs/design/skyrim-asset-methods.md; docs/rulings-for-current-work.md, the sections for every agent and for kits; the skill place-kit-session. In the kit repository: its README and agent notes, docs/identities/next-session.md, the handover of the xanmeer lane and the USE.md of each kit that kit-parts.md names.

## His words
- "Fal is topped up, for the work on the new Xanmeer dungeon. Use it sensibly." (2 January 2027)
- "Codex has finished a couple of relevant ones" (the kits, 2 January 2027), and of the earlier kit work: "Next session should pick up the kit work from wherever codex gets to."
- "kits should never be developed exclusively for one place ... always be reusable and recombinable" (1 January 2027)

## The work, in this order
1. A layer for each model in the writer (`kits/core/lite/nif.cpp` and `nif.py`), since the lining is moving scenery (layer 2) and every model is written as fixed today. A test reads it back from the file.
2. The lining (number 2), whole with its corner, its slots and its spout panel: every dungeon uses it.
3. The far door (5), the bowl (4), the tablet slab with its five drawings (9), the raft with post, ropes and knot (3).
4. The serpent (1), in parts of one frame, so that the three placings share them; the clay whole, cracked and broken (8).
5. The nine warriors (10), the picture floor (7), the nest (6), the maul's head (11).

Each part goes into the kit that kit-parts.md says, for its general case: sizes, states and drawings are arguments, and Xal-Bok is one call of them. Each state of a moving thing (up and down, arm out and in, whole and broken, level, leaning and tipped) is a model of its own on one origin, with its solid turned with it. What stands in kit-parts.md as a held piece is used as held: say where it goes, and make nothing in its place. The sizes of held pieces are in the kit repository (`kits/core/furnish/measures.jsonl`, `held.json`) and in kit-parts.md.

The maul's head is a weapon that the player takes and fights with: it is made on a held mace's measures and grip, as kit-parts.md gives them, and works as that mace does. Whatever else looks as if it could be picked up is an item to take, so say so in its row.

## Limits
- The kit repository is public. No game or mod file, and no picture or shape of one, goes into it, and neither does anything of the owner's own: no name, no address, no private link.
- Fal is for these eleven models alone: a few studies for what has to be drawn or carved (the serpent, the warriors, the picture floor), and a sculpt only where the kit's own cutting can't give the shape, with the cost read before each job. The studies that the xanmeer lane already has come first. A study is made once and never again in a loop. Each job goes with its cost into `docs/identities/xal-bok/spend.md` as it is made: the lead watches the whole spend there.
- The look comes first, then the cost brought to Skyrim's own by its methods. No long bake runs.
- Other kit work stays paused: nothing beyond these parts and what they need in the shared code.

## The bar, and how it is measured
95, by the kit repository's own scenes and its own fresh reader, in rooms laid out at the sizes of plan.json: the well with the serpent, the far door, the hatching hall with bowl and warriors, the raft room, the gallery with the picture floor, the yard's mouth with the clay. A scene that has passed isn't gone over again. Push at least every 20 minutes on the branch kits/id-xal-bok, started from the repository's main. The register carries each kit's score.

## Done means
All eleven are made or extended and exported with every state, each with its size, triangles, layer and solid in `docs/identities/xal-bok/handover.md`; the export branch is pushed; the scenes are at 95; the kit repository's tests pass; and the work is on that repository's main, put there by you, in parts as each group of the order passes ("You have my go ahead to get everything on main any time", 1 January 2027). The pull request ends with the comment `Finished: nothing owed`.
