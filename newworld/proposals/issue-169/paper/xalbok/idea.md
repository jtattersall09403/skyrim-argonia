# Xal-Bok: the idea

You raise and lower the water inside a drowned pyramid, and every change opens some ways, drowns others and moves whatever floats. Its middle is one great shaft with a landing at the top, halfway and at the bottom, and the wheel on each landing brings the water to that landing. A great barge that once carried stone floats in the shaft and comes with the water, so its deck is your bridge at whichever landing you've chosen. The halls off the shaft fill and empty with it.

**The water.** None comes in and none goes out. The wheels lower a block of stone as big as a house into a second well joined to the shaft, which pushes the water up, or haul it out again, which lets the water sink.

**A puzzle.** There's a hatch in the floor of the shaft: when the shaft is full the weight of the water holds it shut, and when it's empty the barge comes down and sits on it. The stone bridge that slides out across the shaft halfway up isn't only for walking on, so slide it out while the barge is above it, let the water go, and the barge is left sitting on the bridge.

**Another.** A hall has doors high in its walls, a floor of logs, and a bolted trapdoor in the floor with nothing under it but rock. The whole floor is a raft: draw the bolt, fill the hall from the shaft, swim in underneath and come up through the trapdoor, level with the high doors.

**The boss.** Through bars at the bottom of the shaft you see an old champion's bones lying in armour under the water, and emptying the shaft lets him get up. He fights with a sword, then gets up again with a two-handed mace, slower to rise each time he falls, until you reach the wheel while he's down and bring the water back over him, which also lifts you to the way out.

---

## For whoever asks whether it can be built

**Where it's already done.** Nchardak, in Skyrim's Dragonborn expansion. Its water is a piece that a script (`DLC2dunNchardakWaterPlane`) slides between the heights in a list called `WaterStages`, and things registered with it are told how high the water is. In its Great Chamber a control cube set in a pedestal starts a pump and the flooded hall drains in two steps, to puddles. Neloth does the first and the player does the rest. In its Workshop the player lowers the water, and it rises again when they take a cube. ([UESP](https://app.uesp.net/wiki/Skyrim:Nchardak); `docs/research/skyrim/moving-things.md`, section 5.)

| Part | How sure | The plainer version |
|---|---|---|
| Water at set heights | Skyrim does it (Nchardak) | none needed |
| Water that lifts a swimmer to a higher floor | a mod we have does it (Sirenroot) | the way out is a stair from the wheel's ledge |
| A bridge that slides out | Skyrim does it (Nchardak). King of the Murkmire has an Argonian folding one | none needed |
| The barge and the log floor moving in step with the water | made of known parts: a second piece slid by the same kind of script | each is simply shown at its new height once the water stops. Both puzzles work the same |
| Turning a wheel while swimming | to be tried | the wheel is in a niche with air in it |
| The champion getting up again | made of known parts: each time it's a new body, getting up where the last one fell | he falls once, and the second body walks in from a niche |

**The champion's body** is one of the Argonian or Xanmeer skeletons that we already use (`docs/design/ecology.md`, the walking dead). It's 2 metres tall, carries its own weapons and moves as Skyrim's walking dead do, with slashes, chops and sweeps for one hand and for two. He's an Argonian man, never a draugr. Four pillars stand in his hall, and he has to walk round them to reach you. Why water keeps him down: in our lore the Argonians stake their dead under the water, and a body may rise if the stake is pulled (`story/lore/topics/moving-things.md`).

**Jumping on the barge as it starts.** Nothing stops you. The wheel is on the landing, so you're never on the deck when you turn it. Whether a moving deck carries you hasn't been tried. If it doesn't, you end up in the water beside it, and no puzzle needs it.

**Swimming under it as it comes down.** It kills you if you stay there. It comes down slower than you swim, with two metres of open water all round it, and the bottom wheel is in a niche that it can't reach.

**Going in any order.** Somebody who dives first finds the hatch and can't lift it. Somebody who empties the shaft first finds the barge on top of it. What gives it away is a pair of worn grooves across the top of the bridge, as far apart as the two keels under the barge. Somebody who swims under the log floor first finds the trapdoor bolted from above. What gives that one away is the line that high water has left on the walls, level with the doors.
