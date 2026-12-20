---
name: place-interiors
description: A place's insides furnished and dressed, for every kind of interior the game holds (a home, a shop, a court, a temple, a ship, a wreck, a ruin, a Xanmeer, a mine, a lair, a cavern nobody built) - the whole place planned first, then each room, the held pieces that fit it found, image studies made as inspiration, the room designed from held pieces, every thing placed by the finder verbs, the stills read tile by tile and beside the studies, looped until clean. Routes to one reference per family of kinds for what differs. Use when any interior is furnished, refurnished or dressed, a wall reads as one colour, a seat or idle spot is wanted, or an invisible wall is judged.
---

# Furnishing and dressing an interior

Step 9b of the place path ([place-system](../place-system/SKILL.md)). This skill owns the loop that furnishes any
interior and the rules for how a thing is set. It relies on, and never repeats:

- [what goes in a room](../../../docs/design/room-programme.md): the whole-place questions, the census, the
  hierarchy, whose culture a room is, the plan's form;
- `place-rooms` and `place-kit-rooms`: the rooms' shells, doors and which cells make one place;
- `place-look`, Placing a thing: every placing verb and its exact syntax;
- `place-light` for light and fire, `place-stock` for what containers and traders hold, `place-signs` for banners
  and signs, `place-people` for who uses each room, `place-story` for quest things.

## The families

Every kind of interior the records hold is in [interior kinds](../../../docs/design/interior-kinds.md)
(`python -m tools.places.interior_kinds --write` keeps it true), each in one family. Read the family's reference
before the whole-place plan; it says only what differs for that family. Nothing in this page assumes a hearth, a
bed, a table or a household.

| Family | Reference |
|---|---|
| Lived in: homes from a hovel to a great house, shelters | [lived-in](references/lived-in.md) |
| Trade and service: shops, inns, smithies, works, offices, sick houses, bath houses, stations | [trade-and-service](references/trade-and-service.md) |
| Rule, law and faith: halls of rule, courts, jails, guild and faction houses, temples, Hist sanctums, forts held and posts | [rule-law-and-faith](references/rule-law-and-faith.md) |
| Ships and wrecks | [ships-and-wrecks](references/ships-and-wrecks.md) |
| Ruins and delves: Xanmeer, Ayleid, Kothringi, Imperial forts, plantations, tombs, mines, sunken villages | [ruins-and-delves](references/ruins-and-delves.md) |
| Hostile lairs: dens, pirates' nests, raiders' and cult hideouts | [hostile-lairs](references/hostile-lairs.md) |
| Natural caverns: root caverns, flooded caves, warrens, beast lairs | [natural-caverns](references/natural-caverns.md) |

How each thing is set once it is chosen (one set and band, things by something, gravity, soft and hard, scale,
walkable, the check), walls of one colour, where people spend the day, point sounds and collision boxes:
[setting things](references/setting-things.md).

Every room also has one **starting point**, and its reference says where the loop's steps differ:
[from a bare shell](references/from-a-bare-shell.md) (a kit-built room or one made new: nothing but the shell, the
kit's reserves and views) or [from a carried room](references/from-a-carried-room.md) (a source room carried
furnished: read as its maker left it, then each piece kept, relabelled, swapped, moved, removed, or added to). A
room is always one family and one starting point.

The same loop dresses a place's outdoors, entered from `place-grounds`, which says only what differs outside.

A kind that fits no family is added to `interior_kinds.py` with its family, or a new family is made with its own
reference and a row here, in the same commit; it is never furnished by the nearest family's recipe unread.

## The loop

Light comes before furnishing: every fitting already in the room or the space is lit first, then new light only where
the plan needs it (`place-light`, The fittings already there).

Each step's output is a file in the lane's scratch, so an interrupted loop resumes at the step it reached.

1. **The whole place.** `python -m tools.places building <place> <room>` lists the cells and floors that make the
   one place this room belongs to; the source's or kit's records say how they join. Write the whole-place plan by
   [what goes in a room](../../../docs/design/room-programme.md), The whole place first, with the family
   reference's lines on what the questions usually turn up there: who made it and who uses it now (each layer's
   culture and wealth, with its source in the lore), every activity given to one part, who may go where, how people
   and things move through it, what differs by level, what is shared. The plan opens with four short sections in plain words, which every study
   prompt of the place carries: "The whole place" (what it is and its state now: lived in, ruined, haunted,
   shunned, and by whom), "Who comes" (who uses each space today and who never would), "Since its makers" (what has
   happened to it: the layers) and "Mood" (a few words: forsaken, watchful, busy, homely). A carried room is first read as its maker left it (starting point). A place of one room still gets its few lines. A yard, a porch, a stall or a mooring of the place is planned here and placed by `place-grounds`. A present user the record does not name is taken from its creatures and hostility owner (a quest that names it wins), and the choice is written in the plan with its source.
2. **Each room's plan.** From the whole plan, by the hierarchy (parts, large pieces, surfaces, groups, things), with
   the census for its kind read first and two or three makers' rooms of that kind looked at. A bare shell's parts come from the kit's views and reserves; a carried
   room's plan is a decision per maker's piece and group (starting point). The first room of each kind in a place
   goes to the lead before any placing. Every thing has a living user named in the plan and a reason, or is what time, the
   dead or the last users left; a space nobody tends gets decay, growth and wreckage, never fresh things.
3. **The held pieces for the room**, read from the catalogue by `tally` children as
   [what goes in a room](../../../docs/design/room-programme.md), The plan, says; the list is saved as `held.md`.
   Each room or outdoor space is read from its own profile (its kind, its users' culture, their wealth), never a
   neighbour's: a castle stair is not dressed from the hamlet's list.
   The plan's pieces come only from it; a thing nobody holds is a lack, written down, never stood in for.
4. **Studies.** `python -m tools.places study <place> in <room> --plan <plan.md> --pieces <held.md> --view <view>`
   for each view that judges the room (the family reference says which), drawn lit (`--lit`, the tool's default) so
   shape reads: one generated image per view of the real
   empty room dressed (`study-full`) and one of its walls (`study-walls`), single views only. The tool writes each prompt from the plan's sections in plain words, never our notes (no rules,
   sources or ids): the whole place's four (passed as `--whole <whole-plan.md>`) and the space's own "In plain words"
   (two or three sentences: this space, whose, what happens there), with the rule that every thing shows the life of
   the people named there (worn by their use, or as time and the last users left it), and the room's name, never its
   id; then the held pieces in plain words, and the light: every fire and lamp its users would have burning said lit (fire
   and flame always allowed), or dark and why from the plan's "Light" section; a carried room is studied as carried, not empty (starting point). A study is
   inspiration for composition, grouping, fullness and what hangs on the walls, never a list of what must be there:
   a thing in it we do not hold, or the plan does not give a user, stays out. Studies are working files outside the
   repo and the game, never committed. The tool writes each view's image and prompts; the image model is
   `google/nano-banana-3/edit` (about 6 to 7 cents an image), reached by the fal tools: each image put up once
   (`upload_file` with `prepare_upload`, then `curl --upload-file` to the signed url), every view's prompt of the
   round sent in one `submit_jobs` call, read with one `wait_for_jobs`, and each result fetched by `curl` to
   `<view>.study-full.png` or `<view>.study-walls.png` beside its prompt. Never one `run_model` per image: each
   call's answer costs about 20k tokens of context.
5. **Design.** Revise the room plan from the studies: what they group that the plan scattered, what fills a wall or
   a corner the plan left bare, how full the room reads; every piece still a held one with a user and a reason; in a carried room, the maker's well-placed
   things stay as they are.
6. **Place, one batch per level.** Each level of the hierarchy is one call: `python -m tools.places look <place> in
   <room> batch @wants.jsonl` (`place-look`, Placing a thing), one line a want: the piece (`base`, or `bases`, the
   first that fits winning), roughly where (`at`), `wall` for a thing backed on a wall (the free wall runs from
   `look <place> in <room> walls`), `on` a placed piece's id for
   what rests on it, `rot`, and `why` (its user and reason, from the plan). The room's free space is read once from
   the real triangles, the largest things go first, and each thing put is an obstacle for the next. The levels in
   order: the large pieces of every part (from `spots` and `fits` where the room gives them), then what stands with
   them, then every surface's groups (`on` the ids the last batch gave), then each group's things. Each refusal in
   the answer is met in the next batch with another spot or piece, never a forced pose. The lit views after each
   level, its faults mended (single `place` is for mending) before the next level. A bare shell fills reserves and learnt spots first; a carried room
   uses the maker's own spots first and never moves what the maker placed well (starting point). The rules of
   [setting things](references/setting-things.md) hold throughout.
7. **Inspect.** Same views as the studies, drawn lit (`--lit`) so every thing's shape and seat read, plus one still
   per view in the room's own light to show how it is truly lit. First cold: an `inspector` agent, given only the room's kind of place in
   one line, opens every still cut into enlarged tiles (a dark room's darkness is judged in the game) and lists what is placed badly (clipping, hovering, sunk,
   floating, nonsensical, alone, blocking a way), ranked by how fast a player sees it. Then beside the studies, by the
   placing agent: composition, grouping, fullness for the family, the walls; a carried room also before against after
   (starting point). Then
   `python -m tools.places interiors <place> check --space <room> --session`.
8. **Loop** steps 5 to 7 until the inspector, the check and the study comparison are all clean. Each round's fault
   list is written down; a round that does not shrink it changes the method (another piece, another spot, another
   part of the plan, or the tool fault named to the agent that owns the tool), never the same stroke again.
9. **Pictures to the lead** at the end of every round: a batch of the round's stills, each beside the study of its
   view, captioned (place, room, view, round, what changed), by absolute path, as many as the lead can read in one
   look; the lead shows them to the owner.
10. **Commit** the session room by room (`look commit`), then the hand-over look for a room (`place-look`).

**Cost.** One batch per level, not one call per thing (four wants measured at 16 s); stills at the end of each
level, not after each thing. Studies are made once per view
per plan; the study tool caches them by shell, doors, plan and pieces.
