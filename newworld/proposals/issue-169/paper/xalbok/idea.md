# Xal-Bok: the idea

You raise and lower the water inside an old pyramid, and every change opens some ways, drowns others and moves whatever floats. In the middle is one great shaft with a landing at the top, halfway and at the bottom, and the wheel on each landing brings the water there, along with a huge hollow turtle, carved from wood by the temple's makers, whose broad flat back is your bridge to the doors across from you. The halls off the shaft fill and empty with it.

**The water.** None comes in and none goes out. The wheels lower a stone as big as a house into a second well joined to the shaft, which pushes the water up, or haul it out again, which lets the water sink.

**A puzzle.** There's a hatch in the floor of the shaft: when the shaft is full the water's weight holds it shut, and when it's empty the turtle is lying on it. Slide out the stone bridge halfway up while the turtle is above it, let the water go, and the turtle comes to rest on the bridge with its feet in four worn hollows.

**Another.** A hall has doors high in its walls, a floor of logs, and a bolted trapdoor with nothing under it but rock. The whole floor is a raft: draw the bolt, fill the hall, swim in underneath and come up through the trapdoor, level with the high doors.

**The boss.** Through bars at the bottom of the shaft you see a dead Argonian champion lying in armour under the water, and emptying the shaft lets him get up. Each time he falls he gets up again, the second time with a two-handed mace, until you reach the wheel while he's down and bring the water back over him, which also lifts you to the way out.

---

## For whoever asks whether it can be built

**Where it's already done.** Nchardak, in Skyrim's Dragonborn expansion. Its water is a piece that a script (`DLC2dunNchardakWaterPlane`) slides between the heights in a list called `WaterStages`, and things registered with it are told how high the water is. In its Great Chamber a control cube set in a pedestal starts a pump and the flooded hall drains in two steps, to puddles. Neloth does the first and the player does the rest. In its Workshop the player lowers the water, and it rises again when they take a cube. ([UESP](https://app.uesp.net/wiki/Skyrim:Nchardak); `docs/research/skyrim/moving-things.md`, section 5.)

| Part | How sure | The plainer version |
|---|---|---|
| Water at set heights | Skyrim does it (Nchardak) | none needed |
| Water that lifts a swimmer to a higher floor | a mod we have does it (Sirenroot) | the way out is a stair from the wheel's ledge |
| A bridge that slides out | Skyrim does it (Nchardak). King of the Murkmire has an Argonian folding one | none needed |
| The turtle and the log floor moving in step with the water | made of known parts: a second piece slid by the same kind of script | each is simply shown at its new height once the water stops. Both puzzles work the same |
| Turning a wheel while swimming | to be tried | the wheel is in a niche with air in it |
| The champion getting up again | made of known parts: each time it's a new body, getting up where the last one fell | he falls once, and the second body walks in from a niche |

**The champion's body** is one of the Argonian or Xanmeer skeletons that we already use (`docs/design/ecology.md`, the walking dead). It's 2 metres tall, carries its own weapons and moves as Skyrim's walking dead do, with slashes, chops and sweeps for one hand and for two. He's an Argonian man, never a draugr. Four pillars stand in his hall, and he has to walk round them to reach you. Why water keeps him down: in our lore the Argonians stake their dead under the water, and a body may rise if the stake is pulled (`story/lore/topics/moving-things.md`).

**Jumping on the turtle as it starts.** Nothing stops you. The wheel is on the landing, so you're never on its back when you turn it. Whether a moving floor carries you hasn't been tried. If it doesn't, you end up in the water beside it, and no puzzle needs it.

**Why a turtle.** An Argonian tribe held the turtle to be a powerful and unruly totem (`story/lore/topics/loading-facts.md`, `fact.bright-throat-turtle`), and amber turtles carved before the Duskfall turn up in old ruins. This one is ours: a single carved piece, with its shell cut flat on top for processions. It never comes alive and nothing about it is magic. Our Turtle Gate has a stone turtle over a door, which doesn't move.

**Swimming under it as it comes down.** It kills you if you stay there. It comes down slower than you swim, with two metres of open water all round it, and the bottom wheel is in a niche that it can't reach.

**How he can be beaten.** He takes longer to get up each time he falls. The first time is too short for anybody to reach the wheel. The second is long enough for somebody who runs straight there.

**Going in any order.** Somebody who dives first finds the hatch and can't lift it. Somebody who empties the shaft first finds the turtle on top of it. What gives it away is four worn hollows in the top of the bridge, as far apart as the turtle's four feet. Somebody who swims under the log floor first finds the trapdoor bolted from above. What gives that one away is the line that high water has left on the walls, level with the doors.
