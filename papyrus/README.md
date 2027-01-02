# papyrus

Our Papyrus scripts: quest-stage fragments, alias and trigger scripts, and the glue a record cannot do
(PLAN Phase 3 settles the shapes). Compiled on the play machine by
`infra/gpu-box/records_jobs.sh papyrus` (the Creation Kit's compiler against its `Scripts.zip`, never committed);
the `.pex` files are build outputs and are sent by `infra/gpu-box/deploy.sh`. Every script is also compiled on the build VM
before that, in seconds, by `python3 tooling/papyrus_compile.py check` (Caprica with `tooling/caprica-linux.patch`, built by
`tooling/papyrus_compile.py build` under `~/.argonia/tools/caprica`, against the Creation Kit's `Scripts.zip` unpacked once under
`~/.argonia/ref/vanilla-scripts`, never committed): it fails with the file, line and error, and the gate runs it when a
script changes. A script it passes still goes through the Creation Kit's compiler, which makes the shipped `.pex`.

| Script | What it does |
|---|---|
| `ARG_QF_MQ101.psc` | MQ101's fragment script in `Argonia.esp`'s MQ101 override: the engine starts MQ101 on a new game; stage 0 puts the player on `ArgoniaNWStartMarker` (0x802 of `ArgoniaNewWorld.esm`), calls `ANW_TravelGive.BeginNewGame()` (0x090000) and stops MQ101 (no Helgen) |
| `ARG_Effects.psc` | the quest form's results carried out, row by row: `Run(Op, What, Num, From, To, Quest, Speaker)`, a global function with one numbered operation per result (docs/design/quest-form.md, "How a form becomes records"); every operation is safe to repeat |
| `ARG_QuestStages.psc` | the one stage script of every form-built quest: the rows (`Op`, `What`, `Num`), `Stages`, `StageFrom`, `StageTo`, and `QuestId`, `Kind`, `Labels` for the plugin reader; a fragment per stage (0 to 255, written by a generator) runs that stage's rows |
| `ARG_LineEffects.psc` | the one response script of every form-built quest's lines: the line's rows, `Owner`, `Line`, `Written`; runs the rows as the line ends (as it begins for a speaks-first line) |
| `ARG_AliasEffects.psc` | a quest form's rows run on one event of an alias's reference, as `On` says: its death (the mortal watch, a who-must-live row with a window, a death trigger with `until`), the player taking it, the player activating it, or its reading (a take or use trigger with `until`) |
| `ARG_AliasCastEffects.psc`, `ARG_AliasCastBesideEffects.psc`, `ARG_AliasEntryEffects.psc` | `ARG_AliasEffects` with one more event each, carried only by the aliases that listen for it: a spell landing on a person, a spell of a school cast near a person (an alias of the player), the player coming into a box |
| `ANW_TravelGive.psc`, `ANW_TravelEffect.psc`, `ANW_TravelPage.psc` | the "Argonia Travel" lesser power of `ArgoniaNewWorld.esm` (`tools/ArgoniaPlugin/NewWorldTravel.cs`): a start-game-enabled quest gives it, and on a New World new game also runs character creation and puts it on the shout button; casting it opens a message-box menu whose pages are `newworld/sources/travel/menu.json` and whose buttons open a page or `Debug.CenterOnCell` a place (a gamepad's way into the new world) |
| `ANW_UnlockEffect.psc` | the test power "Argonia Unlock", given beside "Argonia Travel" by `ANW_TravelGive`: unlocks the door or container under the crosshair (SKSE `Game.GetCurrentCrosshairRef`); the game's locks are unchanged for a player |
| `TIF_ARG_BoatTravel.psc` | every boatman's travel line in the place layer (`tools/ArgoniaPlaces/Build`): one script for every boatman and destination, set by the line's properties (`Destination` marker, `Fare`); takes the fare and fast-travels, as vanilla's carriage does; with map fast travel off, it turns fast travel on for the passage and off again after |
| `ARG_Settings.psc` | the player's settings page "Argonia" (MCM Helper menu `mcm/MCM/Config/Argonia/`; quest `ARG_Settings`, `tools/ArgoniaPlugin/Settings.cs`): quest markers (the game's `bShowQuestMarkers` and `bShowFloatingQuestMarkers`), map fast travel (`Game.EnableFastTravel`) and the eight major cities on the map (`AddToMap(false)`, or `Disable` as the civil war hides a marker), applied on the first start, every load and every change; compiled against SkyUI's and MCM Helper's headers (`tooling/papyrus_compile.py build` fetches them) |
| `TIF_ARG_NoSurrender.psc` | every native-law place's resist line (`tools/ArgoniaPlaces/Build`, People.cs): the guard's `SetPlayerResistingArrest()`, then the place's guard faction (`Guards`) made the player's enemy, so its guards take no surrender (`docs/design/law.md`) |
