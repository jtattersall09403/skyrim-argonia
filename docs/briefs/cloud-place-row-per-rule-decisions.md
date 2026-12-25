# The draft check's rules one by one: what was decided, and why

The brief is [cloud-place-row-per-rule](cloud-place-row-per-rule.md); the code is `tools/places/draft/rulerows.py`,
`tools/places/draft/check.py`, `tools/places/draft/srcnav.py` and `kept_exterior_navmesh` in `tools/places/build.py`; the
tests are `tools/tests/test_places_draft_rules.py` and `tools/tests/test_srcnav.py`.

## The rules

1. **The machinery is a new file, `rulerows.py`.** `rowcache.py` is not on the brief's list of files, and an edit of it
   makes every kept row of every tool again. It is used as it stands.
2. **A shared input's reads count for every rule that asks for it.** The second rule to ask opens no file, so its row would
   otherwise stand whatever changed. The reads and the code are recorded as the input is made and handed on with it.
3. **So do files read behind a table of a module** (a parsed bundle, the catalogue's index, a place's files). With one row
   this could not go wrong; with one a rule, the second rule to use the table opened nothing. Who was running at each read
   is remembered, and a rule that leans on such a function takes its reads too. This can only add to a key.
4. **A rule takes another's answer by value.** The people's rules take the beds, the rooms' names and the evening rooms; the
   "unwanted pieces" rule takes the place's line of the record. An answer worked out again that is the same stops there.
5. **The people's rules are kept as well.** They ran every time and asked for the source, the ground and the bases, so
   "nothing changed makes no shared input" could not hold with them as they were.
6. **Three rules run every time:** the two that split the doors' and arrivals' findings into owed and failing ask git what
   the change moved, and the worn gear has its own cache by the size and time of the player's plugins. None makes an input.
7. **The doors' row leaves out the plants, but for three places where one counts**: over a door that lies flat (which floor
   is topmost there), at the seat where a carried building's maker hangs its leaf (a piece there closes it), and a plant
   whose own name says it is a leaf. Where those are is worked out from the other rows, and kept. A test holds the row to each.
8. **Whether a file of the place is there is asked without opening it**, which no record shows. The names in the place's
   folders are part of every row, so a new `*_owed.jsonl` is seen; it makes every rule read again, once.
9. **What a tool keeps by size and time is named by hand** in two rules: every source's rows (`scales`) and the kits' models
   (the street blocks, the kit's lights).
10. **What the machine's admission reads is no input** (`heavy_lock`), as `rowcache.py` already says of its code.
    `rowcache` also tries once a process whether the bytecode shows that a function has run. Tried first inside a row it
    could answer wrongly and leave code that ran out of a key, so the rules make it try before any row.
11. **The measures line is filled from kept rows.** It was printed empty whenever the old row stood.
12. **`--only` asks the same rows**, except where the lane check gives it single rows or rooms: those still read just those
    pieces, and seats are picked out of the kept row.

## The walking mesh

13. **`place_carry` is cut in two.** `carry_inputs` reads the place and keeps what the mesh takes of it; `place_carry` works
    from that alone. A source piece that stands where it was laid says nothing, so a base swapped in place keeps the mesh, as
    the old code never read it either. The first half runs at each build: one scene, no shape posed.
14. **A model counts by its converted mesh** (`piecekeep.mesh_key`), which the old key did not hold.
15. **The row's function is its own, outside `_plan_place`**, so an edit of the planner no longer makes every mesh again.

## What it does not see

- `doors.written_back` asks git what `origin/main` holds. The doors' row stands when main alone moves, as the old row did; a
  door row that changes here reads it again.
- A bundle, a model archive or a setting that appears where a rule only asked whether it exists, outside the place's folder.
  This was so before.

## Owed to the build machine

- `ARGONIA_ROWCACHE_VERIFY=1` at outpost-m13-m65, kept against fresh.
- The processor time there after one plant moved and after a space in one person's talk (54.6 s and 56.3 s before), with
  nothing changed (6 s before), and of a first check with nothing kept: each rule read again costs about 0.04 s of
  bookkeeping on the made-up place.
- A build of helstrom, jal-veesa, outpost-m13-m65 and proving-ground: the mesh once (its key is new), then not after a plant.
