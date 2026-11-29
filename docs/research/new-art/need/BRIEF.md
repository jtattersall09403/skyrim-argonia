# The need trawl: the fixed question and the fixed table

Used by the `trawl` and `tally` agents of the new-art need analysis (owner issue #108, row E1). Each chunk is one
set of records; every chunk writes the same table to its own file in this folder.

## The question, for every item of the set

What does this record promise, request or require to be **physically visible** in the game (a building, a structure,
a boat, a piece of furniture, a light, a banner or sign, an emblem, a tool, a weapon or worn piece of a named make, a
story object, a monument, a ruin feature, a plant used as a built thing)? For each such thing, decide:

- **HELD**: a piece we hold already shows it fittingly. Name it (catalogue key and editor id). Search with
  `cd /home/ubuntu/skyrim-argonia && ~/.argonia/venv/bin/python -m tools.places search query "<words>" --limit 8`
  (search every way of naming it: lore word, plain word, real-world word, a modder's file word). Also read
  `docs/research/new-art/have-get-make.md` sections 1 to 4 once at the start: it lists what is held, used and missing.
- **REWRITE**: we hold no piece for it, but the record can be rewritten to a held piece without breaking a hard
  requirement (a quest, a story line, a travel route, a culture's defining trait) or the lore. Name the held piece and
  the rewrite (example: canoes and rafts rewritten to King of the Murkmire's native riverboats `ALPABoat02/03`;
  Helstrom's root-grown dwellings rewritten to the source place's mud huts).
- **DROP**: we hold no piece and nothing depends on it; the mention can simply go (example: a diving station's diving
  bells).
- **NEED**: we hold no piece AND it cannot be dropped or rewritten without breaking a hard requirement or the lore.
  Say exactly which requirement (a quest stage, a travel stop, a culture's identity, a faction's presence).
- **VIBE**: not needed, but a new piece would substantially add to the feel of the place (say why in a few words).

Ordinary things we obviously hold fittingly (a crate, a barrel, a generic chair, a cooking pot, a chest) are not
rows: list only things whose fit is in question (Nordic-looking, missing, of a named make, of a culture or faction).
Things already covered by the general list below may still be rows when the record names them, so the count by
place is right.

## The table (exactly these columns; one row per thing per record)

| record | thing | quote (a few words) | where (file:line or field) | verdict | held piece or rewrite target | why (the hard requirement, or why it can go) |
|---|---|---|---|---|---|---|

- `record` is the place id, quest id, culture id or table row id.
- A record that promises nothing in question still gets one row: `| <id> | none | | | none | | |`.
- `?` in verdict when unclear, with the reason.

At the end of the file, a section `## Kinds` counts the rows by thing-kind (normalised: "root-grown building",
"canoe or raft", "faction banner", ...) and verdict.

## Rules

- Cover the whole set; append rows as you go so an interruption loses nothing.
- Never edit any file but your own report file in this folder.
- Banners and signs of our own factions are NEED unless a held banner can carry the faction (the held banners have no
  emblems for our own factions; flat emblems on held banner models count as a cheap make, say so).
