# Gideon South Watch (imperial-ruin-m25-m85): state

**What it is.** The city kit's Watch section, taken in whole (decision 0043): a leaning Imperial signal tower on a terrace by
the delta channel south-east of Gideon, two landing flights to a pier and its tip, a wreck, the Watch Track's two viaducts,
and a hidden hatch east of the tower down to the WatchCellar (descent, crossing, post, strongroom). Four hostile smugglers
are there, with no beds and no patrols, and they speak to nobody. Main quest 6 runs through it.

**Done.**
- Ground, terrace, track, pier and plants; the arrival on the Watch Track 24 m short of the terrace. The one way in is the
  Watch Track.
- The band: the boss on the lantern floor, Nuxi-Lah on the landing, Marus Venatus at the pier's tip, the cellar guard at the
  kit's sentry spot.
- Main quest 6: its marker, the Cellar Tally, the strongroom chest (stocked by the quest) and the boss's key.
- The cellar is furnished to its use and lit by its own fittings: the two iron fire baskets and a brazier at the post. The
  Akatosh niche's candle is not lit (p13).
- Stock: the Tally's goods at the stair foot, the lookout's stash (ruling tower-top-loot), the pier's sack and purse. At the
  pier's tip Marus Venatus's barrel has his spare bolts and the second brandy barrel a bottle. Stock rules 0.
- The record, the promises and main quest 6's text agree with what is built; 16 promise rows, all built or accepted.
- The strongroom is reached from the drain inlet, 20.2 m, and Marus Venatus's post along the pier, 72 m.

**Owed, on the build machine:**
- A build with every check, since the cellar was furnished after the last one.
- Idle markers (0 of 2).
- A stock row for the sack LAYE3B1D49FA9PLACE in the cellar, which has none
  (`python -m tools.places.stock.fill imperial-ruin-m25-m85 --placed`).

**Decisions.**
- The kit's hatch and frame are untouched. The way in faces down the descent (heading 241); the way out stands a step west of
  the frame, facing down the track.
- No crocodiles. Overlap findings on the pier deck, the round drum and the terrace are accepted (box rule).
- The smugglers' own gear is an `exception` in the stock: a band, and no levy issues it.
- Main quest 6's tally and chest sit at heights 173 and 200: QuestForm.Seat finds only the kit rooms' roof tops there, never
  their floors. The cure belongs to that reader.

**Left at 90 (building work only).** Further outdoor dressing, planned in ~/.argonia/state/southwatch-room-plans/; no place
was found for a barrel, a sack, a crate and three casks in the cellar.
