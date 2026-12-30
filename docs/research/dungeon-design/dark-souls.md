# How Dark Souls 1's levels work

**Overruled (owner, chat, 2026-12-30):** we design on the assumption that the player dies often, with or without a sign beforehand, and plays stretches again from a save. Any rule below that asks for warnings, safe first meetings, or cheap failure is what the sources say, and isn't ours. Three things are ours: how easily a place kills follows its danger band, a trap can always be spotted though it's very hard, and nearly every dungeon ends with a short one-way way out.

Evidence for [the dungeon guide](../../design/dungeon-design.md), gathered from the web on 2026-12-28.

## Read this first

- Quote marks: **[raw]** = the words are in the downloaded page text. **[tool]** = the words came back from the web fetch tool, whose small reader model quotes short passages; check against the page before printing as a quotation. **[snippet]** = seen only in a search summary; the page was not read.
- "Rule" lines are our reading of the evidence, not a quotation. "Example" lines carry facts from the sources cited beside them.
- Pages that refused the fetch (HTTP 403) were left unread: the Ribbing and Melander thesis (https://www.diva-portal.org/smash/get/diva2:935733/FULLTEXT01.pdf), Roha and Bramasole on Medium, Kotaku's "What Dark Souls Is Really All About", Critical Distance's Dark Souls roundup. The thesis is worth a person opening: it counts shortcuts and bonfires per area.
- Design Works = the Famitsu art book interview (Miyazaki, Waragai, Satake), read here only in fan translation.
- Game Maker's Toolkit, "Boss Keys: Dark Souls" (Mark Brown): no transcript found and the video was not watched. Only a forum thread about it was read.

## 1. Loops and shortcuts back to a bonfire

**Sources**
- "Shortcuts connect places that initially appear completely separate" (Rafał Wierzbicki, [tool], https://zero1gaming.io/reviews/dark-souls-review)
- "Given the lack of fast-travel, FromSoftware had to accommodate, making everything circle back in on itself" (James Lucas, [raw], https://www.thegamer.com/dark-souls-1-fromsoftwares-magnum-opus-of-interconnected-level-design/)
- "Activating a shortcut was like planting a flag in enemy soil: They had conquered, so they could return at will." and "Unlike enemies, shortcuts did not reset when players died." (David Craddock, [tool], https://www.shacknews.com/article/78704/the-dna-of-dark-souls-what-made-the-games-great)

**Examples**
- Undead Parish church lift down to Firelink Shrine: "After you activated the elevator in the Undead Parish church, you have a nice shortcut" ([tool], https://darksouls.wikidot.com/firelink-shrine).
- Undead Burg, kicked ladder near the bonfire: "you will need to kick down a ladder to open a way back up." A lever on the bridge also drives the drake off and opens a way to the Parish ([tool], https://darksouls.wiki.fextralife.com/Undead+Burg).
- Lower Undead Burg: "Continue along the aqueduct and open the gate to unlock a shortcut to Firelink Shrine." ([tool], https://darksouls.wiki.fextralife.com/Lower+Undead+Burg)
- Sen's Fortress: two hanging cages, opened with the Cage Key found high up, ride down to the first swinging-blade room ([raw], https://darksouls.wiki.fextralife.com/Sen's+Fortress; also https://darksouls.wikidot.com/sen-s-fortress).
- New Londo: a ladder kicked down "will create a shortcut from the top of the first set of stairs to the pillars" ([tool], https://darksouls.wikidot.com/new-londo-ruins).
- A counter-case: in the Undead Parish an enemy can pull the lever again and shut the way ([tool], https://darksouls.wiki.fextralife.com/Undead+Parish).

**Rule:** open a way home only after the player has fought to its far end, make it permanent, and make the far end somewhere they already know.

## 2. How far apart bonfires and shortcuts are

**Sources**
- "Dark Souls famously places its checkpoints, called Bonfires, a notable distance from the nearest Boss." (Dan Felder, [tool], https://danfelder.net/2017/12/31/designing-for-mastery-the-case-for-annoying-checkpoints/)
- Sen's Fortress: "there's no bonfire midway through where you can regain your composure and bank some souls." (Ian Boudreau, [raw], https://www.pcgamesn.com/dark-souls-remastered/sens-fortress-trap-house)
- Same page: the one fortress bonfire is "on a balcony one level below the rooftop, and you have to peer over the edge just to see it" ([raw]).

**Example:** Sen's Fortress, gate to Iron Golem, has one bonfire near the top and a cage lift as its shortcut.

**Not found:** no page read gives a spacing in minutes or metres. Measuring it means timing a play-through video.

**Rule:** space rest points by how much tension the stretch is meant to build, and let shortcuts, more than extra rest points, cut the repeat walk.

## 3. Seeing where you will go and where you have been

**Sources**
- Blighttown "can be seen from Firelink Shrine itself below the cliff on the edge of the graveyard." and, later in the game, "You can see Izalith from the Tomb of the Giants" (James Lucas, [raw], TheGamer URL above)
- "aligning distant scenes into a mental map that obviates the need for an in-game map" (Jim Mander, [tool], https://youdonthaveto.substack.com/p/essay-brightest-flame-darkest-souls)
- "Being able to look up from the entrance to Sen's Fortress and see the bell tower" (David Craddock, in the article's comments, [tool], Shacknews URL above)

**Example:** the Depths boss room links by sight and story to the big room behind the Blighttown swamp bonfire far below (Lucas).

**Rule:** from most rest points and thresholds, frame one place the player will reach and one they have left.

## 4. Verticality

**Sources**
- "When I return to Firelink Shrine from Blighttown (arriving via a cleverly hidden elevator)" (Ian Boudreau, [raw], PCGamesN URL above; the same piece speaks of "the vertical level design of Undead Burg")
- "the further you plunge, the further from the safety of the central hub you get" (James Lucas, [raw])
- "In certain acts of the game, you progress higher and higher up as you defeat enemies. This is to give the player a sense of overcoming insurmountable odds." (Infinite Blades, [raw], https://infiniteblades.substack.com/p/dark-souls)

**Examples:** Burg, then Depths, then Blighttown is one long descent below the hub. Blighttown has an upper level of walkways and a lower swamp (https://en.wikipedia.org/wiki/Blighttown). Miyazaki on building it: the team began with large features "like the water wheel elevator" ([tool], https://soulslore.wikidot.com/das1-design-works).

**Rule:** give each dungeon one dominant direction (down into dread, or up towards a goal) and then a surprise ride that folds it back to the start.

## 5. Landmarks and finding your way without a map

**Sources**
- "The player must then commit to memory each of these directions rather than check the map for unexplored threads." (Daniel Silber, [tool], https://www.gamedeveloper.com/design/on-the-design-of-dark-souls)
- "Even when the wall isn't cream, those red ladders stick out (like a sore thumb)." (slickaria, [tool], https://slickaria.blog/2020/09/30/analysis-random-design-tidbits-from-a-dark-souls-level-undead-burg/)
- "I really like the way your eye is drawn to the different features like the revolving staircase elevator." (Miyazaki on Anor Londo, Design Works, [tool])

**Also:** the Level Design Book says of an Undead Burg drop that "dropping to the stairs acts as a landmark." ([tool], https://book.leveldesignbook.com/studies/sp/undead-burg, no byline, page marks itself unfinished)

**Rule:** one large readable object per region, one consistent mark for "you can climb or use this", and names players can give places.

## 6. Foes placed as lessons

**Sources**
- Upper Undead Burg rooftop ambushes, one enemy then two then four: "semi-predictable with standing enemy in suspicious doorway"; "not predictable, hidden enemies"; "Here it's possible to foil the ambush by attacking these hanging enemies early." ([tool], Level Design Book)
- "This is the second time within two minutes (tops) that the game does the doorway trick to us." (slickaria, [tool])
- "Each enemy and environmental component seems meticulously thought out" (Daniel Silber, [tool])

**Examples:** the bridge into the Burg fights as a chokepoint (Level Design Book). Undead Asylum: the boss is met early and may be fled, "dodge the boss's attacks and escape the first time" (Dom Ford as reported, [tool], https://en.wikipedia.org/wiki/Northern_Undead_Asylum). A tower archer over a melee fight adds ranged pressure (Level Design Book, "it elevates the archer apart from the other enemies").

**Rule:** show a trick in its plainest form, repeat it soon with a twist, then combine it with another foe or a ledge.

## 7. One-way drops

**Sources**
- "a path that, when first encountered, is a one-way locked door from one side" (Socratopia chapter, voice credited as Theo Langley, [tool], https://www.socratopia.app/library/game-design-compelling-en/chapter-15; weak source, possibly generated text)
- "After dropping down" routes in the Burg give "each path is separate and distinct" (Level Design Book, [tool])
- Depths: "Try dropping down the drain hole you saw first, as this is the safest entry point." and floor holes where "falling through them often leads to trouble." ([tool], https://darksouls.wiki.fextralife.com/Depths)

**Rule:** a drop commits the player; put the way back somewhere further on, and let some drops be chosen and some be traps that can be seen.

## 8. Risk beside reward

**Sources**
- "For one, the game uses items as bait." / "You'll occasionally see a dead body with an item in plain view, only to get jumped" (slickaria, [tool])
- "Because of the open-ended level design, however, there's always better armor, better weapons, and better items available if you trek off in a different direction" (James Lucas, [raw])
- "Many of the paths and shortcuts are completely optional" (Jim Mander, [tool])

**Examples:** Burg broken-bridge jump to a light crossbow, never taught (Level Design Book). Sen's: a chest in the alcove that shelters from a boulder is a mimic (Boudreau, [raw]). Sen's tar pit below the catwalks holds strong enemies and loot and may be skipped (fextralife Sen's page, [raw]).

**Rule:** show the prize before the danger, keep the dangerous branch optional, and now and then betray the obvious prize once.

## 9. How areas join: routes and the master key

**Sources**
- "It was made to connect with areas in every direction." (Satake on Firelink, Design Works, [tool], https://darksouls.wiki.fextralife.com/Dark+Souls+1+-+Design+Works+Interview)
- "It's a small area but it connects to many different places and has many hidden spots." (Miyazaki, same page, [tool])
- "if you picked the Master Key as your starting gift, you can open a door that leads to the Darkroot Garden or Blighttown." (James Lucas, [raw])

**Examples:** from Firelink: stairs to the Burg, stairs under the graveyard to the Catacombs, a lift down to New Londo, a lift up to the Parish (https://darksouls.wikidot.com/firelink-shrine). Depths door opens with the key from the Capra Demon (fextralife Depths). Design Works also records loss: "we had to remove some routes in the final game" (Satake, [tool]).

**Rule:** a small calm hub with several exits, keys as the only gates, and one optional item that lets a knowing player reorder the route.

## 10. Traps

**Sources**
- "We almost tried hard to make them obvious and create things that screamed 'trap,'" (Masanori Waragai, quoted by Ian Boudreau, [raw])
- "Miyazaki himself thought to make the steps look worn down and rounded in the stairways where boulders will roll down to crush you, as a way to warn players" (Boudreau, [raw])
- "luring its rather fierce guardians into the traps" and "Traps are reset, including the boulders, when you die or when you load the game. They won't reset if you rest at a bonfire" ([raw], https://darksouls.wikidot.com/sen-s-fortress)

**Also:** Waragai: "The pendulums, rolling boulders and other major traps were all there from the start." ([tool]). On worn steps Miyazaki answers "I doubt people would be able to pick up that on that small detail, especially on their first time through." and Waragai that diligent players will, having seen boulders by then ([tool], soulslore).

**Examples in Sen's:** first room, a floor plate fires arrows down the central stair and can kill the two serpent soldiers standing there; swinging axes over railless catwalks with a lightning caster; boulders from a central loader that a lever re-aims, one breaking a wall to free a prisoner; a lift that rises into ceiling spikes (fextralife and wikidot Sen's pages, [raw]).

**World-state machine, New Londo:** a lever behind a key door drains the water: "After draining the water from the ruins, the elevators in both buildings will become operational." ([tool], https://darksouls.wikidot.com/new-londo-ruins).

**Rule:** traps kill, and can be spotted beforehand only by something very faint; let them hurt foes; let at least one be a machine the player can turn to their own use; a big lever should change the map.

## 11. Pacing and relief

**Sources**
- Bonfires as "rare places of warmth in the game's dark fantasy world" (Miyazaki as reported, [raw], https://en.wikipedia.org/wiki/Dark_Souls_(video_game))
- The game sells "the hostility and reprieve" (Jim Mander, [tool])
- "The goal was for players to feel a real sense of \"I made it\" when they finally arrived in Anor Londo" (Boudreau reporting Miyazaki, [raw])

**Example:** the Burg's fog gate builds dread, gives an empty space, then the dragon swoops ("a giant dragon suddenly swoops down from nowhere", Level Design Book, [tool]). The breakable barricade hides a merchant as a breather.

**Rule:** alternate pressure with a safe, warm, distinct place, and end a hard climb with a view that is the reward.

## 12. Known faults to avoid

**Sources**
- "the later areas are noticeably less accomplished than the opening half."; "Lost Izalith's enormous lava-filled spaces offer little worth exploring."; "One mistimed step can send you into a pit and force another long run back to the boss." (Rafał Wierzbicki, [tool])
- "Not only does the area feel profoundly unfinished compared to everything else in the game" (Renan Fontes on Lost Izalith, [tool], https://www.thegamer.com/dark-souls-lost-izalith-walkthrough/)
- "I'd have to say that my greatest regret is the Bed of Chaos." (Miyazaki, Design Works, [snippet] for the full sentence; "my greatest regret is the Bed of Chaos" [tool], soulslore)
- "A lot of the side routes or shortcuts are so obscure that it's unlikely anyone would find them unassisted" (Jim Mander, [tool])
- Tomb of the Giants: "This area is pitch black save for some lava in the background" with "many pitfalls" ([tool], https://darksouls.wikidot.com/tomb-of-the-giants)

**Also:** after the warp unlocks in Anor Londo the areas spread out and the joined world weakens (Lucas, [raw]; Fontes, [tool]). Frame-rate drops in Blighttown's lift areas drew complaint (Wikipedia Blighttown, [raw]). No developer statement found on Izalith being rushed; a WhatCulture page claims it ([snippet]).

**Rule:** no wide empty hazard floors, no way back that is long and empty, and as much care in the last third as the first.

## Measurable numbers found

| What | Number | Source and grade |
|---|---|---|
| Bonfires listed in the whole game, with expansion and remaster | 41 (reader's count of the list; no total printed) | https://darksouls.wiki.fextralife.com/Bonfire [tool] |
| Of which: Undead Burg / Parish with Depths / Blighttown / Sen's | 1 / 1 / 1 / 1 on the beginner route list | same [tool]; the list is partial: it omits the Depths bonfire behind the master-key door |
| Tomb of the Giants bonfires | 2 on wikidot (3 on the fextralife list) | both [tool]; they disagree |
| Exits from the Firelink hub named on its page | 4 (Burg, Catacombs, New Londo lift, Parish lift) | wikidot Firelink [tool] |
| Upper Undead Burg sections | 3, each a critical path plus optional loops | Level Design Book [tool] |
| Rooftop ambush sizes in order | 1, 2, 4 enemies | Level Design Book [tool] |
| Player-opened shortcuts in Undead Burg | 2 | Ribbing and Melander thesis [snippet] |
| Doorway ambush repeated within | about 2 minutes | slickaria [tool] |
| Sen's Fortress rest points | 1, one level below the roof | PCGamesN [raw] |
| Lords' souls paths after Anor Londo | 4 | TheGamer (Lucas) [raw] |
| Design time for Sen's | idea fixed from the start, rough map took long | PCGamesN [raw] (no figure) |

No source read gives area sizes, rooms per area, or a loop count per area.
