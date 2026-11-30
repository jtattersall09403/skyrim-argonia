# Faces for the people of built places: design note (owner #108, answer 3, 2026-11-30)

## What a player saw before

The place builder made each person's record by copying a source mod's person (`People.cs`, `src.Duplicate`) under a
new form id of `ArgoniaNWPlaces.esp`, keeping the source's race, head parts, morphs, tints and template. Skyrim reads
a face from two baked files named by the record's own plugin and form id, so a copy not templated with Use Traits
had none and showed the dark face. Measured on the seven built places: 138 of 165 people had no face to draw from at
all (their Black Marsh.esm source people have no baked face in the player's files), and Helstrom's 110 stood on four
source people, about thirty to a face.

## How Bethesda and the mods do it

Skyrim.esm gives generic people a face by Use Traits on templates with baked faces, and bakes a face for each named
person. With four source people to copy from, a template pool of copies would still repeat faces; the cure is a look
of each person's own, baked.

## The design built

1. Each person gets their own look (`tools/places/looks.py` `person_look`): drawn by their id from the profiles of
   their race, tribe or people, every part, tint preset and morph inside what the race's own records and Skyrim's own
   people of that race use (`newworld/sources/looks/race_parts.json`, measured by `ArgoniaPlacesBuild racelooks`). A
   named or quest person's authored `look` in the people source wins. `People.cs` writes the look into the record.
2. Everyone with a look is baked by the Creation Kit (`CreationKit.exe -ExportFaceGenData:ArgoniaNWPlaces.esp`, the
   `facegen` stage of `infra/gpu-box/records_jobs.ps1` and `.sh`), keyed per person by the record's face signature,
   so a rerun bakes only new or changed faces. `--one` is the one-person proof of the command form.
3. A person kept on the source's own look wears the source's baked face, copied on the build machine from the
   player's files with the tint path inside the head mesh made ours (no Creation Kit).
4. `tools/places/faces.py` lists every person's face and its findings; `places_deploy.sh` refuses a place with one
   before anything is sent, bakes after the plugin is laid, lays the faces and checks again.

The made files are derived files (decision 0014): never committed, kept on the build machine and the play machine.
