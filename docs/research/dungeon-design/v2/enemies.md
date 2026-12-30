# Enemy catalogue for the dungeon guide (2026-12-30)

**Overruled (owner, chat, 2026-12-30):** we design on the assumption that the player dies often, with or without a sign beforehand, and plays stretches again from a save. Any rule below that asks for warnings, safe first meetings, or cheap failure is what the sources say, and isn't ours. Three things are ours: how easily a place kills follows its danger band, a trap can always be spotted though it's very hard, and nearly every dungeon ends with a short one-way way out.

## Findings first

1. **There are no constructs.** No bound kind, place fight or quest line has an automaton, golem or centurion
   (`newworld/sources/ecology/bindings.json`, `newworld/story/data/db/place_give.jsonl`, `story/design/quests/lines/`).
   The nearest things are the miregaunt (a walking mass of plants and masonry) and summoned creatures.
2. **One swing can kill a new character.** The player who belongs in D5 has about 250 to 440 health, by build. One without magic, in good armour, takes five to seven of the first and three or four of
   the second; a mage in robes takes two ([danger](../../../design/danger.md), "The player each band is for"; never judge against 100 health). As built between places, a D5 predator hits for 147 and a D5 giant for 273
   (`docs/design/ecology.md:232-245`). A dungeon's own placed foes are set by the place's files, not by this rule.
3. **Health never comes back by itself, stamina comes back fast, and there is no estus flask.** This is the frame for
   every fight (section A).
4. **Riposte and backstab are written for people and draugr only** by the mod's page ([N:114366]). The timed parry
   itself carries no such limit on its page and also sends arrows and spells back ([N:70240]). So
   `docs/design/dungeon-design.md:611-612` ("A parry works on people and draugr only and not on beasts") is PARTIAL: it
   is right for the execution, and unsupported for the parry.
5. **Several creatures are far too big for rooms.** Giant snake 39.8 m, kraken 23.3 m, swamp leviathan up to 20 m,
   sharks up to 18 m, centipede up to 14.9 m, giant spider up to 10.5 m (`newworld/sources/ecology/bodies.json`).
6. **The hydra is the one enemy with written boss phases** ([N:63082]; `story/design/quests/lines/main-plot.md:680-684`).

**The live docs on this subject.** `docs/design/ecology.md` (where creatures stand, how hard they hit; confirmed here),
`docs/design/dungeon-design.md` sections 6 and 11 (superseded where it says every trap can be seen first and foes are
met first where watched: owner-brief.md, 2026-12-30), `story/lore/topics/fauna-hazards.md` and
`ecology-encounters-loot.md` (lore; confirmed). The one doc to edit is the dungeon guide,
`docs/design/dungeon-design.md`.

## How to read this

- Cites: **U:Page** is `https://en.uesp.net/wiki/Skyrim:Page`; **N:id** is
  `https://www.nexusmods.com/skyrimspecialedition/mods/id` (description read through Nexus's API, 2026-12-30);
  **FH** is `story/lore/topics/fauna-hazards.md`; **EE** is `story/lore/topics/ecology-encounters-loot.md`;
  **EC** is `newworld/sources/ecology/` (regions, bindings); **PG** is `newworld/story/data/db/place_give.jsonl`.
- "As built" means in the ecology or place data. "As planned" means in a design, quest line or lore page only.
- **Body** is the base behaviour family our Precision file measured for that creature
  (`newworld/sources/precision/blocks.json`), with the attack types it lists. A UESP note on a base creature describes
  Skyrim's animal; the mod's copy may differ, and where a mod page speaks it wins.
- Size is nose to tail in metres (`EC/bodies.json`).
- **Blow** is the hardest hit of an ecology-placed copy at D2 / D5: small or insect 7.5 / 21, game 19 / 52,
  predator 52 / 147, giant 97 / 273. Every kind hits for 7.5 in D1. Health, foe levels and the player each band is for are
  in [danger](../../../design/danger.md), "The bands".
- Lines headed **Rooms, With, Ambush** are design proposals of mine, not facts about the game. A proposal that needs a
  creature to start hidden, break out, drop in or wait dormant needs one trial before anything rests on it.
- Traps named are Skyrim's own, as counted in `docs/research/dungeon-design/skyrim-dungeons-measured.md:186-206`:
  plate, dart port, swinging blade, ram wall, spear, bear trap, tripwire, bone chimes, falling rock, falling floor,
  oil pool, hanging oil lamp, gas, fire plate, flamethrower, magic caster.

## A. What decides a fight in our game

### Combat mods

| Thing | What it does | Source |
|---|---|---|
| Base | The owner's collection xyf1u3 "Soulsborne Combat": "you're playing a soulsborne game but easier. No estus, though." It has the dodge clips, attack stamina cost, commitment to attacks (SkySA), sweeping hits, hitstop, guard counter, lock-on, HUD and movesets | collection page `nexusmods.com/games/skyrimspecialedition/collections/xyf1u3`; `mods/dependencies.json` rows marked "collection xyf1u3" |
| Dodge | TK Dodge RE: tap sprint. Eight ways while a direction is held; a short hop back when standing still. Stamina is spent only when the dodge plays. It has untouchable frames. It may be used out of a stagger (the installed option) | [N:56956]; `mods/dependencies.json` (`tk-dodge-re` pick, `dynamic-dodge` settings_why) |
| Attack after a dodge | An attack pressed during a dodge is held up to 0.6 s and plays as the dodge ends | `skse/ArgoniaDodgeBuffer/ArgoniaDodgeBuffer.ini:5` |
| Stamina | Attacking costs stamina; at nothing the player cannot block or attack; power attacks need the cost in hand. NPCs ignore these limits | [N:32996] |
| Stamina return | A flat 50 points a second, in and out of a fight (our plugin) | `ArgoniaDodgeBuffer.ini:32-39` |
| Commitment | SkySA attacks, with longer chains; one press for a power attack | [N:31390], [N:60878] |
| Poise | Chocolate Poise, author's settings: at zero poise the actor staggers, harder for a harder hit, then poise is full again. Pool is mass plus half of armour; full refill over 30 s; a creature's poise damage is its physical damage; enemies do 1.5 times poise damage to the player. Bars can show on TrueHUD | [N:70478]; `mods/dependencies.json` `chocolate-poise` |
| Parry | A block bash at the moment of the hit, window 0.02 to 0.5 s. It staggers the attacker, costs no stamina, and sends projectiles back | [N:70240]; `mods/dependencies.json` `elden-parry` |
| Riposte | One parry opens an execution. People and draugr | [N:114366]; `rim-parry-one-parry` row |
| Backstab | A light attack from behind (within 60 degrees, 200 units) on a hostile living actor plays the execution | `ArgoniaDodgeBuffer.ini:22-28` |
| Guard counter | Block a hit, then power attack | [N:65579] |
| Lock-on | True Directional Movement target lock on the right stick click, with eight-way movement | [N:51614]; `mods/dependencies.json` `true-directional-movement` |
| Hit volumes | Precision: hits land where the weapon or jaw actually is, for creatures too (our own file, one block per body type) | [N:72347]; `docs/research/mods/skyrim-combat-traversal.md:35` |
| Water | Foes follow into water and fight; player and foes attack and cast while swimming. Water slows by depth; full heavy armour sinks | [N:137744], [N:192032] |
| Climbing | FreeClimb: walls, wall running, leap catches, mantling ([N:193552]). Falling at zero stamina is **as planned**, not yet built (`docs/phases/next-big-session.md`) | |

A dodge's stamina cost and its untouchable time are the mod's shipped values in `tk-dodge.toml`; our files change only
the key.

### Healing

- Health does not regenerate (`ArgoniaDodgeBuffer.ini:32-39`; ability `ARG_NoHealthRegen`,
  `tools/ArgoniaPlugin/Combat.cs:24-41`). Potions, spells and food heal.
- Restore potions work over 10 seconds and do not stack (Apothecary, [N:52130]). So drinking is not an instant reset.
- Healing spells are Restoration. **As planned**, the magic plan adds a Healing Sap power (10 a second for 30 s,
  `newworld/sources/magic/magic.json:516`).
- There is no flask that refills and no bonfire.

### Saving

- **As planned and as built:** nothing of ours limits saving. No plugin in `skse/` and no setting written by
  `infra/gpu-box/stack.ps1:149-185` touches it. `dungeon-design.md:782` says "People save when they like. We don't
  fight it."
- The owner's loop is die and reload a save (`docs/research/dungeon-design/v2/owner-brief.md`). So the guide should
  plan the distance from the last likely save to the danger.

## B. The catalogue

Each entry: **Is** (size, body, status), **Lives** (regions, places, who keeps or fears it), **Fights**, **Answer**,
**Rooms** (bad / easy), **With** (two of ours and a trap), **Ambush**.

### Water

**1. Crocodile** (small, young, mud, salt and bull)
- Is: predator, 4.7 to 7.8 m, fish body (bites). Blow 52/147. As built.
- Lives: 12 regions and many places (ayiin, farm pans, velothi ruins, outpost-23-m64 pit). The Dead-Water tribe keep
  them; they come inside town limits (FH:20; EE:79).
- Fights: groups of 1 to 3; fast (FH:20); bites; stays in or by water.
- Answer: stay on stone above the water; fight it head-on only with room to dodge sideways.
- Rooms: bad, waist-deep hall with no ledge / easy, a dry stair it must climb.
- With: ripper eel, hackwing; a falling floor that drops into its pool.
- Ambush: from your flank, out of dark water beside a narrow causeway.

**2. Slaughterfish** (river and reef)
- Is: small, 1.2 m, fish body. Blow 7.5/21. As built.
- Lives: nearly every flooded hall, canal and wreck (PG). Argonian divers share the water with them.
- Fights: 2 to 5; small, hostile, hard to reach from above (U:Slaughterfish).
- Answer: spells or bow from the edge; cross fast; do not stop in deep water.
- Rooms: bad, a long submerged passage with one air pocket / easy, a gallery above the pool.
- With: dreugh, crocodile; a dart port across the swim line.
- Ambush: from below, in the middle of the only swim.

**3. Ripper eel**
- Is: small, 1.8 m, fish body. Blow 7.5/21. As built.
- Lives: brackish halls, sewers, Lilmoth canals. Trained against Argonian trespassers; repelled by eel-slime (EE:80).
- Fights: 1 to 3, in water.
- Answer: the slime (a lore counter; not built), or kill from the edge.
- Rooms: bad, a canal that is the way in / easy, a drained channel.
- With: smugglers on the walkway, crocodile; a falling floor over the canal.
- Ambush: from the side walls of a flooded corridor.

**4. Anglerfish** (stands in for sea snake and barracuda)
- Is: predator, 3.3 m, fish body. Blow 52/147. As built.
- Lives: Padomaic Ocean, Sea of Mists; wrecks. Sailors' fear: none recorded in our dossiers.
- Fights: "ambush predators that lure in prey with glowing" orbs ([N:87250]).
- Answer: treat an underwater light as a mouth; shoot the light first.
- Rooms: bad, a black hold with one glint that looks like treasure / easy, a lit seabed.
- With: slaughterfish, shark; a swinging weight on a wreck's rope (living tribes).
- Ambush: from ahead, behind its own lure.

**5. Sabretooth salmon and goliath grouper**
- Is: game, 2.8 to 3.6 m. Blow 19/52. Salmon defensive, grouper hostile as its author made it. As built.
- Lives: rivers and open sea (EC). Fished for food ([N:60270], [N:49523]).
- Fights: 2 to 5 (salmon), 1 to 4 (grouper); plain biters. Tuna, turtles and the whale are not foes.
- Answer: ignore or outswim.
- Rooms: bad, a tight flooded duct / easy, open water near a ledge.
- With: ripper eel, jelly; a spear trap at the duct mouth.
- Ambush: as bulk that blocks a swim while something worse comes.

**6. Shark** (mud shark to great white)
- Is: predator, 5 to 18 m, fish body. Blow 52/147. As built.
- Lives: salt regions; echo-deep's outer shelves (PG). Grows to whaling size.
- Fights: 1 to 3.
- Answer: do not fight in open water; dive for cover in a wreck or cave.
- Rooms: bad, a swim between two sea caves / easy, any gap narrower than it.
- With: stinging jelly, sea drake; a falling-rock cord that shuts the cave behind you.
- Ambush: from the blue side of an open crossing.

**7. Megalodon**
- Is: giant, 7.4 m. Blow 97/273. As built, open sea only.
- Lives: Padomaic Ocean, Topal Bay. Ships steer round them ([N:59005]).
- Fights: alone; patrols a set path ([N:59005]).
- Answer: watch the circuit; cross behind it.
- Rooms: bad, a sunken plaza it circles / easy, none needed: do not put it indoors.
- With: shark, jelly; no trap.
- Ambush: a shadow that arrives on its round while you loot.

**8. Sea drake**
- Is: giant, 5.6 m, fish body. Blow 97/273. As built.
- Lives: deep water off Lilmoth; amalaja's pool, shipwreck dens (PG). "Incredibly dangerous for swimmers" (EE:83).
- Fights: alone.
- Answer: stay out of the water; dive only when it is at the far side.
- Rooms: bad, a deep pool round a small island / easy, a shallow shelf.
- With: slaughterfish, dreugh; a hanging lamp over an oil slick on the water (trial).
- Ambush: from under the wreck ribs as you surface.

**9. Kraken (giant squid)**
- Is: giant, 23.3 m, spider body data (bites and chops). Blow 97/273. As built as a fight at Southwatch Keep.
- Lives: a sea cave under the bluff (PG). Lore: none recorded in our dossiers.
- Fights: alone, night in the wild.
- Answer: fight from rock above; it is a set piece, not a swim.
- Rooms: bad, a low ledge at the waterline / easy, a gallery high above.
- With: slaughterfish, dreugh; falling rock it can be baited under.
- Ambush: from below the only landing.

**10. Dreugh** (land, mating, broodmother)
- Is: predator, 2.8 to 3.5 m, spider body data. Blow 52/147. As built.
- Lives: shore, wrecks, flooded crypts (PG, many). Hunted for wax and hide; Dunmer history with them ([N:139898]).
- Fights: pincers and shock spells; a hard shell that turns most common weapon blows; solitary ones lie submerged at
  banks to ambush ([N:139898]). Groups of 1 to 2.
- Answer: get behind it, use spells or heavy hits, resist shock.
- Rooms: bad, standing water (shock at close range) / easy, dry stairs with a pillar.
- With: slaughterfish, mudcrab; a ram wall it can be lured in front of.
- Ambush: rising from knee water in front of the thing you came for.

**11. Swamp jelly and stinging jelly**
- Is: small to 2.8 m, netch body (tentacle lashes). Blow 7.5 to 52/147 by record class. As built.
- Lives: rootland pools, open sea. Mostly docile friends of travellers; gas bladders ferment daril; Deepmire breeds
  kill on brief contact (EE:81).
- Fights: the netch base defends itself with tentacle strikes that carry shock and turns slowly (U:Netch); 2 to 6
  stinging ones in salt water.
- Answer: go round; do not provoke the calm breed.
- Rooms: bad, a flooded shaft full of them / easy, a wide pool.
- With: shark, leech; a gas pocket.
- Ambush: the harmless-looking one in a region where it is not harmless. Same shape, opposite meaning.

**12. Leeches** (small swamp leech, medium, large, giant)
- Is: insect class, 1.8 to 4.8 m, horker body (bites, lunges). Blow 7.5/21. As built.
- Lives: swamps; flooded cellars and lower tiers (PG). Used in medicine; carry disease ([N:104589]).
- Fights: 1 to 4, in water and mud. Base horker: very slow on land, much faster in water (U:Horker).
- Answer: fight them from dry ground; do not wade past.
- Rooms: bad, waist-deep root trap / easy, a raised walkway.
- With: medusa, bog blight; a bear trap under the water line.
- Ambush: several from under the mud where the ceiling is low and dodging is slow.

**13. Swamp leviathan** (and its young)
- Is: giant, 1.2 to 20 m, cat body data (bites, swipes). Blow 97/273. As built.
- Lives: Banujha, Ultherus, a tunnel's end at yalugo (PG). "Very, very dangerous"; its skeletons litter Deepmire
  (FH:15).
- Fights: alone; white blind eyes in lore (FH:15).
- Answer: walk quietly past (trial for hearing), or do not wake it.
- Rooms: bad, a long straight tunnel / easy, a cross passage too small for it.
- With: leech, rats in its carcass (FH:44); falling rock.
- Ambush: the end wall of the tunnel is its face.

**14. River naga beast**
- Is: predator, 2.5 m. Blow 52/147. As built.
- Lives: Banujha, Nushara. Kept by the Naga (EC bindings note).
- Fights: 1 to 3, brackish water.
- Answer: separate it from its handlers.
- Rooms: bad, a ford under a Naga ledge / easy, a narrow dry passage.
- With: Naga spears, Naga casters; a tripwire bell that brings it.
- Ambush: loosed from a water pen behind you.

**15. Voriplasm**
- Is: giant class, 0.9 to 1.4 m, horker body. Blow 97/273. As built.
- Lives: Murkwood, Ultherus; many cellars and galleries (PG). "Strip you to the bone by the second syllable"; leaves
  small bones; crosses a pool as if it were a pool (FH:18; EE:76). A sorcerer once lived in one.
- Fights: alone, close in.
- Answer: read the small bones; never let it touch; kill from range.
- Rooms: bad, a dead-end chamber with a flat green floor / easy, a long hall.
- With: skeever-sized marsh rats, restless dead; a fire plate or oil pool.
- Ambush: it is the floor of the room with the chest.

### Shore, mud and dry ground

**16. Mudcrab and burglar crab**
- Is: small, 1.2 to 1.9 m, mudcrab body (claw pinches). Blow 7.5/21. As built.
- Lives: shores everywhere. Food.
- Fights: 1 to 4; hide as small rocks; arrows bounce off; poor swimmers (U:Mudcrab). The burglar crab wears a pot.
- Answer: melee, not arrows.
- Rooms: bad, a ledge where a stagger drops you / easy, anywhere flat.
- With: king crab, dreugh; a hinge trigger hidden among the rocks.
- Ambush: the rock or the pot by the loot that gets up.

**17. King crab (giant mudcrab)**
- Is: giant, 2.5 to 3.7 m. Blow 97/273. As built; the Coldbrine Mine burrow fight in the Chainbreakers' first quest.
- Lives: beaches, burrows (PG, several). Lore fear: none recorded.
- Fights: alone; heavy pinches.
- Answer: circle it; lure it from the burrow and slip past (the quest allows it, chainbreakers-newworld.md:283).
- Rooms: bad, a gallery one crab wide / easy, open pit with a rock to circle.
- With: mudcrabs, smugglers; a falling rock over its burrow.
- Ambush: from a side burrow, sideways across your line of retreat.

**18. Giant spider crab** (and king)
- Is: game, 8.7 to 13.9 m, mudcrab body. Blow 19/52. As built.
- Lives: coasts, drains, spring caves (fort-rustmoth). Prized meat ([N:49521]).
- Fights: 2 to 6; long claws that stab like lances ([N:49521]).
- Answer: shield, or bow from range ([N:49521]).
- Rooms: bad, a low drain where young ones come from both ends / easy, a gap the big one cannot enter.
- With: king crab, slaughterfish; a spear trap.
- Ambush: claws through a grating or arch before the body is seen.

**19. Haj mota**
- Is: game, 5.9 to 8.3 m, mammoth body (butts, stamp). Blow 19/52 as game class. Defensive. As built.
- Lives: Banujha, Lake Ulaish; dens at abandoned-village-2-m104. Shells make shields and bowls; butcher eels are said
  to swallow them (FH:22; EE S1).
- Fights: 1 to 2; defends itself.
- Answer: leave it alone, or flank; do not stand in front.
- Rooms: bad, its den, mouth behind you / easy, anywhere with a ledge.
- With: crocodile, leech; a bait that walks it through a weak wall (lore: it follows plants; trial).
- Ambush: the "boulder" or mound in the den that stands up.

**20. Elder haj mota**
- Is: giant, 8.3 m. Blow 97/273. As built.
- Lives: Ultherus Swamp.
- Fights: alone, defensive; one butt at D5 is death.
- Answer: walk round.
- Rooms: bad, a bridge it can fill / easy, pillars.
- With: moon adder, bog blight; a ram wall beside its path.
- Ambush: asleep looking like an islet on the only crossing (trial).

**21. Megalania**
- Is: predator, 8.2 m, cat body. Blow 52/147. As built.
- Lives: coasts, fort-reedmoth's hot rooms (PG). Venom sought by assassins ([N:109174]).
- Fights: 1 to 3; bite that bleeds and poisons ([N:109174]).
- Answer: cure poison in hand, heavy armour, punish after the lunge.
- Rooms: bad, hot narrow rooms / easy, a stair it cannot turn on.
- With: spitting lizard, death hopper; a tail-height tripwire.
- Ambush: lying along a wall in shadow, head toward the way you must return.

**22. Alit**
- Is: game, 2.1 m, dog body (bites). Blow 19/52. As built.
- Lives: grass and scrub; drum room at outpost-28-m86; dens (tribal-camp-28-m76).
- Fights: 1 to 3, day; all jaw.
- Answer: sidestep and hit the flank.
- Rooms: bad, tall grass / easy, a doorway.
- With: kagouti, hackwing; a bear trap in the grass.
- Ambush: from long grass beside a path, two on one side.

**23. Kagouti**
- Is: game, 2.2 m, dog body. Blow 19/52. Defensive. As built.
- Lives: open ground; Morrowind's apex beast ([N:27521]).
- Fights: 2 to 4; defends itself.
- Answer: do not crowd the herd.
- Rooms: bad, a narrow gully / easy, rocks to get up on.
- With: alit, smugglers who drive them; a gate that looses them.
- Ambush: penned animals released into the lane behind you.

**24. Bog dog**
- Is: predator, 1.5 m, dog body (bites). Blow 52/147. As built (Mihail's nix-hound).
- Lives: bush regions. Pack hunters with plants growing on their backs; tameable; dung in a luck brew (EE:82). The base
  wolf circles behind its prey (U:Wolf); the nix-hound hunts in packs ([N:54358]).
- Fights: 3 to 5.
- Answer: back to a wall; take them one at a time.
- Rooms: bad, an open room with cover they can ring / easy, a doorway.
- With: tribal hunters, death hopper; bear traps between the bushes.
- Ambush: a clump of moss that is a dog, then the rest behind.

**25. Wild boar (brush boar and old tusker)**
- Is: game, 1.5 to 2.9 m, boar body (charges and bites). Blow 19/52. Defensive. As built.
- Lives: swamp forest; lilmothiit-ruin-10-m103's hall (PG).
- Fights: 1 to 3; charges.
- Answer: dodge late and sideways; let it pass.
- Rooms: bad, a long straight hall with no alcove / easy, pillars.
- With: viper, bog dog; a spear trap it can be led onto.
- Ambush: down a straight run from the dark end while you face a chest.

**26. Stalker cat (jaguar, panther, leopard)**
- Is: predator, 2.4 to 2.7 m, cat body (bites, paw swipes). Blow 52/147. As built.
- Lives: jungle; one behind its own gate at outpost-23-m64.
- Fights: 1 to 3. Base sabre cat: very fast, turns slowly, dislikes water (U:Sabre_Cat).
- Answer: do not run; dodge around it; use water.
- Rooms: bad, open canopy floor / easy, knee water or a tight turn.
- With: tree viper, tribal archers; a tripwire that opens its gate.
- Ambush: from behind, after you pass a root arch.

**27. Spike ox**
- Is: game, 3.3 to 7.3 m, mammoth body. Blow 19/52. Defensive. As built.
- Lives: Barsaebica, Valley of Storms. Herds.
- Fights: 2 to 5; butts and stamps.
- Answer: give them room. Base mammoth will not cross deep water (U:Mammoth); the copy's habit is its own.
- Rooms: bad, a corral / easy, any ledge.
- With: hackwing, raiders who goad them; a gate that opens the pen.
- Ambush: a herd across the only lane while an archer works.

**28. Spiny behemoth (Xal-Krona kin)**
- Is: giant, 2.5 to 6.2 m. Blow 97/273. As built.
- Lives: Okuwun-Rahei; the root-knot at outpost-1-m75. Hist-made Argonians that can speak and spew corrosive sludge in
  lore (FH:28). The main quest's Last Warden is one (**as planned**, FH:30).
- Fights: alone; immense strength (FH:28).
- Answer: dodge, never block; punish the recovery; it may be talked to (lore).
- Rooms: bad, a ring with no cover / easy, roots thick enough to put between you.
- With: Hist zealots, voriplasm; an oil lamp above its stand.
- Ambush: standing among the roots as part of them until you touch the sap.

**29. Wamasu**
- Is: giant, 6.1 to 10.5 m, dog or cat body (bites, side swipes). Blow 97/273. As built.
- Lives: 5 regions; a mother with young in velothi-ruin-23-m73; nests at outpost-m7-m77. Handlers use Hist-sap
  insulated prods; hide and organs make tarps and lanterns; offerings to the great one to stop floods (FH:14; EE:71).
  Eggs crackle while they grow and go quiet when ready.
- Fights: alone, or with young; lightning in lore, which makes a whole pool lethal.
- Answer: get out of the water; listen to the eggs.
- Rooms: bad, a flooded hall (shock through water needs a trial) / easy, dry high ledges.
- With: its young, Sarpa warriors; a magic caster trap set to shock.
- Ambush: dormant under a rubble heap below the largest hall.

**30. Storm wamasu**
- Is: giant, 7.0 m. Blow 97/273. As built, night, Valley of Storms.
- Fights: alone; the storm-charged great one.
- Answer, rooms, with, ambush: as 29; one per place at most, in the open where its light shows in the dark.

**31. Giant snake (kaj-thux, feather-serpent)**
- Is: predator or giant, 39.8 m, dragon body data (bites, tail, wing). Blow 52 to 97 / 147 to 273. As built.
- Lives: 17 regions and many ruins (PG); Tarak-Shan's altar. Argonians use the hide; one swallowed a botanist who cut
  his way out (FH:19; EE:78).
- Fights: 1 to 2; strikes from head and tail.
- Answer: stay close to its middle, away from both ends.
- Rooms: bad, a great hall with columns it winds through / easy, a passage narrower than its head.
- With: bog dog, restless dead; a ram wall it can be lured before.
- Ambush: a coil you take for a root, then the head from the other side.

**32. Moon adder and tree viper**
- Is: small, 1.6 to 2.4 m, ice wraith body (strikes). Blow 7.5/21. As built.
- Lives: canopy and bush; under floors at outpost-m17-m97. Moon adder venom goes into daril (EE S1).
- Fights: 1 to 3; venom. Base ice wraith circles and darts (U:Ice_Wraith).
- Answer: lock on, strike once, keep cure poison.
- Rooms: bad, a crawlway with roots at head height / easy, bare stone.
- With: stalker cat, bog blight; a falling floor into a nest.
- Ambush: from a niche beside the lever.

**33. Death hopper (and dragon frog)**
- Is: small, 0.5 m, very little. Blow 7.5/21. Defensive. As built as frogs; the lore's ambush from water and spitting
  are not in the record's attacks that any file of ours lists.
- Lives: Gideon country, pools. Very poisonous, lurks under water, spits, packs; vocal sacs go into Sul-Xan armour
  (EE:61, 73).
- Fights: 2 to 5. **As planned** they are a ranged poison pack; **as built** they are small frogs.
- Answer: keep moving.
- Rooms: bad, stepping stones / easy, dry floor.
- With: leech, bog dog; a gas pocket.
- Ambush: needs a spit spell of ours first (trial). Use as dressing and noise until then.

**34. Spitting lizard (dragling)**
- Is: small, 1.5 to 2.5 m, skeever body. Blow 7.5/21. Defensive. As built.
- Lives: rock regions; sand terraces at sunken-ruin-30-m101.
- Fights: 1 to 3.
- Answer: rush them.
- Rooms: bad, ledges above a narrow stair / easy, one floor.
- With: megalania, lamia; falling rock.
- Ambush: off side ledges as you climb.

**35. Rootworm**
- Is: giant, 8.9 m, centipede body. Blow 97/273. Defensive. As built. The one at outpost-m16-m68 is a fight; elsewhere
  it is transport (EE:84).
- Fights: alone.
- Answer: find another way for it or the player; do not make a habit of killing transport.
- Rooms: bad, the tunnel it fills / easy, side galleries.
- With: voriplasm, Root-Folk hunters; a rock fall.
- Ambush: heard behind the wall long before it breaks into the lane (the break is a trial).

**36. Marsh rat**
- Is: small, 1.1 m, skeever body. Blow 7.5/21. Defensive. As built.
- Lives: cellars, barges, kilns. Base skeever attacks on sight and often carries a disease (U:Skeever).
- Fights: 2 to 6.
- Answer: sweep attacks take several.
- Rooms: bad, a flue on your knees / easy, open room.
- With: voriplasm, leviathan carcass; bone chimes they set off.
- Ambush: out of stacked crates while something larger hears the noise.

**37. Shroom beetle**
- Is: small, 0.9 m. Blow 7.5/21. As built.
- Lives: bush; white halls at outpost-2-m96. Glows in deep places ([N:69828]).
- Fights: 1 to 3.
- Answer: stamp them out; watch for the one that is not glowing.
- Rooms: bad, dark fungus garden / easy, lit hall.
- With: spiders, robbers; gas.
- Ambush: a glow that reads as a harmless lamp.

**38. Giant spider** (forest, blind, pale, brood-mother)
- Is: predator, 5.4 to 10.5 m, spider body (bites, chops). Blow 52/147. As built.
- Lives: jungle, mines, silk halls (PG, many). The pale and blind ones are place records.
- Fights: 1 to 2 wild, up to 8 in places. Base frostbite spider spits poison at range and leaps (U:Frostbite_Spider);
  our forest spider has no frost.
- Answer: break line of sight from the spit; cure poison; hit after the leap.
- Rooms: bad, silk galleries with holes above / easy, a doorway the big one cannot pass.
- With: restless dead, vipers; a hanging oil lamp over webbed oil.
- Ambush: from the gap behind the timber door, or above it (drop needs a trial).

**39. Giant centipede**
- Is: insect class, 0.3 to 14.9 m, centipede body (bites, head bashes, chops). Blow 7.5/21 as insect class. As built.
- Lives: rock and ruins; book tunnels, lowest vaults (PG, many).
- Fights: 1 to 3. Base chaurus: acid spit, and will not cross water (U:Chaurus); check the copy before using water.
- Answer: strike the side; keep out of the coil.
- Rooms: bad, a long low tunnel / easy, a room with a water channel.
- With: rats, Kothringi skeletons; a swinging blade across its run.
- Ambush: out of a wall niche at chest height behind you.

**40. Kotu gava**
- Is: insect, 1.4 to 4.0 m. Blow 7.5/21. As built.
- Lives: marsh; upper cells at farm-18-m110.
- Fights: 2 to 6.
- Answer: sweep attacks, stand still and time them.
- Rooms: bad, narrow beam over a drop / easy, floor.
- With: mosquito, crocodile; a falling floor.
- Ambush: rising off a ceiling cluster when you cross the beam.

**41. Giant mosquito**
- Is: insect, 3.8 m, flying body (strikes, dives). Blow 7.5/21. As built.
- Lives: canopy.
- Fights: 1 to 3, day; dives.
- Answer: hit on the dive, or shoot.
- Rooms: bad, a high shaft while climbing / easy, low ceiling.
- With: death hopper, spider; a ledge with a dart port.
- Ambush: while you hang on a wall (FreeClimb gives no hands to fight).

**42. Hackwing**
- Is: predator, 4.7 to 9.5 m, flying body. Blow 52/147. As built.
- Lives: 12 regions, towers, cliffs, roof beams (PG, many). Saw beaks; hide prized; hunters train them with a padded
  club and a whistle (FH:42; EE:72).
- Fights: 2 to 5; lore: wounds, flies off, returns when you have bled (FH:42). The mod's copy fights as a flyer.
- Answer: do not stand in the open; get under a roof; a bow.
- Rooms: bad, broken tower stair open to the sky / easy, any hall with a low roof.
- With: pirate lookouts, lamia; a ram on the stair.
- Ambush: from the sky as you step onto the exposed ledge.

### Humanlike beasts and Hist things

**43. Medusa (and gorgon)**
- Is: predator, 2.7 to 3.2 m. Blow 52/147. As built.
- Lives: Murkwood; the lime gallery at outpost-6-m77 (FH:23).
- Fights: mostly as an archer; poisoned hands up close; turns a target to stone with a shout ([N:100485]). Very
  aggressive, weak in defence ([N:100485]). 1 to 3.
- Answer: cover against arrows, close in, break the shout by getting behind a pillar.
- Rooms: bad, a long open gallery / easy, dense trunks.
- With: spiders, vipers; a plate that stops you where she can see.
- Ambush: from a ledge over the pool while you look at the "statues".

**44. Lamia** (footsoldier, battlecaller, spellslinger, diva)
- Is: predator, 1.9 m, wispmother body (swipes, pushes). Blow record 5 unarmed, rescaled 52/147. As built.
- Lives: Barsaebica, Chixathe; the caverns under Loriasel (FH:24; PG).
- Fights: variants with fire, frost or shock ([N:50880]). 1 to 3.
- Answer: kill the casters first; parry the bolt back.
- Rooms: bad, a stage with galleries round it / easy, tight stair.
- With: the Enchanter's wraith, spitting lizards; a magic caster trap.
- Ambush: from both wings of a stage once you are at its centre.

**45. Lamia queen**
- Is: giant, 2.3 m. Blow 97/273. As built, one kind, Barsaebica.
- Fights: unique caster-fighter ([N:50880]); alone, with her brood.
- Answer: clear the brood, then close.
- Rooms: bad, sloping wet floor with her above / easy, level floor with pillars.
- With: brood lamias, crocodiles; a falling floor between you.
- Ambush: she is at the vault door you have been working toward.

**46. Miregaunt**
- Is: giant, 2.3 to 4.6 m, spriggan body (swipes). Blow 97/273. As built.
- Lives: Murkwood; the hollow under the slab at abandoned-village-9-m97. Part of the land, comes back when felled;
  a cavity in its middle holds a relic or a living thing; tied to the Hist (FH:16; EE:74).
- Fights: alone. Base spriggan: weak to fire (U:Spriggan); the copy's weaknesses are its own.
- Answer: fire; take what is in its chest; leave before it returns.
- Rooms: bad, a pit with walls of root / easy, stone floor with oil.
- With: wisps, bog blights; an oil pool.
- Ambush: the heap of masonry and vine you walked past on the way in.

**47. Marsh giant**
- Is: giant, 2.9 m, spriggan matron kin. Blow 97/273. Defensive. As built.
- Lives: Blackwood, Murkwood; on a hill after dark at logging-camp-m20-m107. A woodland spirit the Hist tells
  Argonians to avoid; its blood makes paint (FH:17; EE:75).
- Fights: only if struck.
- Answer: do not strike it.
- Rooms: bad, a fight where sweep attacks can clip it / easy, keep it out of the arena.
- With: raiders fighting near it, spiders; a ram wall that hits it and starts it.
- Ambush: it is the trap: hit it by accident.

**48. Grove guardian**
- Is: giant, 2.9 m, Skyrim's spriggan matron. Blow 97/273. Defensive. As built.
- Lives: Arnesian, Aunike, Chixathe.
- Fights: hides by blending into foliage and an invisibility spell; calls insects; poison spray with long reach; heals
  itself in a crouch and resists most damage while doing it; weak to fire (U:Spriggan).
- Answer: fire, and stop or wait out the healing.
- Rooms: bad, a long glade / easy, roots as cover at close range.
- With: stalker cat, bog dog; an oil pool round its tree.
- Ambush: a tree in the grove that was not a tree.

**49. Wisps**
- Is: predator class, 0.1 m, a light (one attack). Blow 52/147. As built.
- Lives: Valley of Storms; shining-stone halls at tribal-camp-m7-m80. Lure travellers to drown (FH:26).
- Fights: 1 to 6. Base wisps are passive until attacked (U:Wisp); check the copy.
- Answer: do not follow the light.
- Rooms: bad, dark flooded hall with stepping stones / easy, lit hall.
- With: wispmother, voriplasm; a falling floor under the light.
- Ambush: a light where a lantern should be, over deep water.

**50. Wispmother**
- Is: one boss in PG (outpost-m3-m83). **As planned** there; no ecology binding.
- Lives: an intelligence behind an anchor (FH:26).
- Fights: frost; weak to fire; on Skyrim's, appears only once her wisps are hurt (U:Wisp).
- Answer: fire; or leave the wisps alone.
- Rooms: bad, a round cold chamber with no cover / easy, pillars.
- With: wisps, bog blights; a fire plate she can be drawn over.
- Ambush: she is not there until you swat a wisp.

**51. Defensive beasts** (mountain goat, netch, otters, guar)
- Is: game or small; goat 1.5 m, netch 2.0 to 5.7 m, guar up to 2.5 m. As built.
- Fights: only if attacked (netch: strong tentacle strikes, shock, fast forward, U:Netch); otters flee ([N:49518]).
- Use: noise, a goat on a ledge that shoves, a netch hit by a careless sweep. Not a foe to build a room round.

### Undead and spirits

**52. Bog blight**
- Is: predator, 2.1 to 2.9 m, draugr body (weapons, fists, bash). Its record's fists hit 1.5; it is dangerous by
  number. As built.
- Lives: Murkwood, Tulmek, Ultherus, Blackwood; fort-willowmoth, outpost-m3-m83. An Argonian whose grave-stake came
  loose; "eat Nagas whole"; warded off by racks of oily spoiled meat that hide a living scent (FH:25; EE:77). Argonians
  dread it: raising is enslavement (`ecology.md:30-35`).
- Fights: 2 to 5, night in the wild; it has a draugr body, so one walk should show that riposte and backstab take.
- Answer: keep them in front; the meat-rack ward (not built); put the stake back (trial).
- Rooms: bad, a burial chamber entered from the middle / easy, a stair.
- With: leeches, wisps; a tripwire on the loose stake.
- Ambush: up from the mud on both sides once you take the thing on the stake.

**53. Argonian, Xanmeer and Naga skeletons**
- Is: predator, 2.0 m, draugr body, own weapons; Naga carry mauls. As built.
- Lives: rock and ruins of 5 regions; gandranen's tomb halls. The Fenlords' slaves and the old kings' attendants
  (`ecology.md:37-41`).
- Fights: 1 to 8. Base skeleton: immune to poison and paralysis, a quarter resistant to frost, frail (U:Skeleton).
- Answer: hit hard; do not waste poison.
- Rooms: bad, a hall of alcoves / easy, a single file passage.
- With: the Fenlord, giant centipede; a plate that drops a ram.
- Ambush: from alcoves behind you after you pass the throne.

**54. Bare skeletons of other peoples** (Kothringi, sailors, Dunmer, Ayleid and Imperial; flu-dead)
- Is: Skyrim's skeleton with that people's arms. As built (`ecology.md:42-45`).
- Lives: kothringi-ruin-m25-m80, orestheia, shipwreck-33-m67, nenria, tarak-shan (legion and defenders who fight each
  other until a living person comes).
- Fights: 1 to 8, swords, maces, spears.
- Answer: as 53; let two dead sides wear each other down.
- Rooms: bad, a barracks with three doors / easy, a gallery.
- With: the knight-captain's wraith, slaughterfish; bone chimes.
- Ambush: the dead at the table stand when the chime sounds.

**55. Wraiths and ghosts**
- Is: Skyrim's Dunmer ghost or Wayward Pass ghost with a fighter's kit (`ecology.md:46-47`); the Enchanter's wraith,
  Velothi lords, the Velothi priestess, the Drowned Captain's kind. As built as ghost records; most named ones
  **as planned** in PG and quest lines.
- Lives: vaults, under wells, kings' rooms. No Argonian settlement has raised dead.
- Fights: as a person with that kit; a named one casts. Undead take extra from fire and silver (U:Ghost).
- Answer: fire; turn-undead spells; riposte only if a trial shows the ghost takes it.
- Rooms: bad, a humming sealed room with one door / easy, open hall.
- With: skeletons, lamias; a flamethrower it stands behind.
- Ambush: walks out of the wall with the door already shut behind you (the shut is a place block).

**56. Raised thralls**
- Is: a living caster's dead servant, raised in the fight (House Cardruhn, `house-cardruhn.md:240,321`). **As planned.**
- Lives: ovezza, balormaak, kaochalit. The Argonians' worst crime.
- Fights: rises again while the caster lives.
- Answer: kill the raiser; a Circle or grave-iron stops them closing (house-cardruhn.md:287,422).
- Rooms: bad, rows of crates / easy, open floor.
- With: the necromancer, hired archers; a gate that separates you from him.
- Ambush: the body on the floor you walked over stands up between you and the door.

### Hostile people

All use Skyrim's or a mod's own people records and combat styles. Kit rises with the band (`ecology.md:174-190`).
They ignore the stamina limits ([N:32996]). They are the targets the riposte and backstab are written for ([N:114366]).

**57. Fighters** (bandits, outlaws, deserters, wreckers, pirates, slavers, smugglers; melee, two-handed, chiefs)
- Is: D2 level 10 to D5 level 50. As built.
- Lives: every region's lore group (`EC/npc_encounters.json`), towers, caves, ships. Deserters from Soulrest; Blackguard
  heirs at Blackrose; pirates of Topal. Townsfolk fear them by road.
- Fights: groups of 2 to 8; a chief who often carries the key (PG). Base bandits sometimes only attack on approach or
  demand payment (U:Bandit).
- Answer: parry and riposte; pull them one by one; kill the chief in his bed with a backstab.
- Rooms: bad, a gatehouse with them above and behind / easy, a doorway.
- With: archers, kagouti; a tripwire on their own stair, turned on them.
- Ambush: from behind stacked furniture as you reach the lamp.

**58. Archers and crossbows**
- Is: the "missile" records; delta smugglers carry crossbows. As built.
- Lives: with every group.
- Fights: keep their distance (U:Bandit).
- Answer: parry the shot back, close by the covered route, or climb to them.
- Rooms: bad, a bare causeway or bridge / easy, pillars and a stair up to them.
- With: any charger (boar, chief), crocodiles below; a swinging blade on the bridge.
- Ambush: from the far side, the moment you commit to the narrow crossing.

**59. Casters**
- Is: group spells as planned in `newworld/sources/magic/magic.json:605-707`, built on the `magic-ecology` branch
  (`docs/phases/nw-magic.md:44`): Sul-Xan familiar, soul trap, plague; Lut-Eileel and tribeless Naga poison; Fenlord
  dead frost and ward breaking; crystal-seekers lightning; Dunmer slavers firebolt, paralyse, familiar; deserters
  firebolt and fast healing; Kothringi dead silence; Blackguards fury and frenzy; fire-boiler at Percar Scar.
- Fights: from range, some summon.
- Answer: parry the bolt back; rush the healer; silence or cover.
- Rooms: bad, a ledge you cannot reach without a climb / easy, a room with cover to the door.
- With: fighters who hold you in their fire, restless dead; an oil pool you stand in.
- Ambush: a second caster behind the door the first one drew you through.

**60. Naga** (Dead-Water, tribeless, robbers)
- Is: Curse of Cipactli's Naga; spears, bows, glass spear for a leader. As built.
- Lives: Murkwood (Naga-Kur: a polity), roads, shrines, Karsh-Naal. Greatly feared; they keep wamasu and croc lore;
  they make weapons from their own dead (EE:36-47, 100-101).
- Fights: 2 to 6; long reach of spear; Naga-Kur casters conjure a crocodile (**as planned**).
- Answer: dodge in under the spear.
- Rooms: bad, a stack of shelves above the shrine / easy, a tight turn where a spear snags.
- With: river naga beast, crocodile; a spiked pit edge (spear trap).
- Ambush: from above on the arch as you cross beneath.

**61. Tribal warriors** (Paatru, Sarpa, Mine-Burners, Sul-Xan, Lut-Eileel, Hutan-Tzel)
- Is: Black Marsh tribal Argonian records. As built; Sarpa have no wings (`main-plot.md`, "Creatures and people").
- Lives: their own ground, never anonymous (EE:88-108). Sul-Xan sacrifice outsiders.
- Fights: 2 to 6, melee and bow; casters by group.
- Answer: read whose ground you are on; snares are theirs.
- Rooms: bad, their own camp with trap strings / easy, lure them onto their own traps.
- With: bog dogs, wamasu; snares, swinging weights.
- Ambush: from both banks of a trench.

**62. Ghost People (Veeskhleel)**
- Is: King of the Murkmire records. As built.
- Lives: Murkwood, Blight Bog; hatchery tiers at outpost-1-m81. Pale, live in the dark, steal eggs (EE:105). Every
  Argonian family fears them.
- Fights: 2 to 6, night; cast invisibility and calm (**as planned**, magic.json:605).
- Answer: bring light; strike the shimmer; do not put away your weapon when calmed.
- Rooms: bad, dark tiers with water and no rails / easy, one lit room.
- With: giant leeches, egg-mother; a bone chime that is your only warning.
- Ambush: behind you, after putting out the lamp you passed.

**63. Unbound, zealots and hired necromancers**
- Is: main quest cult (**as planned**, `main-plot.md`); Hist-root zealots (as built, Mire and withering as planned);
  House Cardruhn (**as planned**).
- Lives: Eurydike's barracks, wrecks, outposts, Teku-Sul; Cardruhn halls. Unbound carry paralysis poison
  (main-plot.md:71-73).
- Fights: as 57 and 59; Cardruhns raise the dead (56).
- Answer: take the poison for yourself; turn them and the dead on each other (main-plot.md:358-359).
- Rooms: bad, their fire with the dead's door behind it / easy, the passage between the two.
- With: skeletons, hydra (their enemy); a gate you close between parties.
- Ambush: paralysis poison from the dark, then the charge.

### The one great boss

**64. Hydra**
- Is: Skinwalker21's Hydra. **As planned** as the guardian of the Root, main quest 18, chosen by the owner
  (`main-plot.md:680-684`; row `hydra-skinwalker`).
- Fights: very poisonous, the air and water round it too; phases; when badly hurt it comes up with fewer heads, and the
  lost heads roam as sentries; strong regeneration ([N:63082]; main-plot.md).
- Answer: poison resistance; the side quests' rewards; kill sentries or they guard it.
- Rooms: bad, a flooded floor / easy, the ledge it cannot climb (`main-plot.md:779`).
- With: it stands alone; its sentries are the pairing; a gate to shut a sentry out.
- Ambush: none. It is shown.

### Planned or listed, and not a fighting actor as built

Fleshflies, gnat clouds, salt midges, fire beetles, torchbugs and cave bats are critter spawners or waiting on one;
swamp wyvern and crows are dropped (`EC/bindings.json`; `ecology.md:76-104`). Do not design a fight round them.

## C. Twenty openings, first ten seconds each

Intended designs. Every one that relies on a creature starting hidden, breaking out, dropping or being released needs
that step trialled once. Times are seconds.

**1. The wet stair**
1. 0: you step down to a flooded landing; a lamp burns on the far side.
2. 2: two slaughterfish show at your ankles; you turn to strike down.
3. 5: a crocodile (1) comes off your left from under the stair.
4. 7: a dodge in waist water is slow; the bite takes most of your health.
5. 10: the dry step is behind you, and you now know the left is deep.

**2. The meat rack**
1. 0: a burial room, a rack of rotten meat by the door, a stake with a silver band.
2. 3: you take the band; the stake tips.
3. 4: bog blights (52) get up, two ahead, one behind.
4. 7: your swing hits the front two; the third hits your back.
5. 10: the rack is within reach, and you did not ask what it was for.

**3. The chief's lamp**
1. 0: a chief (57) asleep on a chair under a lamp, back to you.
2. 3: you creep for the backstab.
3. 5: your foot finds his tripwire; a bell.
4. 6: an archer (58) on the gallery behind you looses.
5. 8: the chief rises into your face.
6. 10: you roll under the gallery, where the archer cannot see.

**4. The pale tiers**
1. 0: a dark hatchery; one torch behind you.
2. 2: a bone chime ticks with no wind.
3. 4: the torch goes out.
4. 6: a Ghost Person (62) strikes from behind.
5. 8: you spin and lock on; the target fades from sight.
6. 10: a second one hits from where the first stood.

**5. The causeway**
1. 0: a narrow causeway, an archer at the far end.
2. 2: you sprint; an arrow.
3. 4: half way, a swinging blade crosses; you stop for it.
4. 6: the second arrow takes you while you wait.
5. 8: a crocodile lifts its head beside the stones.
6. 10: the answer was to parry the arrow back from the start.

**6. The green floor**
1. 0: a chest at the end of a small cellar; fine bones on the floor.
2. 3: you walk to it.
3. 4: the floor behind you moves: a voriplasm (15).
4. 6: it lies between you and the door.
5. 8: you step onto the chest's plinth.
6. 10: an oil lamp hangs over the middle of the room.

**7. The silk door**
1. 0: a timber door, silk on its frame.
2. 2: you open it; three small shroom beetles glow.
3. 4: you step in to clear them.
4. 6: a giant spider (38) spits from the dark at the back.
5. 8: you back into the frame and catch on it.
6. 10: the second dose lands; you learn to shoot the lamp from outside.

**8. The roofless stair**
1. 0: a tower stair; sky above, a pirate calling below.
2. 3: you climb onto the open turn.
3. 4: a hackwing (42) dives from your right.
4. 6: the hit staggers you toward the edge.
5. 8: it flies off; a second comes from the left.
6. 10: the doorway four steps back has a roof.

**9. The boar run**
1. 0: a long straight hall; treasure at its mouth.
2. 2: you stoop to it.
3. 4: hooves from the far dark: an old tusker (25).
4. 6: you block; your poise breaks; you are flung back.
5. 8: it turns.
6. 10: the alcove you passed has a spear plate in front of it, and the boar does not know.

**10. The statues**
1. 0: a lime gallery with three stone figures.
2. 3: you walk among them looking for the switch.
3. 5: a medusa (43) speaks from the ledge above.
4. 6: you stiffen; a viper reaches your legs.
5. 8: her arrow lands.
6. 10: next time the broken figure is your cover from the ledge.

**11. The egg hum**
1. 0: a dry nest with glowing, crackling eggs and a chest.
2. 3: you cross the shallow pool.
3. 5: the crackle stops.
4. 6: the young wamasu (29) break out in front.
5. 8: the mother's lightning lights the far hall.
6. 10: your boots are still in the water.

**12. The drum room**
1. 0: a hide drum, a goat skull, two doors.
2. 2: you strike the drum to see what it does.
3. 4: a gate lifts beside you: an alit (22).
4. 5: you lock on to it.
5. 7: a second gate lifts behind: the other alit.
6. 10: the drum can be struck again, and it drops the gates.

**13. The captain's cabin**
1. 0: a drowned cabin with a strongbox and one small light.
2. 3: you swim to the light.
3. 4: the light is an anglerfish (4).
4. 6: you kick back; the door frame is small.
5. 8: a dreugh (10) fills it from outside.
6. 10: the deck planks above are broken: the other way up, to air.

**14. The sinking throne**
1. 0: a white throne, a dead king (53), still.
2. 3: you go for the offering at his feet.
3. 4: a plate clicks; the hall gate falls.
4. 6: Naga skeletons with mauls step from four alcoves.
5. 8: the king stands.
6. 10: one alcove is empty now, and it is a way out of the ring.

**15. The rope pen**
1. 0: a slaver's (57) pens, a prisoner calls you.
2. 2: you go to the lock.
3. 4: the caller's voice draws a caster's firebolt from the loft.
4. 6: two fighters close off the aisle.
5. 8: you parry the second bolt back up.
6. 10: the pen beside you holds kagouti, and its latch is in reach.

**16. The dead war**
1. 0: you come on legion dead and defender dead fighting in a mine drift.
2. 3: both lines turn to you.
3. 5: you back off; they turn on each other again.
4. 7: you try to slip past.
5. 9: a spear from either side.
6. 10: the upper plank run goes over them, past a gas pocket.

**17. The root that bites**
1. 0: a great round hall wound with roots.
2. 3: you step over one.
3. 4: it moves: a giant snake (31).
4. 6: the head comes from behind a column on your right.
5. 8: you dodge into the coil.
6. 10: the ram wall's plate is where the neck will pass.

**18. The sentry ledge**
1. 0: a climb; a lookout's (57) back above you.
2. 3: you are half way up, stamina falling.
3. 5: mosquitoes (41) dive at you on the wall.
4. 7: you drop to a ledge.
5. 9: the lookout turns and looses.
6. 10: the ledge's far end has a second way, under him.

**19. The hired dead**
1. 0: a necromancer (63) stands at a vault door and does not move.
2. 2: you charge.
3. 4: you step over a body.
4. 5: he raises it; it takes your back.
5. 7: you turn; he casts.
6. 10: a grave-iron gate by the stair shuts him off from it, or it from you.

**20. The warm pool**
1. 0: a calm spring with a blue jelly (11) and a healing bottle on an islet.
2. 3: you wade past the jelly.
3. 5: a second, plum coloured, brushes your leg in a Deepmire room.
4. 6: stagger; three leeches (12) rise.
5. 8: you cannot dodge well in the water.
6. 10: the root bridge overhead was the way to the bottle.

## Recommendations

1. **Measure before the guide relies on movement.** No file in the repo holds attack reach, speed, base health, or
   whether a race may open doors, swim or fly. Each is in the plugins' race and movement records; read them on the build
   VM. Until then the guide should say nothing on those points. Evidence: `precision/measured.json` holds attack events
   and bones only.
2. **One trial each for four ambush blocks:** released from a pen, waiting hidden in water, dropping from above, and a
   dormant thing that gets up. Most of section C rests on them.
3. **Check the size of each creature against its room** from `EC/bodies.json` before casting it (finding 5).
4. **Set dungeon toughness on purpose.** The ecology's blow table is for actors between places (`ecology.md:232-245`).
5. **Give the death hopper its spit, or drop it from designs.** Its lore fight is not in the frog records' listed
   attacks (entry 33).
6. **Say in the guide that riposte rooms need people or undead** (finding 4).

Covered: `docs/design/` (ecology, danger, underground, dungeon-design sections 5, 6, 11), `docs/phases/`
(nw-03b-ecology-creatures, nw-magic rows, next-big-session), `newworld/sources/ecology/`, `newworld/sources/precision/`,
`newworld/sources/magic/`, `newworld/story/data/db/` (place_give, place_encounter, danger_band),
`story/design/quests/lines/` (searched), `story/lore/topics/` (fauna-hazards, ecology-encounters-loot),
`mods/dependencies.json`, `docs/research/mods/`, `skse/ArgoniaDodgeBuffer/`, UESP base pages, Nexus mod pages.

Skipped: the other phase walk files (owner walk notes, not sources of enemies); `docs/research/skyrim/lane-1.15-creatures.md`
beyond its head (the retired generated world); `docs/research/mods/combat.md` as evidence of our fights (the retired
conversion's own combat code); game plugins and `tk-dodge.toml` (not on this machine); the 35 `place_encounter` rows
one by one (their creatures are already in PG and EC).
