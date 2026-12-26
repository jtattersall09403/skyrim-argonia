# A place's programme

A programme says what a place's people, stories, services and law need of its buildings, rooms and streets. It is
written before a kit is built, so that the kit makes room for the life of the place. Once the place is taken in, the
place's own files hold those facts and every description of a room or a street is written from them.

## Where it is

- **The source**: `newworld/sources/programmes/<place>.json`, one file a city, a fort built with it included
  (`sites`).
- **What the builders read**: `cities/<city>/PROGRAMME.md` and `programme.json` on the main branch of the kit
  repository, made by `python -m tools.places programme export <place> --to <the kit's cities/<city>>` and never
  edited there. The builders cannot open this repository, so the export leaves out our file references.
- **What the builders write back**: `serves`, a list of need ids, on each building, room and outdoor space, and
  `gives`, what each room gives the player.

## What is in it

| Part | What it says | Where it comes from |
|---|---|---|
| `who`, `rule` | the peoples, how they live, who rules, the law | the place record's notes, `held_by`, `demographics`, `influences`; the lore; `place_law` |
| `needs` | each building, room, spot or street the place must have, what must be true of it, `firm` or `soft`, where it is in the kit, whether it is met | the record's gives (`gives`: `<site>/<seq>`), the stories' "What each quest needs of its places" tables (`story`: the keys `needs open` prints), the quest records' placements, `ties.jsonl`, `place-law`, his rulings |
| `people` | each person or group with a role: where they sleep, where they work, their day, how many beds | the quest records, the gives, the ties, the record's people note |
| `rooms` | every room behind a door from outside: its `use`, and its `gives`, what the player gets, uses or learns there (`tools/places/serves.py` holds the shape), `whose` it is where a faction, an office or a faith runs it, with its `side` (`front` or `inner`) where it hides something ([whose room it is](whose-room-it-is.md)), and its `beds`, the places to sleep the kit built in it (`built_first beds`); a fort built with the city has its rows here under its `site` | `place-design`, What each door gives |
| `day` | the hours a usual person keeps, so the spots for a meal, a drink, a prayer, a wash and a seat | `place-npcs` |
| `forbidden` | what must not be there | the law, the lore, his rulings |
| `soft` | the estimates the build overwrites | the record's population and footprint |

**Firm** is lore, a quest's need, a ruling of his, a named person with a role, and the pictures and plan he chose.
**Soft** is every estimate: the number of people, the radius, which unnamed household has which house. Where the build
and a soft fact differ, the record is changed to what is built (`consistency.md`). A builder is told only as much of
a story as the room needs.

A need points to the record it comes from and is never a second home for the fact: the record rules, and the page the
builders read is made from the programme. A person has a bed in it only where a story, a service or a household needs
them to sleep there (`sleeps`); one who only comes to work or trade has none. The programme is written when a place is
about to be built from a kit, never earlier: until then a minor place's record says in a line what its insides are.
It gives the people with a role; the rest of the cast is ordered by `place-people` to the beds and spots as built.

## Who writes it, and when

1. The agent that writes a kit's brief writes the programme first (`place-kit-session`, The kit's row and its brief), and exports it
   before the first building is designed.
2. Whoever changes a quest, a give, a tie or the law of a place that has a programme changes the need in the same
   commit, and exports it when the kit is still being built. `programme check <place>` lists a give or a story row no
   need covers.
3. While the kit is built, `programme check <place> --kit <the outside's cities/<city>> --kit <the rooms' cities/<city>>`
   lists each need nothing serves and each person whose bed is not there. The list goes to the builders.
4. At the intake the list is empty, or each line on it has its reason. The people are cast from the programme's
   people rows (`place-people`), each promise row takes its need, and from then on the place's own files are the truth.

The line for every kit brief: "Read `cities/<city>/PROGRAMME.md` on main before you plan a room or a street, write
`serves` on each building, room and space, write `gives` on each room from its table of what the room gives the player,
and say on your pull request what cannot fit. A room that gives the player nothing is a fault of the design unless it
is one of the few plain homes."

## What a description of a room or a street takes from the records

A description is what the furnishing code turns into sets: who the space belongs to, what is done there and what it
must hold. `python -m tools.places programme room <place> <space>` prints all of it for one room, or for `exterior`:

| Fact | What it decides | Where it lives |
|---|---|---|
| Who lives there: each person's people, trade, wealth, household, story | the palette, a sleeping place for each, whose things lie where, ancestor shelf or Hist charm | `newworld/sources/people/<place>.json`; `people.jsonl` (`home`, `household`) |
| Who works there and at what hours | the station, its working side, a seat for the one who waits | `people.jsonl` (`work`, `routine`) |
| Who only visits, and when: a meal, a drink, a prayer | seats and tables enough for the busiest hour | `routine` rows of every person whose stop is there |
| What the room gives the player | the thing or service a player comes in for, planned first | the programme's `rooms` |
| Services | a counter, a trainer's floor, a let bed apart from the keeper's, a pot, a lab, each usable by the player | `people.jsonl` (`services`) with `place_give` |
| What is sold and kept | goods on show are the seller's own list; the containers and their locks | `newworld/sources/stock/places/<place>.json` (`traders`, `containers`, `loose`, `possessions`) |
| Quest people and things | the spot stays free and is reached; the thing is not doubled by dressing; each state of the room | `quests.jsonl`, `states.jsonl` |
| The law | the cell, the stolen goods chest, the labour spot; none where the law is native and it says so | `place_law`, `draft.jail`, `draft.owing_chest` |
| Who runs it | the owner's look: its signature things, what it hides, its banner, members' bed and chest | the programme's `rooms` (`whose`, `side`) with [the looks](whose-room-it-is.md); `runner.json` |
| Promises | each thing the records say stands there | `promises.jsonl` |
| Rulings | what he has said of the place or of every place | `python -m tools.places rulings <place>` |
| Ties | a buyer's goods, a traveller's bed, a stranger's keepsake | `newworld/sources/ties/ties.jsonl` |

A room nobody lives in (a hall, a shop, a temple, a smithy, a cell block) is described from the people who work and
visit there, its services, its law and its needs. A head of household alone does not decide a shared house: each
sleeper's people, trade and age do.

## The check

`python -m tools.places programme check <place>` also reads a drafted place: every give has its person or promise
row, every work stop, home and quest spot is in a space the place has, every story row is judged (`needs open`) and
no promise is open. Beds, seats and clear ways are the life check's and the build's (`place-check`), never repeated
here.
