---
name: hall-music
description: Make a place's hall music - the music a seat of rule plays inside, as Skyrim's jarls' halls play their own music type while their city plays the town's - from the place's own piece by Skyrim's measured hall-to-town relationship, with Fal, picked by measure, and wired onto the hall's rooms. Use when a place with a hall-class building is drafted (its promise list and `tools.newart.at_draft` show "hall music to be made by the hall-music exercise"), and whenever a place's own piece or its hall changes.
---

# Hall music

Skyrim's walled cities play one music type outdoors and in every house and shop, and another in the jarl's hall,
set on the hall's interior cells. Ours does the same: the hall plays two pieces made from its place's own piece so
they stand to it as Skyrim's hall tracks stand to its town tracks. The measured relationship and why it holds are in
`docs/research/skyrim/hall-music.md`; the numbers are in `newworld/sources/music/hall_relation.json`; the records are
described in `docs/design/music.md` ("Hall music", "In game").

## Which buildings are hall-class

A hall-class building is the seat where a place is ruled or its elders sit, in a place that has music of its own:

- the place is a city (its own piece) or a town (its region's town piece); a village, camp or ruin plays the land's
  music in every room, its elders' hut included, as Falkreath's, Morthal's and Dawnstar's halls play the land's,
  unless its record gives it a true seat hall (an old xanmeer where its elders sit), as Winterhold's longhouse has
  the hall type; such a place's hall pieces are briefed from its region's town piece;
- the building is where the place's rulers, council or assembly sit, hear and decide: a xanmeer, a council or
  assembly hall, a chief's or elders' great hall, a governor's or warden's keep in the town; or the seat of a great
  order that rules itself there (Skyrim gives Jorrvaskr and High Hrothgar the same music). A barracks, jail, shop,
  inn, temple or house is not, even when it is large.

The place's design table names the building (`place-design`) and decides for a drafted place; its rooms are found in the place's `spaces/`.

## The exercise

1. **Measure.** The place's own piece is the slot its record gives in `newworld/sources/music/records.json`
   (`cities`, or `towns` by region). Fetch it from the bucket (`nw/music/ours/<slot>.mp3`) into the private folder and
   run `python3 -m tools.newworld.music.hall target <file>` (the tools' venv, `~/.argonia/venv`; one file at a time,
   about 0.5 GB). It prints the hall's target: length, loudness range, brightness, onsets a second, percussive share,
   high-register share, the least bass share, the mode, and the loudness gap.
2. **Brief.** Add two pieces to `newworld/sources/music/pieces.json`, `hall-<place>-1` and `hall-<place>-2`, role
   `hall music`, with `place`, `region`, `town_piece` (the slot measured), `target_lufs` (that slot's level plus the
   gap: -19.3 for a slot at -21.7), `brief`, `hierarchy` (game, region, own) and `pending: true`. The `axes` turn the
   target into words, with the building as the records give it:
   - the length in minutes and seconds; the town piece's tempo; the relative minor of the town piece's key;
   - "dark and low throughout: nearly everything sits below middle C"; no high flute, no bright plucked tones;
   - a steady, dense low drum pattern; the choir or low voices carrying the four-note call; low strings and the drone;
   - "the level stays steady and only grows a little, with no quiet passage";
   - the room's own mood from its design row (who sits there, what it is for);
   - the region kept to one small touch.
   The lead instrument is low (choir, drums, low strings); the high reed flute leads no new piece.
   Lyria brightens what a conch or bowed strings lead: the choir-led brief measures nearest the target.
3. **Make.** `python3 tools/newworld/fal_pending.py plan` prints the requests (google/lyria-3.5, $0.10 each, two
   takes a piece). Copy them into `tools/newart/pending_fal.json` with `save_to` under
   `/home/ubuntu/argonia-private/nw-music/takes/` and hand them to the lead, who holds the Fal session. A submission
   key is used once: a second round takes new keys.
4. **Keep.** For each result: `python3 tools/newworld/fal_pending.py take <piece> <take> <request id> <url>` (or, with
   the file already saved, put its request id into `manifest.json` and copy it to `nw/music/round6/<piece>-<take>.mp3`).
   Then `python3 tools/newworld/fal_pending.py pick <piece>`: it fits every take against the town piece
   (`hall.py fit`) and keeps the one with the fewest failing traits, then the nearest; its measures and fit go into the
   piece's `measured`. Where no take passes every trait, say which traits fail and by how much.
5. **Wire.** Set `"music": "hall"` and its `music_why` in each hall room's `space.json`. The world's music stage then
   makes `ANW_MUSHall_<place>` (a copy of Skyrim's MUSCastle holding the place's made hall pieces; it runs when
   pieces.json changes), the place build sets the type on those rooms (`Write.RoomMusic`), and
   `python3 tools/newworld/music/soundtrack.py build` puts the new slots into the pack (40 slots took about five
   minutes).
6. **Check.** The place check's plugin row fails a hall room whose hall pieces are made but which does not play its
   hall type (`tools/places/room_music.py hall_faults`); `tools/tests/test_newworld_hall_music.py` holds the data.
7. **Close.** Add the place to the `made_at` list of the `hall-music` row in `newworld/sources/art/at-draft.json`, so the
   promise list no longer shows it owed.

## Limits

Track ids run 0x090100-0x09013F (64 slots, one a piece) and hall types 0x0901E2-0x0901FF (30 places) in the idspace
row `music`; a draft that needs more moves the music records to a larger range in `tools/newworld/idspace.py` first.

## Which places owe it

`newworld/sources/music/hall_sweep.tsv` holds the sweep of every place record: whether it may have a hall-class
building, the seat the record names and the words that say so. Each yes is in the `hall-music` row's `match` of
`newworld/sources/art/at-draft.json`, so `python3 -m tools.newart.at_draft <place>` (place-plan step 8) and the
place's promise list show "Hall music to be made by the hall-music exercise" until the place is in `made_at`. A new
or changed place record is judged by the same rules and its row added.
