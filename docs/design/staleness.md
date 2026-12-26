# What is ever done again

**What has been built stays built, and a change is an edit** (owner, 2026-12-26: "when something is built it stays built, if I ask for something to be
edited then it and only it is edited. There should be absolutely no wholesale rebuilding, rerunning, regenerating, relaying or anything else unless
I've specifically asked for it"). So this page is short. Three kinds of thing are done over what stands: the game's files are written out from what is
stored, the tables and pages are made from them, and the checks look. Nothing else is, whatever code, rule, version, table or record has changed.

## What is built, and what holds it so

| What | Its record | Changed only by | The check that fails anything else |
|---|---|---|---|
| The world: hills, ground, roads, plants, creatures, paint, mist, walking mesh, small dressing | each cell and each road, `tools/newworld/built.py`; `newworld/sources/built_world.json` | `tools/newworld/edit.sh` ([world-build](../../.claude/skills/world-build/SKILL.md)) | `tools/newworld/edit.sh check` |
| A place: its things, rooms, streets, people, walking meshes, collision, street blocks, its kit as taken in | each part, `tools/places/built.py`; `newworld/built/places/<place>.json`, its kit's models `newworld/built/models/`, the kit's last export `newworld/built/exports/` | `python -m tools.places thing` (one thing with all that belongs to it), `furnish --things` (things of a list), `built edit` for a change made in the files ([place-change](../../.claude/skills/place-change/SKILL.md)) | `python -m tools.places built check` |
| A person's face | each face, `tools/places/faces.py` | an edit of that person; `faces edit` | `python -m tools.places.faces check` |
| The far landscape | each tile and file, `tools/newworld/world/farland.py` | `infra/gpu-box/lod.sh edit` ([world-lod](../../.claude/skills/world-lod/SKILL.md)) | `lod.sh check-made` |

Each is kept in the bucket as it is recorded, since nothing here can be made again. The pattern of an edit is the same for all: the thing asked about
changes, with what belongs to it and what depends on it; what it leaves is made good, and its new spot is cleared or fitted; its neighbours stay to the byte.

A tool may keep results between runs to save time. Nothing decides from them that something built is made again: an edit says so, and by name.

## What is written out again, and when

A file is written again when something it holds has changed, and comes out the same bytes where nothing has. What each reads is named as narrowly as its
writer reads it; a file written for a change that cannot reach it is a fault, cured at what it reads
([when a file is written out](../../.claude/skills/world-build/keys.md)).

| File | Written when |
|---|---|
| The world file, its borders, markers, weather, items and map data | what is built or a record it holds changed (`tools/newworld/worldfile.py`) |
| The places' game files | a place was edited: assembled from the stored parts, nothing planned |
| Scenes and quests | a form, or what the form points to in the built places, changed (`tools/questform/places_view.py`) |
| `Argonia.esp` | its YAML or a record it links to changed (`argonia_key`) |
| Compiled scripts | the scripts' sources changed (`pap_key`) |
| The database's tables | the table's own source changed (`tools/newworld/build_keep.py`) |
| The installed mods here and on the play machine | a mod's row changed in a field that is laid, never in its prose (`stack.py list-key`) |
| The world file on the play machine | its digest differs |
| The Atlas, the story explorer, a place's map | what the page shows changed (`tooling/pages.py owed`, `placemap.key`) |

## What is checked, and when

A check may fail a change; it never makes anything. It looks again only at what the change touches, and says what it found on anything else as main's.

| Check | It looks again at |
|---|---|
| The lane check (`make land`) | the tests beside the changed code; of a changed place, the rules the changed things reach (`tools/places/lanecheck.py`) |
| A place's checks | each check whose own reads moved: a full check records what it opened, and the next runs those alone |
| An edit's own checks | the layers it laid; a fault that stood before the edit is not the edit's (`edit.sh faults`) |
| The quests' read-back and their check against the built places | each quest whose form, or whose spots, people, doors and things, changed |
| The game files' checks before an update | the part of each plugin the check reads (`tools/places/plugin_parts.py`) |
| Links between the plugins; the persistent flags | every set of game files as it is made: seconds |
| The shared test after a landing | the steps that read a changed file (`tooling/judged.py`) |
| The no-assets guard | the files a branch adds |

A check that will not stay green over nothing changed is a fault of its tool, cured there with a test. An agent that says something must be checked
whole is asked what truly changed, and for the measurement.
