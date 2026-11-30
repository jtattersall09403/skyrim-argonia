# Faces for the people of built places: design note (owner #108, answer 3, 2026-11-30)

## What a player sees today

The place builder makes each person's record by copying a source mod's person (`People.cs`, `src.Duplicate`) under a
new form id of `ArgoniaNWPlaces.esp`. The copy keeps the source's race, head parts, morphs, tints and template link
and flags unchanged. Skyrim reads a person's face from two baked files named by the record's own plugin and form id
(`facegeom/<plugin>/<id>.nif`, `facetint/<plugin>/<id>.dds`). So:

- a copy whose template chain passes Traits (Use Traits) draws its face from the template's files, which the source
  mod ships: it looks right today;
- every other copy has no files under `ArgoniaNWPlaces.esp`, and the game draws the dark-face fault (a head of the
  wrong shade against the body).

## How Bethesda and the mods do it

Skyrim.esm gives generic people (guards, bandits, many townsfolk) a face by Use Traits on templates with baked faces,
and bakes a face for each named person. Our source mods do the same for their own people. Our copies are named people
whose look is the source person's look, unchanged.

## The design chosen

A copy with an unchanged look has, byte for byte, the source person's face. So the build makes our two files from the
source person's own baked pair, read from the player's copy of the source mod (loose or in its archive), with the one
path inside the head mesh that names the tint file rewritten to our plugin and id. The files are derived files made on
the machine from the player's own files (decision 0014), as the Hist's sick textures are: `tools/places/faces.py`
writes them to `~/.argonia/derived/argonia-faces`, keyed by each source pair's hash, and `places_deploy.sh` makes and
sends them to `ours\derived-NewWorld\argonia-faces`, which `stack.ps1` lays over every mod. A person whose face comes
from a template gets no files; the check proves the template's pair exists. The deploy fails by the person's name when
anyone of a built place has no face.

No Creation Kit step is needed for these people. The kit's `-ExportFaceGenData` bake stays the route for a person
whose look we change (the look templates of `docs/design/appearances.md` section 5), when that is built.

## Open calls and leaning

1. Copy now, bake later: the copy route is exact while no look is changed, runs here with no play machine time, and
   costs nothing. Leaning: yes.
2. Where the check lives: in `places_deploy.sh` (it fails before anything is sent) and as
   `python -m tools.places.faces check`, not in the seventeen place checks (they read the plugin, the faces are a
   deploy-time file set). Leaning: yes.
