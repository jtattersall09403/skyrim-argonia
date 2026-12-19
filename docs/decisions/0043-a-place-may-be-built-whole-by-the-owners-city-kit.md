# 0043 A place may be built whole by the owner's city kit and taken in as built

Date: 2026-12-19 (owner, #131). Status: accepted. Beside [0041](0041-a-place-is-its-source-carried-whole-and-adapted-by-hand.md).

## Context

The owner had Gideon, Castle Giovesse and Gideon South Watch built whole off the game by an agent of his own, in a
public repository of its own (`jtattersall09403/codex-city-kit-builder`): every building, wall, road, bridge, lamp,
door leaf and interior as models it generates, placed at our coordinates, with its own checks (collision and render
walks between 620 goals, door pairs, headroom, packing, object LOD). He ruled: "You are not adapting a source place.
You are patching our terrain and using what the below agent has built to put Gideon in our world, you should barely
need to 'adapt' it at all, it is like 95% perfect in terms of the physical build", "You may update/change the place
records and data to fit what has been built", and asked for the skills to be rewritten for it with a copy of the old
ones kept "in case this doesn't work and we need to go back to the source-place-adapt method" (#131, 2026-12-19).

## Decision

1. A place's physical build is one of two kinds, and its `place.json` `kind` says which: `kit` (built whole by the
   city kit and taken in) or carried from a source (0041). The skill `place-system` routes both; the kit-built place's
   intake is the skill `place-kit-intake`.
2. A kit-built place is taken in as built: its models are files made on the machine (decision 0014), never committed;
   each model is a static or door of ours (`newworld/sources/own/kit_statics.json`, keys stable for life); its
   placements are our refs at the kit's own poses; its interiors are rooms of ours in empty copies of a header cell;
   its door pairs are kept exactly as the kit pairs them; its terrain patch, measured by the kit's own tool on our
   live ground, is the place's own ground patch, never the province's base.
3. Where our records and the build disagree, the records change to what is built (the consistency rule's cheapest
   side), and each change is said where the record is.
4. From the doors onward a kit-built place takes the same steps as a carried one: people, story, light, grounds,
   dressing, signs, check and walk.
5. The carried-source skills as they stood are kept at `docs/archive/place-skills-carried-source/`.

## Consequences

- Our pipeline grows the kit's routes: `tools/places/kit_intake.py` (statics, models, refs, rooms), `kit_ground.py`
  (the terrain patch as land rows), the build's `modeldoor` record (a kit door leaf over a copied door record's sounds).
- The kit's rebuild is long (about three and a half hours on the build machine, its review step peaking near 9 GB)
  and runs alone through the admission, once per kit commit.
