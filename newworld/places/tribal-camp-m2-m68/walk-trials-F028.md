# Trials of tribal-camp-m2-m68 F028

| n | at | kind | trial or reading | on | toggles in force | predicted or asked | result | still |
|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-10 09:54 | live | fresh game, MN04 set to 10, setpos beside Sesk's cage at 12:00 with detection on; console save f028a straight after the move | the player at the camp | tgm on, detection on (no tdetect), tcl off, not sneaking | if saves are refused at the camp itself, f028a is refused | f028a was not written: at the moment of the save Sesk's force-greet had opened her dialogue ('Speak low and come closer to the bars...', 14690) and the camp's five guards were in combat with the player; no f028a file on the machine | 14690 |
| 2 | 2026-12-10 09:54 | live | opposite: dialogue closed (Tab), still in combat with five guards (MUSCombat, all five targeting the player), console save f028fight | the player | tgm on, detection on | if the fight is the cause, the save is refused; if the open dialogue is, it is written | written: f028fight.ess at 09:53:31 (machine time) while in combat (14692) | 14692 |

**Closed 2026-12-10 09:54**: cause proven by trial 1, with row 2: the save is refused while Sesk's force-greet holds her dialogue open (it opens at any distance on this build); in combat with the dialogue closed the console save is written; the force-greet distance cure (aebf493e9, landed, not yet on the play machine) removes it
