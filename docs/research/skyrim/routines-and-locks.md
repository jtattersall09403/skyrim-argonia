# People's days and door locks: how Skyrim does it, and how we compare (owner #108, C1)

Measured 2026-11-29 from the load order's winners of Skyrim.esm and Update.esm with
`dotnet out/tools/ArgoniaPlugin/ArgoniaPlugin.dll lockstudy <Skyrim.esm> <Update.esm>` (tools/ArgoniaPlugin/LockStudy.cs;
it prints editor ids, numbers and flags only). The sample is every interior of Riverwood, Whiterun, Riften and
Ivarstead reached by a door from outside (63 rooms: houses, shops, inns, temples, jails, a guard house, a barracks,
farms, a castle) and every placed person of those four towns (725 packages, 92 keys carried). The shape of a day was
measured earlier in [town-life](town-life.md); this study adds locks, ownership, public rooms, keys and package flags.

## What Skyrim does (measured)

**Where the lock sits.** No door on the street side of any of the 63 rooms carries a lock. The lock is on the inner
door of the pair (the engine shares it across the pair): `CELL RiverwoodAlvorsHouse ... door 013420 inside=0`.

**Which rooms lock, by kind** (inner door lock / cell public flag / cell owner):

| Kind | Rooms | Locked | Public | Owned |
|---|---|---|---|---|
| House | 32 private | 26 locked: 14 at level 0 (Novice), 6 Apprentice, 3 Adept, 3 Expert; 5 not locked | 0 of 32 private ones | 31 of 32 |
| House, public | 4 | 0 | 4 | 4 |
| Store | 17 private, 2 public | 15 of 17 private locked: 13 Adept, 1 level 0, 1 key-only (Riften Warehouse) | Drunken Huntsman, Bee and Barb's side door | all |
| Inn | 6 | 0 | 6 | 6 (the inn's faction) |
| Temple | 5 | 0 | 5 | 5 |
| Jail | 5 | 0 | 5 | 5 (the crime faction or guards) |
| Guard house, barracks, castle | 1, 1, 5 | 0 | 5 of 7 | all |

Lock level follows wealth: Riverwood's and Whiterun's plain homes level 0 (RiverwoodAlvorsHouse, WhiterunYsoldasHouse),
Ivarstead's farm and Riften's poorer homes Apprentice (IvarsteadFellstarFarm, RiftenValindorsHouse), Riften's better
homes Adept (RiftenBollisHouse, RiftenHouseofClanSnowShod), Black-Briar Manor Expert (RiftenBlackBriarManor).

**Who owns.** The cell's owner is the household's faction (RiverwoodAlvorsHouseFaction) or the shop's
(WhiterunBelethorsGoodsFaction); a single person only for one-person homes (Marise, Valindor). No door ref is owned:
the room is.

**Keys.** Every household member carries the home's key, and every worker the shop's: Alvor, Sigrid and Dorthe carry
RiverwoodAlvorHouseKey; Lucan and Camilla RiverwoodTraderKey; all seven Battle-Borns WhiterunHouseBattleBornKey;
Asbjorn and Balimund RiftenScorchedHammerKey. 69 of the 92
carried keys open a sampled room; the rest open rooms outside the sample.

**Days** ([town-life](town-life.md), with this run): sleep from 0:00 for 6 to 8 hours (Lucan 0x6, Belethor home,
Arcadia 24x8); breakfast at 6 to 9 for an hour; trade 7 or 8 to 20 (LucanValeriusTraderServices7x13,
WhiterunBelethorGeneralGoodsSellPackage 8x12, WhiterunArcadiaStorePackage 8x12); an evening meal 18 to 20; then, for
some of the townsfolk (a quarter of a city's, four in ten of a town's: town-life.md section 10), the inn (AlvorTavernPackage21x2, LucanRiverwoodEatInn20x4, WhiterunYsoldaBanneredMarePackage20x4,
WhiterunAhlamDrunkenHuntsmanPackage21x4), the rest at home or a walk (WhiterunBelethorPatrolCityPackage 20x4).
Innkeepers keep the inn day and night (OrgnarWorkInn0x24). Every homeowner has a no-hours fallback,
DefaultSandboxHomeowner. Guards keep two 12-hour shifts and sleep in the guard house.

**Package flags.** Of 725 packages, 44 offer services (0x1), 8 carry "unlock doors at package start" (0x40: Lucan's
trading and breakfast, Faendal's and Gerdur's home packages, Orgnar's inn day), and 13 an unnamed bit 0x10 (xEdit's
"unknown"), all on home packages (DefaultSandboxHomeowner, Faendal's and Gerdur's home meals and sleep). Most
shopkeepers' packages carry no door flag (Belethor's, Arcadia's: 0x0), because the door is opened another way.

**What opens and shuts a door.** The owner's own package opens it: the Sandbox templates (Sandbox, SandboxWorking,
SandboxAndKeepEyeOn and the rest) and the Eat template run an Unlock Doors step, which unlocks the doors the actor
owns in the room. Belethor's trading package is SandboxAndKeepEyeOn at his shop from 8:00 to 20:00, so his door
opens at 8:00. The room's Lock List shuts it again: a form list of actor bases set on the cell (XILL). When the last
actor on the list leaves the room, the engine locks every owned load door, and while he is leaving he tells a player
inside to go; a room with no one of its list inside is private, and being in it is trespass. The Sleep template runs
a Lock Doors step, so a house also locks when its people go to bed. Of Skyrim.esm's interiors, 128 carry a Lock List:
Belethor's shop holds Belethor (WhiterunBelethorsGoodsFormList), the Riverwood Trader holds Lucan and Camilla,
Alvor's house holds Alvor, Sigrid and Dorthe. Every list holds actor bases (263 of 263), and the inner load door
of the room is owned by the room's owner (123 of the 157 load doors in rooms with a list are owned and locked), while
the street side carries neither owner nor lock. A lock on a room with no list, or with nobody on it, stays shut until
it is picked or opened with its key. Trespass in a private room is the hold crime faction's trespass fine (5,
CrimeFactionWhiterun CRVA, town-life section 5).

## Skyrim does / we do / verdict / fix

| Point | Skyrim does | We did | Verdict | Fix (where) |
|---|---|---|---|---|
| Room owner | every home, shop, inn, temple, jail owned by its household or shop faction | interiors unowned (`cell.Owner.Clear()`; only beds owned) | real difference: taking from a home was not stealing, sleeping there not trespass | `tools/places/stock/plan.py` `lock_doors`: a home owned by its household's faction, a shop with no household by its trader's vendor faction |
| Public flag | homes and shops private; inns, temples, jails, barracks public | copied from whatever the source room had | real difference | `lock_doors` sets `public`; `Build/Write.cs` writes the flag |
| Lock on a home | inner door, level by wealth (0 / Apprentice / Adept / Expert) | none (only a stray source lock at Helstrom's council house) | real difference | `tools/places/stock/doors.py`: W1 none, W2 Novice, W3 Apprentice, W4 Adept, W5 Expert by the household's richest member |
| Lock on a shop | Adept (13 of 15) | none | real difference | `doors.py`: Adept |
| Inns, temples, barracks | public, unlocked | unlocked, flag as the source's | same once the flag is set | an innkeeper's room, a spell-trader's hall (Skyrim's temples) and a room only guards live in are public |
| Keys | every member and worker carries the key | no door keys | real difference | `lock_doors`: one key of ours per room ("<room> Key"), in every holder's inventory; `stock/verify.py` counts door locks as locks the key opens |
| Door ref owner | the inner load door owned by the room's owner (Belethor's by WhiterunBelethorsGoodsFaction) | none | real difference: an unowned door is never unlocked by the owner's package nor relocked | `lock_doors`: every way-in door of a private room with people owned by the room's owner |
| Lock List | a form list on each private room with people: a home's household, a shop's workers (128 rooms in Skyrim.esm) | none | real difference: a door unlocked by its owner never locked again | `lock_doors` plans the list (`flst:lock:<room>`); `Build/Write.cs` writes the FLST and the cell's XILL; `check.py` doors fails a locked, owned, peopled room with no list and a public room with one |
| Hand-set locks and owners | - | - | ours: a lock or owner a hand set stands | `lock_doors` skips a door with a lock and a room with an owner |
| Sleep, meals, trade hours | 0:00 for 6-8 h; meals 6-9 and 18-20; trade 7/8 to 20 | sleep 0-7, meals 7 and 20, trade 8-20 | same | - |
| Evenings | by kind of place, measured over every Skyrim settlement (town-life.md section 10): at the inn a quarter of a city's adults, four in ten of a town's, a fifth of a village's; none where there is no inn (then about half at home, the rest outdoors or at work) | everyone wanders outside 20/21-24 | real difference | `tools/places/draft/people.py` `days(folk, kind)`: each adult's evening at the inn, own home, another's home or outdoors by section 10's shares for the kind with and without an inn, and a tradeless adult's day at home or outdoors by section 7, each a stable hash of the id, called by the draft's people stage; a place with no inn sends nobody to one |
| Innkeeper | one 24-hour package, no bed | the same | same | - |
| Guards | two 12-hour shifts, sleep in the guard house | two 12-hour shifts, eat an hour, sleep 11 h in the barracks | same in effect | - |
| Homeowner fallback | DefaultSandboxHomeowner, no hours | a home sandbox, hour -1 | same | - |
| Package door flags | rare (8 of 725); the Unlock Doors step of the work and eat templates opens a shop by day | flags and steps as the copied vanilla template's | same | - |
| Trespass fine | hold crime faction's CRVA | copied from vanilla's hold crime factions | same | - |

## On the six drafted places

The room, lock and key changes are made by the build from the place files as they stand (`lock_doors` runs in the
stock plan), so no place file changes and no owner edit is touched; they reach the game at the next build of each
place. Measured with `doors.kinds` on the committed files: Helstrom 19 homes (2 Novice, 14 Apprentice, 3 Adept) and
3 public rooms (the Boatmen's Lodge inn, the Tree-Minders' Hall, the Council Wardens' Quarters); Jal-Veesa 8 homes,
1 shop (Adept), 1 public bunkhouse; the Barge Hold at outpost-m13-m65 a shop (Adept) with one home; one Novice home
each at outpost-m11-m63, outpost-m6-m66 and tribal-camp-m2-m68 (its carried longhouse lock, with Skyrim's own key,
stands). Evenings at the inn are a draft-stage change: they reach a place the next time its people stage runs
(Helstrom and Jal-Veesa have inns), never over a routine the owner edited.
