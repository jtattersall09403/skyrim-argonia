# Gideon South Watch (imperial-ruin-m25-m85): state

What it is: the city kit's Watch section, taken in whole (decision 0043): a leaning Imperial signal tower on a terrace
by the delta channel south-east of Gideon, two landing flights to a pier and its tip, a wreck, the Watch Track's two
viaducts, and a hidden hatch east of the tower down to the WatchCellar (descent, crossing, post, strongroom). Held by
a hostile smugglers' band (their faction, no beds, no patrols). Main quest 6 runs through it.

Done (landed unless said):
- Intake, ground, band and faction, people (boss on the lantern floor, Nuxi-Lah on the landing, Marus Venatus at the
  pier's tip, the cellar keeper at the kit's sentry spot), MN06 spots (marker, tally, chest), map marker, stair join.
- Cellar lit by its own fittings: the kit's two iron fire baskets (Crossing, Toll) burn (a flame on each basket's
  coals, x0.3, with its paired light); a brazier at the post; the Akatosh niche's candle stays unlit (nobody tends
  it now; promise p13). Our sconces beside the baskets were taken out. The outdoors has no kit fitting.
- Outdoors (2026-12-20): arrival.json on the Watch Track 24 m short of the terrace; the terrace, the track's verges
  and the flights' bank painted the delta's rock grass (the world's wet sand there grew nothing), trodden ways left
  bare; tonight's landed goods along the pier's edges; a crate at each crossbow watch; a day bird by the arrival;
  six sunk Reach shrubs deleted, six rocks off the walks.
- Stock: the Tally's goods at the stair foot (brandy barrel, casks, moon-sugar sack, cloth crate with two bolts), the
  lookout's stash on the lantern floor (ruling tower-top-loot), the pier's sack and purse; possessions with the
  smugglers' kit as an `exception` (a band, not a levy). Promises 16 rows, all built or accepted.
- Hatch: crates and a cask beside it, a trodden track from the terrace's east grade; the Watch Track's land runs.
- Seams: 85 held pieces along every kit piece's foot (ruling seams-dressed).
- Land: two stale rows 20 km west removed; the kit ground's edge eased over a 12-vertex band where it ended in a
  dry cliff; every vertex written in each cell that shares it.

Doors: the kit hatch and frame untouched. Only the ways through changed: into the cellar faces down the descent
(heading 241); out stands a step west of the frame at the track's end, facing down the track.

Drain route: `reach --space WatchCellar` from the drain inlet to the strongroom: yes, 20.2 m.


Decisions: the boss's chest is MN06's own (stocked by the quest); the band speaks to nobody; crocodiles dropped
from the record; overlap findings on the pier deck, the round drum and the terrace accepted (box rule).

Ground: the kit's one rule (place-kit-intake 5), landed 34af4a8c0; Gideon's and Giovesse's rows in
  ~/.argonia/state/kitground-131/ for their agents. Dressing re-seated.
Checks (last): refresh sw-place18 24/26 (land: seams against the neighbours' old rows on main; parity: Gideon's refs
  in the lane plugin), lanecheck PASS, make land green. 16 promises green (p12 tower-top loot).
MN06 build: tally and chest settled to 173/200: QuestForm.Seat's Surfaces finds only the kit rooms' roof tops, not
  their floors (section: floor -73 under both spots). Questform lane's reader, not the spots.
2026-12-20 (c23b3c9bd): no plant deep in water (7 to the shallows, 16 removed, p16 63); pier walkable to Marus's
  post (reach yes 72 m, no squeeze); seam dressing out of walks, stair mouths and door ground.
Draft check: this place's findings 0; left are main's (land tears in Gideon's and Giovesse's cells, Giovesse's
  levelled sack, world-file links): ~/.argonia/state/main-findings-not-south-watch.md.
Rooms: whole-place plan, room plans, held list, studies and layouts as relations in
  ~/.argonia/state/southwatch-room-plans/ (cellar 57 things with replaces, lantern floor 5 with box, keep_free post
  at 7.37 m over the land, on_ways). Owner's order 2026-12-20: nothing placed with the current placing tool; the two
  layouts are fixtures for its rebuild; resume when the rebuilt tool is proved: one check and apply, re-point p09 to
  the new Tally refs, three stills to the lead, commit, land.
Held read 2026-12-20: the read set had dropped effects (webs) and 3,904 judge excludes (rope coils, plates); cured in
  tools/places/pieces.py (new rows in chunks of their own; a read profile reads only those). Cellar now has three
  rope coils and three webs; dice and spyglass not held, designed without. Lantern floor's ArrowRack is 2 m tall:
  judge by picture at the next run.
