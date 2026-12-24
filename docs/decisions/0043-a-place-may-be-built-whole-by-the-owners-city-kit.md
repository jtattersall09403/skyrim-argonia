# 0043 A place is built custom from kits, and changed at its kit

Date: 2026-12-19, 2026-12-23 (owner, #131). Status: accepted, the way places are made. The exception is
[0041](0041-a-place-is-its-source-carried-whole-and-adapted-by-hand.md), a source place where the owner allows one.

## Context

The owner had Gideon, Castle Giovesse and Gideon South Watch built whole off the game by an agent of his own, in a
public repository of its own (`jtattersall09403/codex-city-kit-builder`): every building, wall, road, bridge, lamp,
door leaf and interior as models it generates, placed at our coordinates, with its own checks (collision and render
walks between 620 goals, door pairs, headroom, packing, object LOD). He ruled: "You are not adapting a source place.
You are patching our terrain and using what the below agent has built to put Gideon in our world, you should barely
need to 'adapt' it at all, it is like 95% perfect in terms of the physical build", "You may update/change the place
records and data to fit what has been built", and asked for the skills to be rewritten for it with a copy of the old
ones kept "in case this doesn't work and we need to go back to the source-place-adapt method" (#131, 2026-12-19). On
2026-12-23 he made it the way for every place: "I am planning to largely abandon the 'source place' type approach and
go for custom built kits going forward"; "Every place (city, town, fort, ruin etc) must look and feel unique inside
and out so we can reuse code across kits but do things flexibly enough to achieve this uniqueness. And everywhere
should be designed such that it will be distinguishable from other places by silhouette alone" (#131).

## Decision

1. A place is built custom from kits (`place.json` `kind`: `kit`), new kits and pieces made as it needs them (0006,
   point 6). A source place (0041) is used only where the owner allows it for that place; the choice and its reason
   are written in the place's design (`place-source`, section 0). Every place looks and feels unique inside and out
   and is told apart from every other by its silhouette alone; code is reused across kits, the places are not alike. The skill `place-system` routes both; the kit-built place's
   intake is the skill `place-kit-intake`.
2. A kit-built place is taken in as its kit gives it, and what should be better is changed at the kit and taken in
   again. Any kit may be changed by the Opus 5.6 kit agents, who lead (owner, chat, 2026-12-23: "You absolutely can
   change things in any kit"): the bar is how it ends up looking, its cost is brought to Skyrim's own by every method
   Skyrim uses, and the kit loop has no long bake or batch run. Its models are files made on the machine (decision 0014), never committed;
   each model is a static or door of ours (`newworld/sources/own/kit_statics/<namespace>.json`, keys stable for life); its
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
- A whole rebuild of the Gideon kit was measured at about three and a half hours, its review step near 9 GB. It is for
  a first intake only and runs alone through the admission; a kit change remakes only the models and rooms it touches.
