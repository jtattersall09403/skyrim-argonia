---
name: place-law
description: A place's law and its watch - the sentence the place's law sets (a jail of a foreign law, the native Owing), whether and how a place shows people working an Owing off, the jail stage, the stolen goods chest, the guards' talk and voices, who the guards answer to and where the ruling body's officers work, and the members' doors of a hall. Use when a place's law, jail, Owing, people under an Owing, guards' talk or a ruling body's hall is made, judged or changed; a guard's bed and day are place-npcs'.
---

# The law and the watch

Part of step 7 of the place path ([place-system](../place-system/SKILL.md)), after the people stand on their spots
(`place-npcs`). Stage: `jail`.

## Who runs it: officers, guards and members' doors

The design's call on who runs the place (`place-design`, Who runs it) sets which bodies have people here; this
section sets where they work; their beds are `place-npcs`' (Beds decide the people).

- **The state and the order.** A person of the place's `the_state` entries works where their job or cover puts
  them: a warden at the toll or the fort's gate, a councillor at the seat, the order's handler at the cover's own
  work, never at a post that marks them.
- **Officers at their hall.** A body's members (place-people, Members of who runs it) work by day in the hall the
  design gives it, as a jarl's court sits in the longhouse; its head is in the hall through its open hours.
- **Guards are the ruler's.** The place's guards belong to whoever rules it, by the design's call: the governing
  body's people, or the `guards` body where the records give a reason the watch is someone else's (hired guards
  at a camp) (`guard_body` in the people source); they share the one guard faction and the place's crime faction (The law, below), wear its issue
  (`place-stock`, the guards' issue) and say whom they answer to in the `_guard` pool (talk-write, rule 10). Where a
  hall has its own wardens (a council's house by night), they are of the place's guard faction and stand at the
  hall.
- **How many guards.** A city has at least as many guards, its captain counted, as Skyrim's cities of its size have for
  their other people (`guards_wanted` in `tools/places/populations.py`, measured in
  docs/research/skyrim/people-in-places.md, Guards): 5 for every 12 others in a large city, 1 for every 4 in a small one,
  38 at the most. The draft check `built_first` fails a city with fewer. A town or village has 2 to 4, a farm or mine 1 or 2,
  and a place that no ruler guards none.
- **Where they stand.** Fill the posts first, each by day and by night: every gate (one inside, and one outside in a large
  city), the hall's door, the market, the jail, the quay. Then a third or more of the watch walks: a patrol by day and one by night
  through every quarter, and one on the walls or towers where there are any. One or two are off duty at the guard house. A post is a
  spot the kit built where it built one. Their shifts and beds are `place-npcs`' (Beds decide the people, 4).
- **Members' doors and beds, small.** A body's own hall may give its members a perk, as Skyrim's guild halls do: a
  bed or a chest owned by the faction (its members may use them, anyone else is trespassing or stealing), an inner
  door locked with a key its members are given. Only the hall's inner rooms: the hall's front door, the city's
  streets, its shops, inns, temples and every ordinary door stay open to everyone, whatever the player's factions. A
  body the player cannot join owns its rooms and things for its own people, and gives the player no perk.

## The law

The sentence follows `place_law` (`docs/design/law.md`); the `jail` stage builds it (`draft jail <place_id>`) once the walks and doors stand.
A place taken in from the city kit goes through the same stage; it differs only in who gives the spots (below).

- Every guard's `faction_ranks` in `people.jsonl` is `<place>.crime` and `<place>.guard`: the guards' shared answers,
  the arrest lines and the resist line all find a guard by them. The stage lays the place's crime, guard and town rows
  in `place.json` where it has none.

- A guard's shown name is `place-people`'s (4. Name each person): "<Place> Guard" in a town or city, who they are at anything smaller.
- Guards hear only our arrest talk: in IsGuardFaction and, where the place has a sentence, our guard talk faction of
  its law (`GUARD_TALK` in `tools/places/people.py`), whose quest says our challenge, shouts, pay, the Owing or the
  cell, and resist in the place's law (`tools/places/arrest_talk.json`, written by dialogue-write); never Skyrim's
  GuardDialogueFaction (its lines name the Jarl and the hold) nor a GuardVoiceTypes voice (MaleGuard,
  MaleNordCommander, FemaleNord: Skyrim's guard chatter). The build's `jail` check fails a guard either way.
- Only pay, the Owing or the cell, persuade and bribe clear a bounty, each by its vanilla fragment. The never-mind
  answer clears nothing, as Skyrim's: its words let the player go and say the debt is still owed, never a pardon.
- No law: no sentence; guards speak no arrest lines.
- A foreign law jails, in the copied room holding the jail kit; the tools place the prisoner's bed, the jail marker,
  the release point and the two evidence chests. Look at the cell (`look at`). A kit room's bars are part of its shell,
  so its spots come from the kit: `place.json` `draft.jail` `{space, bed, marker, chests, rz, release, why}`, read from
  the room's `room.json` (`custody`, `checks`, `reserves`; metres by 70), `bed` the row of the sentence cell's bed,
  `chests` the stolen goods' then the belongings', `release` the walk in front of its street door. `marker` is open
  floor of the cell, a body clear of its bed, and the bed's open side has nothing stood against it. The two chests are
  locked at Adept with no key and start empty: the game fills them, so neither has a stock row.
- A native law has the Owing (labour served in place of a jail, `docs/design/law.md`): a work spot where the place's labour is done with a bedroll, a return spot at least
  384 units off on a street, the stolen goods chest, our Owing line and resist line for the
  place's guards. Look at both spots. A kit place's floor is the kit's and it has no street rows to find them by:
  give them in `draft.owing` `{work, back, bed, work_at}`, each on open mesh the arrival reaches (`people-mesh` reads
  the built mesh), the mat 96 to 256 units from the work spot.
  The Owing's stolen goods chest keeps what the law takes from a thief: the goods go back to their owners, and a player who
  dares may break in and take them back, as Skyrim keeps its stolen goods chest in each hold's jail room. Give it a
  spot before the `jail` stage runs: `place.json` `draft.owing_chest` `{space, pos, rz?}`, in the room of whoever
  keeps the law (the elder's house, the council hall, the guards' post), on its floor against a wall where
  `python -m tools.places.placing fit <place> <room> Skyrim.esm:0267E7` says it stands. The stage
  lays it there, locked and owned by the crime faction, and refuses without the spot.

## The Owing at work

People work off an Owing in the province's sight, and how badly it is abused follows the region and the people who judge it. The design
note [the-owing](../../../docs/design/the-owing.md) has the table (fair, bent or abused, by region and by who holds the crossing), what each kind
looks like and who is on it in every place; the lore is `story/lore/topics/labour-and-bondage.md`. When a place is
designed:

1. **Whether.** Find the place's row of the note's table. It shows the Owing only where its own record, its ruler or its
   trade gives a reason (an estate, a mine, a toll, a dock, a village with somebody harmed), never in every place. The call goes into the
   place's design in a sentence (`place-design`, The cast), or it is left out.
2. **Who, on both sides.** One to three who work it off, at a job that the place really has, and somebody on the other side: the
   person harmed where it is fair, the one who bought the debt or adds to it where it is not. A mine or an estate may have a gang.
   They are cast in the class that fits them (`place-design`, The cast), on beds that are built.
3. **What is seen before anybody speaks.** Where it is fair, the person harmed works beside the one who owes. Where it is bent or
   abused, one thing the eye reads: the gang-master stands over the work, the bunks are barred at night, or one paper lies by the work with
   the days that were added (`place-stock`, Papers). One paper a place at the most: the marsh is no place of rolls and lists. No
   chain, collar, brand or sign, since its holders say that it is not slavery.
4. **On the way in.** At least one of them works where a player walks past by day, and has the work to do there: labour stood at
   each stop of work (`place-interiors`, setting things: Where people spend the day).
5. **On the row.** Each has the `owing` field in the people source (`place-people`, Complete each row), and their talk follows from it (`talk-write`, rule 3). The first of them on the player's way explains the Owing
   whole under Yourself, so no choice of topic misses it.
6. **The note and the check.** Add the place to the note's tables in the same commit. `python3 -m tools.argonia_world.owing check
   <place>` reads 0 faults: the field whole, no misdeed told twice in the world, a fair Owing that never grows, and nobody at work with nothing to work at.

Enforced by the build's `jail` check, `draft check`, `owing check` and `talk_check`.
