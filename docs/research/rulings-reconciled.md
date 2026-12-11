# Your rulings, one rule per subject

On 2026-12-08 you asked for every ruling you later changed to become one rule, so agents are not confused by old
text standing beside new. This is what was done. Each subject now has one row in the rulings index
(`docs/rulings-index.jsonl`, which went from 449 rows to 360); the older rows were folded into it, with your words and
their trigger words kept, and the old text was deleted from the files that said it (`docs/owner-rulings.md`,
`story/design/owner-bar.md`, CLAUDE.md, the decisions and the skills). Git keeps the history.

## The three urgent subjects

| Subject | The one rule | Its row | Rows folded in or deleted |
|---|---|---|---|
| Nordic | A building we carry keeps the doors and pieces its maker gave it, where the maker put them, Nordic or not. What we add or write ourselves has nothing Nordic in it. A loose Nordic piece in a carried place (a fur bed, a lamp) is kept when nearly fine, or given the Tropical Skyrim version or an easy swap; nothing is replaced laboriously. | A-nordic | A-nordic-case-by-case, A-owner-judges-look, A-two-hundred-one-setting, B-nordic-source-pieces-accepted, B-stack-includes-soulslike-nordic, E-no-nordic; the lead's dwelling-door call (L-dwelling-entrance-hut-door-on-back-wall) deleted |
| The loop | Fix everything; then put everything on the play machine in one update; then walk everything in one session, keeping each card open or marking it done; then repeat. The play machine is off between. No early or partial update, no tool refuses an update, and the closing steps (the far landscape and the rest) come only once everything is confirmed done. | W-play-machine-off-until-full-update | F-update-play-machine-one-command, D-walk-loop-per-place, A-closing-walk-only-if-needed, F-lod-last |
| Status comments | None on your issues; only confirmations of your points, checks and calls. The `--status` command is gone from the inbox tool. | D-no-status-comments | (the inbox tool's own asks for a status) |

## Other subjects

| Subject | The one rule | Its row | Rows folded in or deleted |
|---|---|---|---|
| Checks in the game | Agents check by reading the game's files; what only the game shows, an agent checks by walking it by hand; only feel, sound or taste comes to you. | D-agents-do-owner-walk-checks | F-owner-tests-in-game, A-agents-verify-by-reading, D-walks-cover-every-place, A-light-process-test-few; the superseded "walks are his alone" row |
| The walk session | One session after each update checks every card from one list: new-game cards together, then place by place, then each owed quest from its own start state set by console. | W-one-session-checks-everything | D-walk-each-quest-alone, D-walk-only-owed-quests, A-walk-until-clean |
| Passing a block | A walk passes a block by console, writes down how, and checks the rest; a forced look proves nothing. | D-walk-whole-quest-force-past-blocks | D-place-walk-force-past-blocks |
| Hand-driven checks | No scripted or bulk still runs in any check. | D-hand-driven-checks-no-blind-scripts | F-hand-driven-checks, D-experiment-hand-checks-never-gate |
| What a walk writes down | A walk checks whether the work it walks was done properly and writes down every fault of that work, blocking or not; each reopens the card it came from. A new card only for something very clearly broken that belongs to no older work. (Settled by you on 2026-12-08.) | F-burn-down-known-work | S-walks-burn-down-not-new-faults; the fault part of D-walk-whole-quest-force-past-blocks |
| Proving blocks | The quest walk proves its blocks; a proving-ground station is made only to narrow down a fault. | S-quest-walk-is-the-block-proof | A-no-proving-ground-moves, C-quests-only-from-proven-blocks, S-proving-ground-walk-is-block-proof |
| A test that went red | Whoever fixes it also writes the line in the skill that would have prevented it. | F-know-the-tests-up-front | (your ruling of 2026-12-08 added to it) |
| AWS money | $150 a month is a target, not a stop, until this work is done. | A-aws-150-is-a-target-until-118-done | B-aws-limit |
| Names | Everyone is named except guards: "Helstrom Guard" in a town or city, "Unbound Guard" or "Naga guard" at a camp; a watch leader and anyone a quest names keep their names. | D-everyone-named-but-guards | E-guards-unnamed, D-guards-unnamed-called-guard, D-place-guard-names-towns-only |
| Keep and hold | Only literal; lint B31 and B32 point at every use. | E-keep-only-literal | E-hold-only-literal, E-overused-hold-keep, E-keeps-in-find-lines, E-keeps-a-charge-lint |
| Directions | Landmark routes in words, no paces anywhere, a compass point only as a broad brushstroke; checked on paper, never walked in the game; a send may give only the travel route where the line says why (the first trip to Helstrom). | S-directions-no-paces-compass-broad, S-directions-never-walked-in-game, S-directions-complete-without-markers | B-directions-by-landmarks, E-directions-landmarks, S-directions-checked-by-agents, S-helstrom-first-by-rootworm |
| Line length | Responses of one or two subtitle lines, whole sentences packed to 120 characters, none over 150. | B-responses-packed-to-measure | B-answer-one-or-two-lines-a-response, B-responses-a-couple-of-lines |
| Your issues | Checks and calls go on the issue they come from; your points are acknowledged there as items and confirmed once, at the close, one comment per issue. | C-owner-issues-items-confirmed-at-close | A-issue-per-owner-check, C-reply-on-the-owners-issue |
| Studio notes | Acted on at once over your open session; never wait for your Save. | F-never-hold-on-owner | A-notes-actioned-never-wait-save, B-studio-notes-batched |
| Populations | Counted from Skyrim's places of the same kind. | D-populations-rebased-on-skyrim | B-population-matches-source |
| Studio grass | The studio draws grass as the game does. | D-studio-draws-game-grass | A-viewer-no-grass |
| Trade signs | Held, sourced or made cell by cell; made marks by Fal from the held piece. | C-trade-signs-by-fal-with-held-reference | C-no-trade-sign-made-only-held |
| Clawed hide banner | The hunters' and trappers' trade banner. | A-mod-banners-replaced-levy-is-the-rulers | D-clawed-banner-elders-house-only |
| Faction names | Yours and final; any new one researched and grounded in the lore. | E-faction-names-grounded | B-faction-names-lore-grounded |
| Agents and batches | Nothing known sits with nobody on it; one agent per set of tasks that belong together (a place, the quests, the talk, the process), given the whole set to order itself; new cards of its kind go to it. | A-no-idle-known-work-parallel-by-measure | (your ruling of 2026-12-08 joined to it) |
| Black Marsh & Valenwood as a source | Where a piece is used in another mod, how and where it is used comes from that mod first; Black Marsh & Valenwood only when no other mod uses it. | A-bmv-last-source | (new, 2026-12-08; read with the Nordic rule) |
| Code review | Done by review lanes; the lead keeps the skills current from it. | B-lead-reviews-code-itself | (rule rewritten to your later word that day) |
| Pure repeats | One row each for: nothing levelled, redrafts, lore checked first, quest skills and two ways through, the Morrowind ceiling, who can die, choices, factions, the not-bureaucratic feel, story grown from the world, ordinary rewards, journals, joining a faction, Morrowind dialogue, always-hostile people, magic, mods with AI terms, not-checked-in-game, plain English, writing rules, personification, two nouns butted together, "but" and "nobody", deliverable promises, true of the built world, non-hostile offers, terse returns | the surviving row of each | 40 rows that said the same thing twice |

The skill place-doors now says a building's own door leaf stays where its maker put it, Nordic or not; the consistency
check that asked for Nordic pieces to be replaced was removed.
