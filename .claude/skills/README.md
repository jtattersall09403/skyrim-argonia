# Skills

The skills are one modular system, built as good code is: cleanly documented and routed, a well designed network.

- **One function each, with a stated interface.** A skill owns one function and says what it owns, what it takes
  from which skills and what it hands to which.
- **Entered through a map.** A job is entered at its map skill: `place-system` for a place, `quest-system` for a
  quest or a story line, `place-npcs` for a person. The map names every part of the job, in order, with the one
  skill that owns it, and routes to it.
- **Every part owned once.** Each part of a job is owned by exactly one skill and named in a map; nothing is said
  twice. A part that lives only as a clause inside another part's skill is a fault: it gets its owner and its route.
- **Several skills for one subject** are right when they are designed and routed so; wrong when they grew apart
  unplanned or are not connected.
- **A clean recipe.** Each skill reads simply as how to do the thing correctly: never a patchwork, never a history of
  feedback or decisions; internally consistent, nothing important from before lost when it is rewritten.

The skills:

- `quest-write`: design a quest record (shapes, principles, skill-use catalogue, brief and action-plan generators) from the story data and the lore (decisions 0024, 0025).
- `quest-review`: independent design critique of a quest record before any dialogue exists.
- `dialogue-write`: write one person's dialogue from a generated brief, with the ban linter, voices and the Morrowind corpus tools.
- `text-review`: one `reader` pass then the linter over changed player-visible prose.
- `cost-review`: periodic Claude usage and cost review from `tooling/session_tokens.py`.
- `grill-me`: stress-test a plan with the owner, one question at a time, after the repo has answered what it can (adapted from mattpocock/skills, MIT).
- `place-system`: the map of the place skills: a place is its source carried whole and adapted by hand; the order of work from record to the owner's studio check, the working method, the hand-over bar and how the lead runs the one agent that owns a place; it says when to open each sub-skill.
- Place drafting sub-skills: `place-plan` (the record, the source choice and its grade), `place-design` (a settlement designed as a place in a game: what each building is for), `place-site` (the ground, the baseline, fitting to our ground), `place-adapt` (relabel, prune, move, add), `place-rooms` (interiors), `place-streets` (the carried walking mesh and walks), `place-npcs` (a person who works in the game: the base, spots, beds, days, services and shops), `place-law` (the law and the watch), `place-story` (quest things and the sight test), `place-dressing` (sap, lights, lanterns, stations, collision boxes), `place-look` (eyes and hands, the hand-over look), `place-check` (verify once), `place-walk` (the agent's walk of the deployed place in the game), `place-change` (narrow changes, the owner's notes).
- `banner-make`: a new faction banner (a Fal stencil dyed into a held banner cloth), its record, name and look.
- `place-research`, `place-people`, `place-stock`, `place-lessons`: a place's record, its people's identities, what it holds, and lessons from the owner's finalised edits.
