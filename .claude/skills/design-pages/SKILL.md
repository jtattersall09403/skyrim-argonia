---
name: design-pages
description: The private design pages the owner judges with notes and thumbs (the main menu and the interface, the map markers, the kit trials, a drawn local map) - built whole by a builder in the repository, given the notes widget, published, and rebuilt for each round. Use when a design page is made, a new round of one is shown, or one is given notes; what he writes on it is picked up by story-feedback.
---

# The design pages

A design page shows the owner work he judges by eye before anything goes into the game. This skill owns how such a page is built,
given notes and published. His notes and thumbs are picked up, acted on and answered by `story-feedback`. The pages stand in
`tools/newworld/note_pages.json`; `python3 -m tools.newworld.page_notes pages` lists them with each one's slug.

## Build it whole, from its builder

Each page is built by its builder in the repository, the `source` that `note_pages.json` gives it (for the main menu and
interface, `python3 -m tools.newworld.design_pages.ui_design`). The builder makes each section from what it shows, so a new round
replaces a section by changing it in the builder and building again. A page is never built from a scratch folder or edited only on
its published copy: a scratch folder is deleted by the tidy, and a page without its builder can only be patched.

- A page made of many files (the kit trials: `python3 -m tools.newworld.design_pages.kit_trials`) has its pictures beside it. An
  artifact holds at most 512 files, so a builder packs a section's pictures into one fragment file the page fetches as the reader
  nears it, and writes `publish.json` (the files to send and the old files to remove) beside its out folder.
- The page of the kits for every people (issue 168) is made by adding a kit at a time: below.
- Pictures we did not make are reference only: they stay on the build VM (`~/.argonia/state/<page>/refs`), never in the repository,
  and the builder's manifest in the repository lists each one's source, author and licence.

## A kit onto the kits' page

The page is `tools/newworld/design_pages/people_kits.py`. A kit goes on it
as it stands, whatever its scores, each scene and room with its own.

A version of an artifact holds 256 MiB, so each kit stands on a page of its own, all of one look, never at a lower quality. Which kit
is on which page is the `kits` of the `people-kits` rows in `tools/newworld/note_pages.json`; every page lists all twelve kits
with how many of each pass, and a kit on another page is a link to it. A new page is a new row, made private with `db` and
`user` declared, its slug and link written in the row before the pages are made. Textures alike in several scenes of a page
are stored once for the page.

1. **Its session has pushed its export** (`python tools/export.py push show-<kit>` in the kit repository), made at the commit
   he should see. He sees every scene of its `scenes.json` as it stands, finished or not. The scene's first view is its
   picture on the page, and each room has at least two views.
2. **Add it**, one command, about a minute a scene:
   `~/.argonia/venv/bin/python -m tools.newworld.design_pages.people_kits add <kit>`. It fetches the export and checks it by
   hash, reads the game's and the mods' own furniture and loose things, packs each scene for the 3D walk with them, opens every
   door both ways, and makes the page again with the pictures it had; a scene that is new to the page gets its first picture. A scene
   that packs to the very bytes the page has is not walked again (`--whole` walks all, and every picture is owed). The page says under a scene that its walk is newer than
   its pictures until step 5. `--scenes a,b` chooses the scenes; `--checkout DIR` takes a checkout that has the kit built where no export is pushed
   (`ARGONIA_EXPLORER=<a checkout of the kit repository's main>` packs it with today's explorer). `--same-pictures` makes the 3D walk
   alone again, when the explorer has changed and the kit has not, and `--again a,b` with it only the scenes that hold what the
   change is about, the others staying as they are on the page.
   - It stops at a fault of a scene and puts nothing on the page: the cure is in `docs/explorer.md` of the kit repository.
   - `NOTE: ... has moved since its export` means the page would show the older state. Where only its rooms' furnishing and records changed, `--latest` takes the branch's
     records with the export's models; where models changed, the session pushes a new export.
   - **The scores** come with it, from the readings on the kit's branch (`docs/identities/<kit>/studies`), and the view each score is
     of. When a reading is newer than the page and the scenes are the same, `people_kits scores [<kit>]` takes the scores again and
     nothing else; when the export is newer than the page as well, `add` the kit again, so that a score stands beside what was read. A line `was read and is no scene or room
     on the page` names a study whose `of` in the kit's `studies.json` is spelt otherwise than the scene or room, or a scene not
     added. A place without a reading stands as not scored yet.
3. **Look at it** in a browser before it is published: `python3 -m http.server -d out/newworld/<page>`, one scene of each kit
   walked, in by a door and out again, and one page of pictures at a phone's width. After a change to the walk itself, walk it by
   touch as well, at the sizes of his phone, an Honor Magic V5 (about 353 by 792 folded and 724 by 784 open, each upright and on its
   side, and folded while the thumb is on the stick), and by mouse as on his Mac. His rule for both: the full picture, nothing lowered.
   A headless browser draws in software and takes every core: one at a time, under `nice -n 19`, a minute at most.
4. **Publish** the calls of `out/newworld/<page>-publish.json` in their order, each one `publish_files` call in patch mode
   with its `files` and `remove`, the page itself in the last with its `title`. Then `people_kits published --page <page>`, so
   that the next list has only what changed. The scores of all twelve stand on every page: when they change, every page is
   published. `people_kits drop <kit>` takes a kit off again.
5. **Draw what is owed**, when every kit that waits has been added and published: `people_kits draw <kit>` (with the same `--checkout`).
   It draws the views and rooms whose packed bytes changed and no others, in their designed light and with the game's own furniture
   (`placing stills`), about a quarter of a minute a view; then look at them and publish the page again.
   - `NOT DRAWN`, and an end with 1, names each one that could not be made, its reason above: the page has the picture it had. A texture that the export lacks is
     painted by the kit's own command and goes into its next export; then `draw` again.
   - What it says of a room's furniture (a bed with no place, a thing that would fall) goes back to the kit's session
     (`place-kit-session`); the picture is drawn with what does stand.
   - `is N in 100 black` of a view: look at it. An eye badly placed is the session's to move; a room lit only by the visitor's own
     lamp has its picture from the furnished drawing, and the black one is taken off.

The 3D walk's code is one copy for every kit, the kit repository's main, taken afresh whenever the page is made; `ARGONIA_VIEWER=<folder>`
tries another before it is there.

The furniture, the containers and the loose things of the 3D walk are the game's and the mods' own models, which the owner has allowed
on these private pages and nowhere else (issue 168). `held_models.py` reads them from the installed mods into
`~/.argonia/state/people-kits/held`, and the kit repository's `explore.py --library` packs them, each at the pose the kit gives
it. So no model, texture or picture of the game's goes into either repository, and no such page is ever shared. `add` refuses a texture that
is neither the kit's, the explorer's nor of that folder. A thing whose texture no installed mod holds stands in its own shape in
plain wood, and one whose model cannot be read as a plain grey block of its measured size: `add` tells each with its reason, and the
page counts the blocks under the scene. Plants are the explorer's own. His words on the page are plain: a scene's `title` and
`line` are read by him, so a word of ours in them is cured in the kit's `scenes.json`.

He submits by kit or all together: the documents `done-<kit>` and `done` of the page's collection `notes` say when, and what he
has written by then is acted on at once.

## Give it notes

`python3 -m tools.newworld.page_notes inject <built.html> <out.html> --page <key> --round <r>` adds the widget
(`tools/newworld/page_notes.js`) and an id on every picture, card and paragraph. Drafts, batches and draft replies live in the
artifact's own database, apart from the page's html, so a new round never loses a note. Each new round is injected the same way;
picture ids come from the file names and labels, so notes stay pinned.

A new page gets its row in `note_pages.json` in the same commit.

## Publish it

1. The first time, publish the page and declare the `db` and `user` capabilities (`declare_capabilities` with
   `{"db": {}, "user": {}}`, which also gives a page with no runtime contract the current one). An artifact that exists already
   is given them before the page that uses them is published.
2. Every later round is a new version of the same artifact, over its live version. A page of many files is sent from its out folder
   with `publish_files` in patch mode, naming only the files its `publish.json` lists.
