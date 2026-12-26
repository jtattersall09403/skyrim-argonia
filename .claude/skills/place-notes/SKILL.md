---
name: place-notes
description: The owner's studio notes and edits of a drafted place - reading what his browsers hold, answering each submitted note at once with a narrow change over his open session, the row an answer writes, and proving it by replay, while what he changed stays as he left it. Use whenever the owner has sent notes on a place, has edited one in the studio, or asks for his notes to be actioned.
---

# The owner's notes and edits

Part of step 12 of the place path ([place-system](../place-system/SKILL.md)). The change a note asks for is made by
[place-change](../place-change/SKILL.md) and the skill that owns its subject; this skill says how it is read, answered and closed.

The owner edits the place in the studio; his work is autosaved as he goes and stays his, open, until he chooses to
save and finalise it (finalise applies it, builds, checks and runs `place-lessons`). Saving and finalising are his
alone: an agent never saves or finalises for him, and nothing an agent does waits for either. His notes reach the
notes agent the moment he sends them, with no Save, and the lessons of his fault edits so far are drawn as he goes
(the studio's "Send lessons from my edits now", and each batch of notes he sends, run
`python -m tools.places lessons-now <place>`); each edit is taught once, and his later finalise teaches only the
rest (`docs/design/place-studio.md`, Lessons as you go).

0. Read what his browsers hold and the server does not: `python3 -m tools.places held [<place_id>]` lists the
   work each browser last reported holding unsent (changes and notes per place, and since when) and every batch kept
   in quarantine. Work in his browser sends itself when he next opens the studio, but until it does it is on no disk
   you can read: a place's notes are never called done while `held` names it. A quarantined batch (work whose frame
   of the world could not be told) is placed by hand from its file under `out/places/quarantine/<place_id>/`.
1. Read submitted notes with `python3 -m tools.places notes` (the studio's "submit for agent"; notes he has not
   submitted are his still). Answer each at once with a narrow change by the skill that owns it, landed on main at
   once, and close it with `python3 -m tools.places notes done <place_id> <note id> --reply "<what was done>"` in
   plain English. When the owner asks for his notes to be actioned whether sent or not (an owner issue), his unsent
   notes are answered the same way with `--asked "<where he asked, the issue>"`, which the studio shows him beside
   the reply; without his asking, an unsent note is left alone. A question, or a change larger than a narrow one, is closed with a reply saying what it would
   take, and nothing changes. A note still open past its answer time is named by `notes` and fails `handover`.
2. The notes on his changes (the g-notes in his autosave, `notes --changes`) are answered the same way, at once, over
   his open session: work out the change on a copy of his autosave applied to the place (`edits.apply_save` in a
   scratch checkout, never his file, never committed as his), then land it on main as agent edits; a stroke on a row
   his session touched carries the note it answers (`look commit --answers g8`). When he reloads the tab his session
   replays over the new draft: an op of an answered note keeps the answer, any other op of his wins, on a row you
   answered or changed for any other reason (`edits._rebased`, the studio's mirror); only a row you removed stops
   his replay, so never remove a row his session moved. A change of his own that a check needs on main (a row he removed or
   moved off a way) is delivered the same way: an answer naming his note makes on the draft what his session makes,
   and his op replays as no change. Nothing is left owed until he finalises.
   - Work in your own worktree, never in the main tree the studio serves. His session is the autosave
     (`out/places/autosave/<place_id>.json` under the shared `out/`, read through the worktree's `out` link), which
     runs on past his last named save; his named saves and notes are committed in the place's `edits/` folder, so a
     worktree rebased on `origin/main` has them. Land the answer with `make land GATE_BASE=origin/main` in the worktree, then `tooling/land.sh <worktree>`; the studio
     takes it by itself and his open tab replays his session over it on reload.
   - An answer's row is the row as his session leaves it plus the fix. A row his ops touched under several notes is
     answered once per note (`look commit --answers <note>` each; the real change rides the last, the others keep
     the row as it stands), or his ops of an unanswered note replay over it.
   - A person's, path's, walk's or quest spot's row is answered with `look <place> op <file.json>` (the studio's own
     `person.edit` and kin, `before` the row as it is now), then `look commit --answers <note>`.
   - The studio shows the landed place files: what is on `origin/main` is what he sees once it lands.
   - Prove it: `python3 -m tools.places replay <place_id>` replays his autosave over the draft as the studio does;
     it must show no conflict and no row of his moved without an answer, and the rows changed by answers are
     exactly the ones meant. Look at the replayed scene (a scratch worktree with his autosave applied over the new
     draft), never at the draft alone.
3. What the owner changed stays as he left it, his ground paint (`paint.jsonl` rows `by: owner`) too: a stage never
   writes paint, and an agent's repaint is a new stroke over his, never an edit of his rows.
