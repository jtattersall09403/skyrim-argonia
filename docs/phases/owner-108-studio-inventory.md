# Owner #108, row C18: everything left in the studio on the drafted places

The owner's words (comment on #108, 2026-11-29): "Also on places: action all the notes and everything on drafted
places from the studio". He asked for every note to be actioned, so his unsent notes are answered too, each closed
with `notes done --asked "#108"`. Each item below: what he asked, its state when the inventory was made, and what was
done (with its commit). The lines for his issues are in [owner-108-studio-replies](owner-108-studio-replies.md).

## State note (current truth, for a compaction)

- Lane worktree: `.claude/worktrees/agent-a3c81f0cdc9cbc63c`, branch `c18-swap` (from origin/main after C18 landed).
- Machine: heavy steps only through `~/.argonia/bin/heavy`; look calls batched by
  `~/.argonia/scratch/c18/batch.sh <name> <calls file>`, the daemon kept up while one place is worked.
- C18 landed. The second pass (swaps, interiors, leftovers, the held browser test) is committed place by place;
  the five places' builds and checks run last (job c18-builds).

## Where things were looked for

- Notes: every place's `edits/notes.jsonl` (16 notes; 6 at Ashgate answered and closed, 10 unsent and open).
- Notes on changes (g-notes) in the owner's autosaves (`out/places/autosave/`) and named saves (`edits/*.json`).
- What his sessions make that the committed draft did not yet hold (his replay compared with the draft alone).
- Studio flags: items marked Not allowed (the stock panel's rule), the handover tool per place (built check
  current, stock reach, ways owed, notes), the story needs not yet judged (none at any place).
- His issues #84, #85, #86, #87, #88, #90, #92 (no comment of his: only the agents' updates), #60 (closed, answered),
  #96 (closed, answered), #106 and #107 (the weir save held for allowance; released by #108).

## Tools mended on the way

| Fault | Fix | Commit |
|---|---|---|
| King of the Murkmire's trees drew as shards in the studio (TF-n1, JV-n1, JV-g1, JV-g2): the light model thinned the alpha-cut leaf, vine and moss cards | those cards kept whole at every level; the light model's own cache name | a8b2970fe |
| A pen or mouse press on a quest thing went to the lasso: quest things could not be picked or dragged with the Select tool (RS-g1, TF-n3) | the press picks and drags the quest thing | a8b2970fe |
| His hand-moved world tree, moved again by an answer to his note, stopped his session loading (a clear of a plant already cleared) | replays as no change for that note (edits.py and the studio's mirror) | 88d2dd745 |
| `look op` sent a room's row from his session to the exterior | a raw op keeps the space it names | 343b48459, 552cdfe5b |
| A swap was a remove and an add under a new id: his open session's moves of the old row would stop it loading, and every bed had to be re-pointed | a swap is one move of the row that changes its base; the row keeps its id | 140be6e99, 5efad2f7d |
| A session's swapped piece was not drawn until the place files were committed | its new base is sent to the page like an added piece's | 75b6cca57 |
| `probe --all` held a hanging piece by any box round its top (a tree's crown): a rope ending in the air passed | held only by a mesh at its top | 098264e28 |
| Karsh-Naal's Naga spear, tribal boots and bracers marked Not allowed (the Forsworn keyword KotM gives them) | an item is judged by its own key, so a piece filed under its true material passes | 5584b594f |
| The interiors check named a door in its own doorway, and a piece swapped back to the source's as the hand's | both read as the source's arrangement | e401e8b33, bb743eedb |
| The quest-thing pick under the Select tool was proved only by a browser test over the suite's cap | its own module with a node test; the held browser test removed | c95408c74 |

## Reed-Sill Weir (outpost-m11-m63), issue #84

| Item | What he asked | State found | Done |
|---|---|---|---|
| RS-g1 | Save "For agents to fix weir from", g1: cannot see the young crocodile or move it | unanswered; held by #106/#107, released by #108 | the pen fault fixed; the crocodile in the shallows below the moved weir; Sithis' beard on the walk's bank end (d69b2b1c8) |
| RS-g2 | crocodiles, weir and moss far enough from the camp not to fight its people | unanswered | both crocodiles and both mudcrabs 40 m and more from every bed, tent and work spot (d69b2b1c8) |
| RS-g3 | the whole weir lot further along the water, tidy, the lying trunks too, a couple of clumps of moss in the middle | his 218 ops left it part-moved | the weir, log walk, basket, spawner, sack, reeds, offal stones and three trunks moved together down the pool to its south bank; two clumps of moss, eight taken off; his session replays with no conflict (d69b2b1c8). Looked at: from above, in section, from the camp at eye level |

## Teel-Fen Weir (outpost-m6-m66), issue #87

| Item | What he asked | State found | Done |
|---|---|---|---|
| TF-n1 | Cut-up, shard-like KotM tree: real or the studio? | unsent, open | the studio's fault, fixed (a8b2970fe); answered |
| TF-n2 | The evidence chest is unstocked: intentional? | unsent, open | yes: the Owing's evidence chest, empty as Skyrim's are, under the ground; answered, nothing changed |
| TF-n3 | Cannot select quest things; put the sap-takers and note round the new hide; reeds to the east; sneak past or shoot | unsent, open | pen fault fixed; his hide move never reached the build machine (no autosave of Teel-Fen is held: only the needs warnings he passed were logged), so the hide stands where it was; sap-takers south of the hide 10 to 13 m from the note, facing away; six reed clumps on the creek's edge east of them (dbbc26c4f); answered |
| TF-n4 | The Hist does not look sick | answered, closed | lane sick-hist (row C6) gave it its sick twin and fouled pool; this row gave the sick state a little ground of its own: two withered grey shrubs and three clumps of dry grey grass round its foot (held Dragonborn pieces, on the sick state only) |
| TF-gear | Gear marked Not allowed | flag | lane weir-gear (row C8) |

## Karsh-Naal Camp (tribal-camp-m2-m68), issue #85

| Item | What he asked | State found | Done |
|---|---|---|---|
| KN-n1 | The ruin's corner missing its floor and sides | unsent, open | the ruin top's fourth corner piece laid as its three others (791c1ffb4); answered |
| KN-n2 | Cliff rock with its hollow back to the water | unsent, open | a turn and a back-to-back twin tried and rejected (more hollow showed); the shell taken away and two closed boulders laid in its place (b84a06f44); answered |
| KN-gear | Naga spear, tribal boots and bracers marked Not allowed (the Forsworn keyword their mod gives them) | flag | the not-allowed rule is lane weir-gear's (rows C8, C16) |

## Helstrom (helstrom), issue #90

| Item | What he asked | State found | Done |
|---|---|---|---|
| HS-n1 | A rope sconce hangs from nothing: check all such things and fix | unsent, open | all 282 hanging pieces measured on their meshes: 28 of 88 rope sconces and two lone lanterns hung from nothing, taken away with their lanterns and lights (27927a7be, 9db7a6d9d); answered |
| HS-ways | One owed way blocker (handover) | flag | rows C12 and C13, the city lane after this one |
| HS-autosave | His autosave of 2026-11-10 | empty | nothing |
| HS-variant | helstrom@clustered: two proof notes of an agent's finalise test | not his | nothing |

## Jal-Veesa (jal-veesa), issue #88

| Item | What he asked | State found | Done |
|---|---|---|---|
| JV-n1, g1, g2 | Cut-up trees; he removed two Palmoke trees for it | unsent / his autosave | the studio fault fixed; his removals stay his (said in the reply) |
| JV-n2, g3 | Why the elder has a bed roll and a bed; the bed roll clipped the wall | unsent / his autosave | the mat is the record's free bed; his move delivered on the draft (6f46cb692); answered |
| JV-n3 | Does it have traders or services? | unsent, open | answered from what is built (four services and the Hist's blessing) |
| JV-hist | The dead and sick Hist | lane sick-hist | nothing here |

## Ashgate Landing (outpost-m13-m65), issue #86

| Item | What he asked | State found | Done |
|---|---|---|---|
| AL-n1..n6 | Notes of 22 and 24 November | answered and closed; replies checked against the files | nothing more |
| AL-g2..g13 | Notes on his changes | answered on 24 November (#96) | replay: no conflict |
| AL-g14 | Gangplank to his taste | an add he removed again: nothing owed | nothing |
| AL-g15, g16 | A light below its lantern; a tree intersecting another, hovering | his fixes, not on the draft alone | delivered as answers (f9a7212ef); looked at |
| AL-final | His save "ready-to-finalise" | waits for his finalise | his alone; nothing waits on it |

## Waiting for his finalise (the lessons chain)

The place-lessons chain runs on a finalised save. Waiting: Ashgate's "ready-to-finalise" (g2 to g16), Reed-Sill's
"For agents to fix weir from" (g1 to g3), Jal-Veesa's autosave (g1 to g3). Drawing lessons before finalise is row C7
(lane studio-fixes). Nothing of this row waits on it.

## The swap pass on every drafted place (row C9, asked by the lead), and their interiors

Each kind of swap was judged once per base and space, looked at, and applied with `--same`; a held piece that did
not sit cleanly after one adjustment took the source's own piece back (the owner's rule: an easy swap, never a
laborious one). Every swapped piece keeps its id, so beds people sleep in and his open sessions stay right; his
sessions at Reed-Sill Weir, Ashgate Landing and Jal-Veesa replay with no conflict.

| Place | Swapped | Kept as the source's, and why |
|---|---|---|
| Karsh-Naal Camp | 3 fur bedrolls to CampNewZainab's cloth sleeping mats; every longhouse bed to the same cloth mat on its low frame (the Orcish beds and every held Argonian bed have fur covers; the couple's alcove has two mats, Hesseth re-pointed to the second); 8 Orcish chairs to rustic chairs, the 2 long tables to KotM's table; the cellar's candle lantern to KotM's woven lantern, its Orcish chair to a rustic chair | the longhouse's shelves (forty things on their boards), dressers and end tables (its alcoves), round and square tables and 1 chair: no held piece sat cleanly after one adjustment; the Orcish longhouse shell itself; the cellar's wedged crate taken away |
| Reed-Sill Weir | 6 fur bedrolls to cloth sleeping mats; the one at the water's edge moved up onto the dry bank west of the fish rack, at the ground's height; Heeta-daro's mat out from between the scaffold's posts (its frame cut her a pocket of the walking mesh) to the bank beside it | the Black Marsh tents |
| Teel-Fen Weir | 3 fur bedrolls to cloth sleeping mats; the Owing's mat moved along the Hist walkway off its door's arrival point | nothing else foreign |
| Jal-Veesa | 2 fur bedrolls (the elders' guest mat too) to cloth sleeping mats; every bed (KotM's fur-covered plank and rustic beds) to our graded fur-free beds by the household's wealth band: middle-band people a plank or rustic log bed with a cloth cover, the poorer ones the bare frame; the Alten bunkhouse's candle lantern to KotM's woven lantern | the dockmaster's two candle lanterns: the woven lantern is twice as wide and cut the cupboard, bed and wall |
| Ashgate Landing | 12 fur bedrolls to Dunmer cloth sleeping mats; 5 candle lanterns to Baan Malur's Dunmer paper lanterns, lights kept; the hold's Nordic bed and the last two Nordic beds (the landing's and the barge cook's) to cloth sleeping mats (the Dunmer bed tried first has a fur cover); Dralin Uveran keeps his Solstheim hammock | the Imperial tents, barge and candelabra: right for a Dunmer gang-master's trade camp |

Interiors: no place has buildings sharing one carried interior, and `interiors alike` finds no near-copies at any
of the five, so no room needed another carried plan. `interiors check` is clean in every room: the Karsh-Naal
longhouse as settled above, its cellar's wedged crate taken away, the Ashgate hut's bench set clear of its shelf and
table. The doorways the check named at Jal-Veesa were each door sitting in its own frame, a false finding the check
no longer makes.

Helstrom is left out of this lane's swap pass: its swap pass, streets, loose houses and ways in (C12, C13) go to a
dedicated Helstrom agent. What that agent should know from this row:

- 28 floating rope sconces and two lone candle lanterns are gone with their lights (27927a7be, 9db7a6d9d). The 60
  rope sconces left (RuinsSconceRopeShort, a Nordic ruin's ceiling rope with two CandleLanternwithCandle01) hang from
  tree limbs; they are swap candidates (rope-hung cage lanterns, woven or paper lanterns), each keeping its light.
- The measure used: each hanging piece's hang point (`shape.Posed.hang_point`) against every other piece's mesh
  points above it; held when a mesh point lies within 40 units across and from 20 below to 60 above the hang point.
  `probe --all` now reports a hanging piece with nothing over its top by this measure.
- The handover tool names one owed way blocker at Helstrom (rows C12, C13).
- His autosave of Helstrom is empty; his one note (n1) is answered and closed.

Checks, fresh builds on main's tools (1911053c8): each of the five is 16 of 17 green; the one red is navmesh "the
place's join" (the join that fits a place's mesh into the world's shatters one record into many), measured and being
fixed at the join by the audit's lane; each place needs only a rebuild at the final build once it lands.

Tools mended on the way: a swap keeps the piece's id (one ref.move); the session draws a swapped base at once; a
move's after tile follows the thing to its new spot; `probe --all` reports a hanging piece with nothing over its top;
the check's overlap rule lets two things on quest-state parents that no state shows together stand in each other
(the sick and healed sap pools); `interiors check` passes a door in its own frame and a piece swapped back; filed
Black Marsh items pass whatever keyword they carry (the Naga spear, boots and bracers); the plugin is written from
the tree's own places; the held browser test is a node test (select_press); `check` takes several places in one load.

## Other lanes' rows, left alone

Teel-Fen Weir's gear and everyone's clothing (weir-gear), the sick and dead Hist at Jal-Veesa and Teel-Fen
(sick-hist), routines and locks (routines), Helstrom's streets, loose houses and ways in (C12, C13).
