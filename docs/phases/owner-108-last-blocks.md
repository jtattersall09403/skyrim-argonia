# The last seven blocks (#108, 2026-11-30): design note

The owner, on "15 more blocks owed": "why are these owed and not delivered yet? Leave nothing owed. Deliver."
The true count was seven (blocks.md); "15" was the count before the ten built on 2026-11-29. Each is built in the one
form, by the one builder and the generic scripts, read back, played on paper, and given a station at posts 28 to 33.

| Block | Skyrim's model | Engine shape | Form term | Station |
|---|---|---|---|---|
| a place that changes | the Hist's states, Whiterun's siege and Helgen: a set of refs on one enable parent | a ref's `parent` (a marker of the form): the builder sets each ref's enable parent (with `opposite` for what goes) to it; `switch_on`/`switch_off` on the marker changes the set | ref `parent`, `parent_opposite` | 28 |
| an ending scene with speakers | the main quest's scenes (SCEN) | a Scene owned by the quest: actors are aliases, one phase and one dialogue action per line, each line a topic of the Scene subtype with the speaker's condition; the last line's ARG_LineEffects sets the stage; `play_scene` row calls Start() | line `kind: scene` with `scene`, result `play_scene` | 29 |
| a called ally | the yield's fight quest pattern; vanilla followers' follow package | two powers of ours (Script effects running `ARG_PowerEffects` rows): the call brings the ally beside the player and starts an ally quest whose one alias follows the player; the send-away stops it and the ally walks home (MoveToMyEditorLocation). A dead ally: the call shows one line and does nothing | result `give_ally` | 30 |
| the player's first theft | the tracked stat Items Stolen | `ARG_AliasEffects` On 7 on a player alias (RegisterForTrackedStatsEvent) | trigger `theft` | 31 |
| a visitor who wakes the player | the Dark Brotherhood's visit on sleep | `ARG_AliasEffects` On 6 on a player alias (RegisterForSleep, OnSleepStop); the stage's `bring_to_player` puts the visitor beside the player, who then speaks first | trigger `wake`, result `bring_to_player` | 31 (its own check) |
| a defence with an hour to prepare | game-time timers (RegisterForSingleUpdateGameTime) | `ARG_AliasEffects` On 8 on a timer alias, armed by the `start_timer` row; its end sets the stage, which switches on fixed-level attackers away from the player | result `start_timer`, trigger `timer` | 32 |
| a potion the player made | none in Skyrim: quests ask for a named potion | SKSE's own Papyrus (already a dependency): a created form (id 0xFF......) of type Potion, not a poison unless asked, with the named effect, found in the player's inventory and one removed; a bought potion of that effect is never taken | line result `take_made_potion` (effect, stage) | 33 |

No plugin of ours is needed for the made potion; the earlier claim is corrected where it was written.
