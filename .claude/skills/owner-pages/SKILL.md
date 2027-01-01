---
name: owner-pages
description: The Atlas and the story explorer as published pages - how each is built from its sources, checked in a lane, and published and marked on the levelled main tree when a landing leaves it owed. Use when a page is owed, when a page's own generator or script is changed, when a new kind of story file or dialogue store must show, or when a page does not show what main holds.
---

# The owner's pages: the Atlas and the story explorer

Two private pages show the owner what main holds. This skill owns how they are built, checked and published. His notes on them are
picked up by `story-feedback`; the design pages are built and published by `design-pages`; the gallery and the progress charts are
the tick clerk's ([tick-clerk](../../../tooling/tick-clerk.md)).

| Page | Shows | Its generator | Its record |
|---|---|---|---|
| Atlas | the world: relief, water, roads, places, their records and stills, the finished dungeon designs | `tools/newworld/map_page.py`, `map_page.html` | `tools/newworld/atlas.json` |
| Story explorer | the plots, every quest, people, places, spells, every line of dialogue | `tools/newworld/story_explorer.py`, `dialogue_explorer.py` | `tools/newworld/story_explorer.json` (its url with it) |

Both are generated from the sources: never edit a page's data by hand.

## Who publishes

A lane commits its change and lands it; the landing records what main owes (`~/.argonia/state/pages-owed.json`). A lane never
publishes either page and the landing gate never checks one. The tick clerk publishes what is owed at its next run, on the
levelled main tree; the lead does it where the clerk hands the line over. `make check-all WHY=deploy` fails while a page is owed.

## Publish

1. `python3 tooling/pages.py owed --out <a new folder in the scratchpad>` builds each owed page once and prints its url, the
   version to publish over and the changed files, frozen as copies so that a later build changes none of them.
2. `publish_files`, mode patch, with exactly what it printed: the slug, the files, the `base_version`, and `remove` for the files the build has
   dropped. Leave `capabilities` and `icon` out, so the page keeps its database. The server refuses the publish when anyone
   published in between: then read what is live before anything else.
3. `python3 tooling/pages.py mark atlas|explorer --version <the version the publish answered>` records that build as published and
   commits the page's record. Where main moved since the build, the page is owed again for what is newer.

`python3 tooling/pages.py status` says what is owed.

A page is owed only for something the owner would read or see on it. A sentence of a story file that names a script or a command of ours
counts for nothing (`told` in `story_explorer.py`), and a build equal to the published page is marked with nothing to publish.

## Change the Atlas

The Atlas is a page and its files (index.html, js/, css/, places/, stills/, tiles/, designs/, the water files). A change to its code or to
what it shows is checked in the lane before it lands:

1. **Build**: `~/.argonia/venv/bin/python -m tools.newworld.map_page` writes `out/newworld/map`. It refuses water rings that are open
   or off the map, and a heightmap that is not the terrain build's own that the page names (its id, date and heightmap checksum,
   with the height under the pointer).
2. **Test**: `pytest tools/tests/test_atlas_*.py tools/tests/test_newworld_atlas_state.py` (the page's script parses).
3. **Look**: serve `out/newworld/map` with a static server and open it in the browser tools: no console error, the places and
   search work, the water layer on at several zooms. A lane that changed places reads those places' own pages.

## A dungeon's design in the Atlas

A dungeon whose card says `reviewed` or `built` (`newworld/sources/dungeons/<place id>.json`) opens from its place in the Atlas and
from the list "Designed dungeons" on its first page. The dungeon guide says when a design has passed
([section 15](../../../docs/design/dungeon-design.md)). Everything is made from the card and the files that it names, by
`tools/newworld/design_pages/dungeon_pages.py`. The review page shows the same files, so a page's words, maps and code are changed
in one place.

1. **Check** the card: `python3 tools/newworld/dungeon_cards.py check <place id>`, then
   `pytest tools/tests/test_dungeon_pages.py tools/tests/test_paper_play.py`.
2. **Build** the Atlas, as above. Where the world's own files aren't on the machine,
   `~/.argonia/venv/bin/python -m tools.newworld.design_pages.dungeon_pages <an empty folder>` builds the designs alone and prints
   their files.
3. **Look** at 390 and 1280 pixels wide: open the dungeon from its place and from the list, step through three places, show an
   answer, and walk a few steps in a 3D room. Nothing but `designs/list.js` loads before a design is opened.
4. **Publish** with the Atlas. The designs alone can be sent from any machine, as the files that step 2 prints, in patch mode over
   the live version (`get_artifact`). `python3 tooling/pages.py version atlas <the version the publish answered>` then records it,
   and the Atlas stays owed for the rest.

## Change the story explorer

`python3 -m tools.newworld.story_explorer build` writes `out/story-explorer/` (`index.html`, `data/*.json`,
`data/dialogue/*.json`). A new kind of story file is a change to the generator and its test
(`tools/tests/test_newworld_story_explorer.py`).

**The Dialogue page** holds every line the game files are made from, by person, place and quest. `dialogue_explorer.py`, run by the
explorer's build, writes `data/dialogue/` (an index, one file per place, one per quest) from what `tools/dialogue_review/store.py`
collects: talk, quest lines with their prompts, scenes with their outcomes, journal entries and objectives.

- The rows of one topic under one condition are one answer; a greeting's rows are alternatives. People are grouped in a place by
  the people source's `person_role_id`, services, trade and household.
- The build stops unless every store line is on the page exactly once, and the page states the totals.
- Quest lines written for a quest that has no record yet (`story/data/quest_lines/<code>.json` with no
  `newworld/story/quests` record, so no build reads them) are shown under their quest and their speakers, marked "Written, not yet
  in the game" and counted as their own row of the totals.
- A new kind of dialogue store is a change to `store.py`, then to this generator and its test
  (`tools/tests/test_newworld_dialogue_explorer.py`).
