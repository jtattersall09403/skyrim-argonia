# Climbing: running out of stamina means falling

**For the next big session.** Ordered by the owner on 2026-12-29, in chat, of the proposal below: "Yes I like that as how climbing should work. There is
already a handover file for the next big session agent to work from, so add that climbing change into there, and yes, design on the assumption that we will
implement it that way."

## What he wants

How much stamina a player has decides how far they can climb, as in Breath of the Wild. It applies everywhere in the game.

1. When stamina runs out on a wall, the climber lets go and falls, with the game's own fall damage.
2. Stamina doesn't come back while they are on a wall, moving or still. It comes back when they stand on something.
3. Hanging still goes on costing nothing, so a climber can stop, look and drink a potion.

Nothing is adjusted to the player's level. A wall's height is fixed, and stamina and potions carry a player further up it.

## What the mod does today

FreeClimb 0.5.0, source read at `8a48ffe` ([how it decides](../research/mods/climb-anything.md), [its costs](../research/dungeon-design/puzzle-mechanics.md), section 4).
Moving costs 10 stamina a second, at 100 units a second going up. A grab needs 12 and costs nothing. A leap costs 15, pulling over the top 12, wall running twice as much as
climbing. At nothing the climber is held on the wall ("resting until stamina recovers", `src/Core.h:637-642`) and goes on at 12. There is no setting for falling. The ini
can raise the cost of hanging, but at nothing it still holds the climber.

## The change

A version of our own, from the same source. The code is GPL-3.0-only, so ours is published under it. Its animations have their own terms and stay in the player's own download.

- `Core.h:637`: at nothing, release with a physical fall in place of the rest.
- No stamina gained while attached. Whether the game gives any back on a wall today has not been tried, and DS Movement & Stamina Regen changes the rate. Measure first.
- **No catching the wall again in the same fall** after running out. The mod lets a falling player grab, and stamina may come back in the air. A new grab waits until they have stood on something.
- **The last pull over a ledge is never refused** to somebody who reached it with a little stamina left.
- The low stamina warning (at 20) stays, and its words change: it says "rest on the wall" now.

## Tried in the game before it is called done

1. A 100-stamina character on a tall wall: the height at which they fall, beside the arithmetic (about 12 m with the pull over the top; 200 stamina, about 27 m).
2. A rest on a ledge in the middle gives the stamina back.
3. A stamina potion drunk on the wall.
4. Running out with a corner, an overhang and a leap in hand; no grab again in the fall.
5. Indoors as well as out. No climb has been tried in an interior.
6. Saving and loading on a wall.

## What it touches

- Places and quests that ask for a climb are read again for height: any climb that a quest leans on is no more than 8 m between ledges, or has another way. Known: Fort Gysilla's curtain wall and the council house's stilts (Thieves' line), the hull and
  the summit cairn (Pirates' line), the curtain wall by night (Chainbreakers' line).
- `docs/controls.md`, the help text and `docs/research/skyrim/minor-place-promises.md`, section 5.
- [dungeon-design](../design/dungeon-design.md), "Climbing", is written for the new way already.
