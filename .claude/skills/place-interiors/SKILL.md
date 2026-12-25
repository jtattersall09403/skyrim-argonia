---
name: place-interiors
description: A place's insides furnished and dressed, for every kind of interior the game holds (a home, a shop, a court, a temple, a ship, a wreck, a ruin, a Xanmeer, a mine, a lair, a cavern nobody built) - the whole place planned first, then each room, the held pieces that fit it found, image studies made as inspiration, the room designed from held pieces, every thing placed by the finder verbs, the stills read tile by tile and beside the studies, looped until clean. Routes to one reference per family of kinds for what differs. Use when any interior is furnished, refurnished or dressed, a wall reads as one colour, a seat or idle spot is wanted, or an invisible wall is judged.
---

# Furnishing and dressing an interior

Furnishing is authored, then placed by code: what each building and each room of a place holds, for its use and its
people, is written down for the whole place, and code places all of it in one run. Nothing is placed by hand, thing
by thing. A fault seen in a still is cured in the authored list, the piece's kit or the placing code, and the run is
made again. There are thousands of interiors: whatever is done afresh for each room (agent minutes, machine
minutes) is counted and cut, and work one room did serves every room like it.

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
kit's reserves and views), [from its builder's furniture](references/from-its-builders-furniture.md) (a kit-built room
or space handed over with its `furnish.json`: one run places, fills, proves and draws it, and steps 2 to 6 are the
builder's) or [from a carried room](references/from-a-carried-room.md) (a source room carried
furnished: read as its maker left it, then each piece kept, relabelled, swapped, moved, removed, or added to). A
room is always one family and one starting point.

The same loop dresses a place's outdoors, entered from `place-grounds`, which says only what differs outside.

A kind that fits no family is added to `interior_kinds.py` with its family, or a new family is made with its own
reference and a row here, in the same commit; it is never furnished by the nearest family's recipe unread.

## The loop

The ledger ([rulings-ledger](../rulings-ledger/SKILL.md)) of whoever furnishes has the list's sections on kit interiors and on furnishing. The stills of the
finished rooms are read against it too, before the landing.

Light comes before furnishing: every fitting already in the room or the space is lit first, then new light only where
the plan needs it (`place-light`, The fittings already there).

One room is finished before the next is begun: shell, furniture, goods, dressing and light, then a look. Where a shell is
ours to build, what stands in it is written while it is built. Nobody is shown a room before its real pieces are in it.

Each step's output is a file in the lane's scratch, so an interrupted loop resumes at the step it reached.

1. **The whole place.** `python -m tools.places programme room <place> <room>` prints everything the records say of a
   room: who lives, works and visits there and when, its services and stock, its quest spots, law and promises, and
   what it gives the player (`for_the_player`, `place-design`'s row for it), and the look of the people or faction it
   belongs to (`whose`). What it gives is planned first, where a
   player who walks in finds it: the counter with room in front of it, the teacher's floor, the bed apart from the
   keeper's, the locked chest in its corner, the book on its shelf. A `treasure` or a `skill-book` in the row is a real
   chest or book among the room's first pieces, before any dressing, and the room is done when `python -m tools.places
   serves <place> --owed` has no `stock` line for it. A room with no row is not furnished: it goes back
   to `place-design`
   ([what a description takes from the records](../../../docs/design/place-programme.md)). `python -m tools.places building <place> <room>` lists the cells and floors that make the
   one place this room belongs to; the source's or kit's records say how they join. Write the whole-place plan by
   [what goes in a room](../../../docs/design/room-programme.md), The whole place first, with the family
   reference's lines on what the questions usually turn up there: who made it and who uses it now (each layer's
   culture and wealth, with its source in the lore), every activity given to one part, who may go where, how people
   and things move through it, what differs by level, what is shared. The plan opens with four short sections in plain words, which every study
   prompt of the place carries: "The whole place" (what it is and its state now: lived in, ruined, haunted,
   shunned, and by whom), "Who comes" (who uses each space today and who never would), "Since its makers" (what has
   happened to it: the layers) and "Mood" (a few words: forsaken, watchful, busy, homely). A carried room is first read as its maker left it (starting point). A place of one room still gets its few lines. A yard, a porch, a stall or a mooring of the place is planned here and placed by `place-grounds`. A present user the record does not name is taken from its creatures and hostility owner (a quest that names it wins), and the choice is written in the plan with its source.
2. **Each room's plan.** From the whole plan, by the hierarchy (parts, large pieces, surfaces, groups, things), each
   group written as an arrangement (its anchor, the wall or corner it belongs to, what stands at it and on it), with
   the census for its kind read first and two or three makers' rooms of that kind looked at. A bare shell's parts come from the kit's views and reserves; a carried
   room's plan is a decision per maker's piece and group (starting point). The plan of the first room
   of each kind in a place is sent to the lead as its placing begins; the placing waits for no answer. A thing made to
   hang is written with what it hangs from ([setting things](references/setting-things.md), rule 3). Every thing has a living user named in the plan and a reason, or is what time, the
   dead or the last users left; a space nobody tends gets decay, growth and wreckage, never fresh things.
3. **The held pieces for the room**, read from the catalogue by `tally` children as
   [what goes in a room](../../../docs/design/room-programme.md), The plan, says; the list is saved as `held.md`.
   Each room or outdoor space is read from its own profile, never a neighbour's: its kind, whose it is, its users'
   culture, their wealth. "Whose" is the owner in the room's row (`whose`), and
   [its look](../../../docs/design/whose-room-it-is.md) gives the profile its first pieces: two or three signature
   things this room's use calls for, set where the eye goes first, then the ware of the owner's culture. In a `front`
   room only the look's front things appear; in an `inner` room the owner's work is in plain sight. A room with no
   `whose` is its household's and takes the look of its people.
   Held or made is settled piece by piece by [when a piece is worth making](../../../docs/design/skyrim-asset-methods.md):
   loose things are always held ones, the mods' Argonian pieces come first for Argonian people, and a held piece that
   looks right in the room is used. A piece to be made is written in the plan with the held pieces tried and what the
   still showed. Any other thing nobody holds is a lack, written down, never stood in for.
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
5. **Design.** Read each study in enlarged tiles and write down what it shows as relations, never as places (a
   generated image bends the room; its coordinates are not ours): which group stands on which surveyed wall face,
   what stands beside what and on what, what hangs where, what faces the door or the fire. Where two views
   disagree, the plan's users decide. Revise the room plan from that list: what the studies group that the plan
   scattered, what fills a wall or a corner the plan left bare, how full the room reads; every piece still a held
   one with a user and a reason; the list becomes step 6's layout file, relation for relation; in a carried room, the maker's well-placed
   things stay as they are.
6. **Place, the whole room as one layout.** As the owner's city kit places its own parts: the room's free space
   is measured first, every thing stands by a relation to something already there (a wall face, a reserve, another
   thing), its place is found in that free space where the real triangles of the two meet, and the room is judged
   whole (`python -m tools.places layout`, which runs the kit's own rays, clearance and walking code). A position
   is never typed.
   1. **The room measured.** `layout plan <place> <room>` draws each floor: what is solid at knee and at chest
      height, a square a metre, what already stands there in its real shape, the kit's reserves, check points and
      ways it keeps free. It lists the room's datums: walls and corners, the door (`arrival`), each
      `check:<name>`, `kit:<role>` and `view:<name>`.
   2. **Makers' arrangements first.** `python -m tools.places furniture_kit like <anchor words> [--with <words>]
      [--kind <room kind>]` lists whole arrangements level designers built round such a piece in the interiors we
      hold (a table with its chairs and what is laid on it; a shelf stocked board by board; a bed with its bedside
      table and chest; a counter with its stock; a bench with its tools), each with its relative places.
      `furniture_kit show <piece>` gives a piece's measured back, wall gap and front and what makers stand on it and
      at it. Each group of the room plan takes the arrangement that fits its user, culture and wealth; a group no
      maker built is written thing by thing.
   3. **The layout file** (`<room>.layout.json` in the lane's state folder): the whole room in one list, each thing a
      held piece (`base`), its role, `why` (its user and reason from the plan) and one relation:
      - `fills`: the kit's own reserve of that role (the bed in the berth); `takes: <role>` on a thing placed by
        another relation gives it that reserve's use somewhere else in the room (a real bed on a wall for the
        kit's bedroll spot): the reserve is then no longer kept empty and its check point is no longer a station;
      - `walls`: backed to a wall face by its name from the room's survey (`layout plan` lists and draws every
        face a thing can be backed to: w1, w2, ... with its ends, length and the way it looks; an alcove's back and
        returns, a chimney breast's cheeks, a partition's two sides and a stair's enclosure are each a face), or n,
        e, s, w for the outer wall on that side, or `wall` for the standing wall nearest the datum; the number is
        its gap, in the free run for its own shape nearest the datum `near`
        (`run: centre` for the run's middle); two walls is a corner;
      - `hung`: on a wall at a height over the datum's floor (a braid of garlic, a rack, pegs, a sconce);
      - `at`: at a side of another thing, drawn in to its real shape (with `walls`, both on the wall they share);
        one that cannot stand within `tolerance` (0.3 m) of its neighbour is refused;
      - `on`: resting on another thing's real top, `before` a seat (a place laid for its sitter), `where` across it
        as it stands or `where_own` across its own top (the frame makers' members are given in); `on: room` is a
        top the room itself has (a built counter, a hearth kerb, a sill) under a datum;
      - `from`: free-standing, a distance from a datum;
      - `like`: a maker's arrangement by its id: this thing is its anchor, placed by its own relation above, and
        every member follows as its maker set it (`swap` gives our held piece for a maker's by editor id, `drop`
        leaves members out). The group is placed, moved and refused as one: a wall run that takes the table but not
        its chairs and their sitters is no run.
      `users` says where a person using it stands (`front` for a cupboard, `side` for a seat). Fronts and backs come
      measured from the furniture kit; `front` is written only for a piece it has not measured.
      The file's own `replaces` lists the ids of standing pieces this layout takes out of the room (an old bedroll
      where its bed goes); a room with more than one layout gives each a `name`. A layout owns the pieces it wrote
      and no others.
   4. **Check.** `layout check <place> <room> <layout.json>` places every thing against the scene as this
      checkout's look session has it and judges the room whole (`layout plan`, which writes nothing, first prints
      every datum a relation may take, with its place): each real shape against the room's fabric, what stands
      there and every other thing; every user's standing room; the kit's reserves, arrival, check points, routes
      and view spots; the kit's walking check with every floor thing solid. Read `plan.png`. Each thing has one
      result: `clear` (placed), `left out` (a maker's optional member that cannot stand clean) or `NOT PLACED`
      with its reason codes; only a placed thing is written, and one that cuts the room or meets another is not
      placed. A refusal says which test refused how many spots and names the standing piece or reserve in the way
      (no floor, the room itself or a named piece before the face, wall not flat, window, meets a named thing, its
      group does not fit and which member): mend the list (another wall or datum, a smaller arrangement or piece,
      `replaces` for a piece that must go, a member dropped, or the group left out) and check again until the
      verdict is clear. A cut way is reported with the thing that cuts it (`CUT BY`).
   5. **Apply.** `look <place> in <room> op <out>/ops.json`: the checked list as one stroke, on the session it
      was checked against. A later run writes only what changed: a thing standing where the last run stood it keeps its row untouched, so one thing
      changed in the file is one thing changed in the room. Every later change is a change to the layout file, checked whole and applied again;
      the single hand verbs are for a maker's piece in a carried room.
   A bare shell's list starts from the kit's reserves; a carried room's list holds only what is added or moved, every
   maker's piece counted as standing and as something to be placed by (starting point). The rules of
   [setting things](references/setting-things.md) hold throughout.
7. **Inspect.** Same views as the studies, drawn lit (`--lit`) so every thing's shape and seat read, all in one call by `look <place> stills` (`place-look`, Many stills and one sheet), plus one still
   per view in the room's own light to show how it is truly lit. First cold, the batch's one sitting (`place-system`, The 90 per cent bar): an `inspector` agent, given only the room's kind of place in
   one line, opens every still cut into enlarged tiles (a dark room's darkness is judged in the game) and lists what is placed badly (clipping, hovering, sunk,
   floating, on the floor when it is made to hang, nonsensical, alone, blocking a way), ranked by how fast a player sees it. Then beside the studies, by the
   placing agent: composition, grouping, fullness for the family, the walls; a carried room also before against after
   (starting point). Then
   `python -m tools.places interiors <place> check --space <room> --session`. In a room with pieces a kit made, also
   `kit_backs <place> --rooms <room>` (`place-kit-interiors`, The room is whole) once the session is committed: a made piece that shows its back goes to its kit's agent.
8. **Cure** what the 90 per cent bar cures (`place-system`); the rest goes in the log under "left at 90". The check is
   clean and each cured view is looked at once more. Each fault is written down against the level that made it, and
   cured there: a piece that faces the wrong way or sits off its wall everywhere is the furniture kit's measure of that
   piece; chairs too far from every table, or a member that never fits, is the arrangement or how the tool lays it;
   this table in the wrong corner is this room's layout. A fault of the first two kinds goes to the agent that owns the
   tool, with the layout line and the output line, and its cure is checked in a second, different room before it
   counts. A cure that does not take changes the method (another arrangement, another face, another part of the plan),
   never the same line again; a composition that reads poorly is laid out again from the plan, not mended thing by
   thing.
9. **Pictures to the lead** at hand-over: a batch of stills, each beside the study of its view, by absolute path, as many as
   the lead can read in one look, with the place, room, view and what changed said beside each and never on it
   (`place-look`, Stills for the owner).
10. **Commit** the session room by room (`look commit`); level the room's stock with what now stands in it, in the same
   commit (`python -m tools.places.stock.fill <place> --placed`, then `python -m tools.places.stock.rules <place>` to 0
   breaks), then the hand-over look for a room (`place-look`).

**Cost.** A whole room is one layout check (about thirty things in half a minute) and one apply; stills after
each apply, not after each thing. Studies are made once per view
per plan; the study tool caches them by shell, doors, plan and pieces.
