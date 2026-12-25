# Main quest 7: what waits on the places

Nothing waits on a place. Quest 7, "The Pale Harvest" (`newworld/story/quests/main/mn07.yaml`), takes the player from Helstrom to Tsonac and
Thorn, out of Thorn to Ysan and the wreck, and home. No other main quest lies between it and the departure from Thorn: quest 8 starts in
Helstrom. Every one of its spots stands in the place files of Tsonac, Thorn, Ysan and the wreck (`shipwreck-33-m67`), the signpost with the arm
for Ysan is among the world's posts, and the record compiles with no line left.

- The game files: made and read back by `tooling/check_my_quests.sh` (the skill quest-build).
- The walk: `newworld/story/quests/main/mn07.walk.md`, on the card `ask:mq-to-leaving-thorn`.
- When a place on the way is changed, its agent runs `python3 -m tools.questform compile quest.main.mn07`; a `not-placed` or `door-new` line is
  that change's to cure.
