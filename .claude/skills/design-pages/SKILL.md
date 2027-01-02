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
- The page of the kits for every people is made by adding a kit at a time: [the kits' page](kits-page.md), read only for that.
- Pictures we did not make are reference only: they stay on the build VM (`~/.argonia/state/<page>/refs`), never in the repository,
  and the builder's manifest in the repository lists each one's source, author and licence.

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
