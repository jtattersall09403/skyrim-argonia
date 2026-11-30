# Project Tamriel Worldspace

> **Added by the lead, 2026-11-26.** The owner has retired the BM&V version and made this worldspace the project
> ([decision 0042](../decisions/0042-the-new-world-is-the-project.md)); the plan is [PLAN.md](../PLAN.md) and the
> status of each phase below is in [PROGRESS.md](../PROGRESS.md). The owner's words follow as he wrote them on
> 2026-11-08, when this work began beside the BM&V work; the BM&V phase plans are in [archive/](../archive/README.md).
> Phases: [nw-01](nw-01-map-extraction.md), [nw-02](nw-02-textures-plants-scatter-water.md),
> [nw-03](nw-03-build-helstrom.md), [nw-03b](nw-03b-ecology-creatures.md), [nw-04](nw-04-mine-similar-places.md),
> [nw-05c](nw-05c-factions-overhaul.md), [nw-06](nw-06-build-slice-places.md), [nw-07](nw-07-build-opening-act.md),
> [nw-08](nw-08-build-slice-2-places.md), [nw-09](nw-09-build-quest-places.md),
> [nw-10](nw-10-implement-major-quests.md), [nw-11](nw-11-build-everywhere-else.md),
> [nw-12](nw-12-implement-remaining-quests.md), and beside them all [nw-magic](nw-magic.md) and [nw-art](nw-art.md). Working papers: [research/](research/).

Goal: Create a new worldspace in parallel with our main work in this repo (which focuses on building out quests, factions, NPCs and dialogue in the BM&V worldspace).

The current project will prove that we can we can adapt our story and quest plan to an existing worldspace and build it into that world, on top of a preferred mod stack. The limit with that world is that it is only a certain amount of world space as created by the Black Marsh and Valenwood mod and doesn't cover the whole of Black Marsh.

 So the second stage of our work would be about creating our own new world space and then adapting our quest system and story to it. We will know by that point that we can do that adaptation, so we should be able to take all the lessons learned from this current repo in doing so (creating reusable agent skills for core components/recipes where appropriate)

 I want to start work on that now, in parallel with the BM&V work.

We will ultimately want to be able to release the new worldspace (with its quests and story and mod stack and everything) as its own mod (with dependencies) separate from our BM&V adaptation.

During testing, I will want to be able to easily choose between which of the two I play in Moonlight (via separate cards).

 The phase docs in this folder set out the plan.

 *Throughout*, for anything that will be done more than once, we should develop and iterate a set of agent skills for doing those things. i.e. every time I give feedback or correct something, we should be correcting and improving the relevant agent skills so that the next time they are used, that thing is right first time. But we *must* do this in a way that does not bloat them. The skills should not read as a patchwork or a history referencing feedback and decisions. They must always read simply as a clean recipe for how to do the thing correctly.

 # Previous attempts
 Previous attempts at generating a skyrim worldspace were unsuccessful overall. However, do not overreact to this. A big part of that was because we were trying to adapt a threejs worldspace with complex water systems and some poor texture work and shoehorn it into Skyrim in a way that was always doomed. The previous generating approach did have a lot of strengths, and some weaknesses that we will resolve this time around.

 World generation methods from earlier version of this repo was good at:
• Land/terrain, starting from our previous threejs version and/or the all Tamriel Heightmap and turning it into a Skyrim worldspace
* Most texture work was good. There were some issues with hard lines/edges between textures/painted areas - the new worldspace must have its texturing done in a way that avoids this from day 1. It also initially had some problems with large swathes of identical texturing, which we must not author like that again, and large swathes of a flat mossy pebble fallback texture with no groundcover/grass, which was then fixed by a later commit.
• Mountains, slopes, cliff meshes/pieces the native Skyrim way
• Vegetation and trees, variation between regions and local level variety within regions (so regions feel varied internally and consistently different to each other), consistent with ecology research
• Creating realistic and nicely transitioning areas of forest and more open sections 
• Rocks and scatter
• navmesh
• authoring and placing NPCs, and I think setting their daily routines and paths (after a few goes at this but we should be able to resurrect from git history)
• LOD
• spawning rules for creatures between places, and riving bandits, with type and difficulty and loot and gear derived logically from region danger band and ecology (and with variation between regions, and within region by micro level geography and habitat)
• and before that the threejs repo was good at generating nice looking mountains (which then this repo turned into nice Skyrim native style terrain)

What it was bad at:
• Complicated water placement. So we will just have one water height for whole province.
• authoring and placing water types and direction of flow for rivers and streams, vs still water like lakes and ponds.
• building built places. It was ok I think at planning places conceptually, and good at designing in theory what they should deliver (from their data), but not at actually implementing the layout and placing the buildings and making it all look good. And very bad at things like boardwalks and bridges. Took a lot of work to get it to create pieces that connect/snap together as well. We will address this with the approach described in nw-03.

# Permissions

I have checked and I have permission to use all of the mods in all of the ways described in this new-worlspace phase plan.