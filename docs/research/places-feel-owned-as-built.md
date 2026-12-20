# How a place shows who runs it: as built, 2026-12-07

The owner's ruling of 2026-12-07 (owner-rulings, "A place feels like it belongs to whoever runs it", with his
additions the same day) asked that each place feel like it belongs to whoever runs it, decided case by case. This
page says what was built for it, what is still owed and why, and what the recipe finds missing at each drafted
place. Skyrim's measure is [places-feel-owned](skyrim/places-feel-owned.md); the recipe is the skill place-design,
"Who runs it" and "The state here".

## 1. Each way of feeling it

| Way a player feels it | Where it is recorded | Skill that delivers it | Check that proves it | Gap |
|---|---|---|---|---|
| Who runs the place, and each quarter or hall | the record's `influences` (place_influence; research JSON) and the design's call, `newworld/places/<place>/runner.json` | place-research, place-design | `python -m tools.places runner <place>` (draft check) | 252 of 259 records have no influences yet: each is written when its place is drafted |
| The ruling party and its secret order at the place | the record's `the_state` (place_state, place_state_person) | place-design ("The state here"), place-people, place-routines, talk-write | `python -m tools.places state --check <place>` (draft check); `state --all` for the province | 5 of 160 lived places have entries; the rest are written as each is drafted |
| Banners | faction-banners.json; the banner rule in place-interiors | place-interiors (the banner lane's text) | `python -m tools.places owners <place>` | the banner lane's work, landing separately |
| Its people: members and officials | people source `factions` [{faction, rank}] (person_faction) | place-people, "Members of who runs it" | `runner` (members show), `state --check` | none in the recipe; the game build does not yet put people into story factions (below) |
| Guards: whose, faction, crime faction, gear | people source `guard_body`; `<place>.guard`, CrimeFaction<place>; guard_issue rows by holder | place-routines, place-stock | the build's `jail` check, `stock reach` | none |
| What guards say | the `_guard` pool of the place's talk | talk-write rule 10, dialogue-write (Guards) | `runner` (guards show) | Jal-Veesa's pool does not yet say whom its guards answer to |
| What people say of the rulers, by stance | the sheet's `runner` stance; the talk files | place-people (Stance), talk-write rule 10 | `runner` (talk show, added with the lines) | Helstrom: 1 of 105 people speak of the Xeech-Leel |
| How members greet the player by membership | gated place topics (`faction:<id>`), quest lines' `in_faction`, `rank_at_least` | dialogue-write section 2 | `talk --selftest`, read-back | owed blocks, below |
| Members' perks at their own hall | faction-owned beds, chests, members' doors | place-routines, place-stock | none yet beyond ownership in stock | no drafted place has a joinable faction's hall built yet |
| Hooks from the rulers' people | `the_state` hooks; the record's `hooks` note | place-story, quest-write | `runner` (hooks show) | none |

**Owed blocks** (not proven, so not built; dialogue-write says so): a place person's greeting told two ways by the
player's faction (Skyrim's guild greetings are nearly all greetings, and our place talk never gates a greeting); a
place topic gated on the player's rank (`rank_at_least` is proven only in quest lines); reactions between factions
as records (Skyrim's FACT relations: friend, ally, enemy), which change who fights and helps whom. The story's
factions exist in the game only as the quest form's factions (`ARG_F_faction_*`); people of a place are not yet
put into them by the build.

## 2. The 259 place records

From an audit of every record's `held_by` (verdicts: 248 ok, 9 ambiguous, 2 in conflict with the lore):

- **helstrom**: `held_by` leaves out the Xeech-Leel, whose seat the lore puts here. Settled by its influences
  (state: the Xeech-Leel; governs and guards: the assembly), written by the banner lane. Its prose
  "a tribal levy keeps the guard" breaks the owner's rule on "keep": owed to whoever next edits the record.
- **stormhold**: the lore gives the Xeech-Leel a working office there; `held_by` gives only the Vicecanons. Its
  influences should carry the party's office as `presence` when it is drafted.
- **fort-swiftmoth**: "no one holds it", but the lore has the '-moth' forts garrisoned by the Archwardens.
- **outpost-1-m75, outpost-1-m81, outpost-14-m85, outpost-2-m96, outpost-6-m77, outpost-9-m85, outpost-m2-m79,
  outpost-m3-m83**: "Root-Folk tree-minder of the nearest village tree" gives no village; the drafter names it.
- **gideon, thorn**: `held_by` does not mention the Topal Bay Company or House Cardruhn, whose seats are there; no
  contradiction, but their influences need `hall` rows when drafted.

The six drafted places' fields: none was plainly wrong except Helstrom's, settled above. The four small places'
influences and calls were recorded in this work.

## 3. What the recipe finds missing at each drafted place

Ranked by how plainly a player would notice.

**Helstrom** (call: several, full)
1. Talk: of 105 people, 1 speaks of the Xeech-Leel and 5 of the assembly. The dialogue re-deal writes the spread
   from each sheet's `runner` stance (36 written in this work; quest people keep their quest's stance) and adds
   the `talk` show to `runner.json` with its number in the same commit.
2. The four new members (Epeela, Soorka, Dru-Kaleel, Lassi-Oom) still speak as their old trades: their talk files
   need rewriting as council elders, envoy and hand (dialogue lane).
3. The banners: the Xeech-Leel's banner where the banner rule hangs it (banner lane).
4. Who rules the city: by the lore (§10.2) the assembly governs Helstrom and the party's seat is lodged there,
   tolerated by it; so the levy, which answers to the assembly, belongs to whoever rules the city, as the owner
   ruled, and both accounts are true. If the owner means that the Xeech-Leel rule Helstrom outright, that is a
   change to the lore and his call.
5. The council members' gear: they wear the city's rough fibre clothes at wealth W2, as their households do; a
   finer robe would need a wealth change and new stock rows.

**Jal-Veesa** (call: one, light)
1. Its guards' pool does not say they answer to the elders (dialogue lane); the `guards` show is then added.
2. Six of 13 people speak of the elders already; the re-deal keeps it a spread and adds the `talk` show.
3. Nothing of the party is here by design (the_state: "none here, because ..."); Vosh-Leera serves the
   Toh-Reel-Ka, as the main quest has it.

**Teel-Fen Weir (outpost-m6-m66), the weir camp (outpost-m11-m63), the reed camp (outpost-m13-m65), the Unbound's
camp (tribal-camp-m2-m68), the proving ground**: nothing missing. Their calls are culture, one (light) or nobody,
and show nothing more, as Skyrim's small places do.

## 4. For the dialogue lane: the recipe text

talk-write rule 10, as it stands: where the design's call shows it, people speak of their rulers as Skyrim's
townsfolk speak of their jarl, under `talk.place` or `talk.self`, each in their sheet's `runner` stance and for
their own reason; as many as the call gives, no two in the same way, never one line dealt to all; a speaker with
no stance says nothing of them beyond plain fact. The `_guard` pool says whom the watch answers to and speaks the
place's own law. A person of the Toh-Reel-Ka speaks as their cover to a player outside the order. Skyrim's measure:
6 to 11% of a capital's lines speak of the ruler, 7 to 21% of a town's, 0 to 6% of a village's. When the lines are
written, add the `talk` show (and Jal-Veesa's `guards` show) to the place's `runner.json` with the number reached.
