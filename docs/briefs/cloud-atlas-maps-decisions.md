# Decisions: the Atlas page draws only the places that changed

## The rules that bind this work

| Rule | Source | At the end |
|---|---|---|
| "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible" | owner, #131, 2026-12-19 | met, but for the wider cases in decision 9 |
| "don't queue for the build machine unless they absolutely have to" | owner, chat, 2026-12-25 | the work was done in a cloud session; the page itself is still made on the build machine, which has the bundles |
| Nothing is guessed: a time or a memory figure is measured | owner, 2026-12-08 | the times below were measured here on stand-in models; the build machine measures the real page |
| Touch only the files the brief gives | the brief | met |

## Why the page drew every map again

`force=True` came in commit 7989fd97b (29 November): "maps drawn afresh at publish", with the remark "never whatever out/ held". The old key did not cover what the map was drawn from, so a map in `out/` could be wrong while its key stood. Read against the code, the old key left out:

1. `place.json`, `quests.jsonl` and `approaches.json`. The map reads them from the working tree, but the key saw only the committed tree. A map the studio drew from an edit that was later put back had the right key and the wrong content.
2. The draft bundle and the ground bundle as they stand. The key had the bundle's stamp, and a bundle made again by force has the same stamp.
3. The words of the quest things (the quest records) and of the services (the record's gives).
4. The structures' meshes. A kit taken in again can put another mesh under the same name.
5. The code of the ground reader (`tools/places/bundle.py`). Also, a studio left running drew by the code it had loaded and signed the map with the code on disk.

It also held things that could not change a map: the size and time of seven whole tables (one of them, `travel_operator`, is not read), the stock source, which is not read either, and every comment in the drawing code.

## Decisions

1. **Every input is keyed by content**, but for a model that has no readable shape: it has no content to key, so its file's path, size and time stand for it. Otherwise two runs from the same files give the same key on any day. The old key held file times, and the key is written in the page's files, so those files changed whenever the tables were written again.
2. **Of the world's tables, the key holds the rows the map shows.** The place's own name and kind, its stops' routes with the places they reach, and the roads within reach with the first place along each. A record's summary written again draws nothing. A town's new name draws the places that show it, and a point of a road moved beyond what the map shows draws nothing.
3. **What depends on where the structures stand is read after the drawing.** Which roads are in reach depends on the built extent, which is known only once the map is drawn. The centre, the extent, the models and the road ends that a way in was made from are written beside the map in `out/places/maps/seen/<place>.json`, and the next key looks there again. A map with no such file is drawn once more, so the first page after this change draws every place.
4. **The words are keyed as they are shown**, not by the quest files' bytes. A quest changed elsewhere draws no map.
5. **The drawing and the key call the same functions** (`stop_of`, `service_words`, `quest_words`, `thresholds`, `road_lines`), so the key cannot leave out a table row that the drawing takes through them.
6. **The code is keyed as the process loaded it**, by its syntax: `placemap.py` and `bundle.py`, whole. A comment draws nothing. `shape.py` is not in the key: outlines are read from the footprint cache, which a change to how a shape is made renews by raising `FP_VERSION`, as before, and that number is in the key.
7. **A mesh whose file changed is read again** in `footprint`. A long-running studio had the old shape in memory and would have traced it under the new file.
8. **The page still brings each draft bundle level first.** `draft_bundle.build` has its own key and does nothing when it stands. When it does make a bundle again it also draws the map, so before this change such a place was drawn twice.
9. **A file read whole is keyed whole.** A place's own `bases.jsonl`, `refs.jsonl` and `terrain.json` hold some fields no map shows, and a change of those draws that one place. Keying field by field would need a second list of what the drawing reads, which could fall behind it. In the same way any change of code in `placemap.py` or `bundle.py` draws every place, a command-line option included.
10. **A map drawn from a failed read is not kept.** When reading a mesh raises an error, or the ground bundle cannot be opened, the map is still served, and it is drawn again the next time (for the ground, once the bundle opens). `force=True` used to cure this at each publish.
11. **Doors and containers are no longer traced.** The drawing measured their outlines and then always left them out, so a door's new mesh would have drawn every place with that door.

## What the reader found

A reader given no reasons tried to break the first version. It found the failed reads (10), the far road points and unshown names (2), the door meshes (11), a temporary file name that two threads of the studio could share, and tests that passed with the behaviour broken. All are cured, each with a test, but for the thread's file name, which was cured without one. One case is left: a file edited and put back within the seconds a drawing takes can leave the edit in a map whose key stands.

## Measured here

- The old and the new code drew the same map, byte for byte but for the key and the clock, for all 21 drafts in `newworld/places`. The bundles were made up from the committed files, with box meshes, no ground, and the outdoor structures of the large places thinned to about 500 to 1,000. Roads, travel, services, quest things and people were the real ones.
- On the same drafts, finding that a map stands took under 0.1 s. Drawing one took 0.4 to 12.3 s.
- The ground grid is tested on made-up ground only.

## For the build machine to measure

`/usr/bin/time -v` of `python -m tools.newworld.map_page`, twice: the first run draws every place (decision 3), the second draws none. A place drawn both times has a mesh whose reading fails each time (decision 10).

## At the merge, on the build machine (2026-12-25)

Seven places (Gideon, Giovesse, Helstrom, Ysan, Tsonac, outpost-m6-m66, Nenria) drawn by the old code and the new: the same
maps. Asked again, none is drawn, 0.09 to 0.23 s each. Both hold 0.3 GB, so the 3.5 GB of `pages.py owed` is not the maps'.
