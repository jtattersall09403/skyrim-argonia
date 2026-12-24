"""Measure how many people Skyrim puts in each kind of place at the start of a game.

What it measures: from Skyrim.esm and its four DLC plugins, every placed person (not dead, deleted or disabled) is
tied to its place (the topmost settlement or typed location above it), grouped by kind of place (city, town, farm,
mine, bandit camp, ...), and counted at start: residents, guards, soldiers, named people, hostile spawns, interior
and exterior, with quest-gated Civil War spawns set to one side. Our own places' populations are then set against
the Skyrim kind each resembles (q2.json), and each person is classed by how they treat the player (calc3.json).

How to run (reads the game's Data folder, ARGONIA_GAME_ROOT or ~/games/skyrimse; about two minutes):
    python -m tools.places.skyrim_populations [--work DIR]
Everything is written into DIR (default ~/.argonia/scratch/skyrim-populations/): db.pkl, places2.json, calc3.json,
q2.json, guards_at_start.json (each place's guards on
duty at a new game's start) and skyrim_places.csv. Nothing is written into the repo.

The numbers and what they mean are in docs/research/skyrim/people-in-places.md section 2.
"""
