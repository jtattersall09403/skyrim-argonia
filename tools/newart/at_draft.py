"""What new art a place owes when it is drafted. usage: python3 -m tools.newart.at_draft <place_id> [--json]

Reads newworld/sources/art/at-draft.json and the place's record in the world database
(newworld/story/data/db/place.jsonl and place_note.jsonl). A row is owed at a place when it matches the record (its
id, its kind, or a word in its notes) and is still open (no `ruling`, no `made`, and the place not in its `made_at`, the
places a row made place by place is done at). A row with `skill` is made by that skill, not by an nw-art action; its
`promise` is the line the place's promise list shows while it is owed (tools/places/promises.py). Prints each owed row with what to
make and, where the owner judges it, the question to post; prints nothing owed otherwise. place-plan runs it at step 3."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROWS = ROOT / "newworld/sources/art/at-draft.json"
DB = ROOT / "newworld/story/data/db"


def _record(place_id: str, db: Path = DB) -> tuple[dict, str]:
    place = next((json.loads(l) for l in (db / "place.jsonl").open() if json.loads(l)["id"] == place_id), None)
    if place is None:
        raise SystemExit(f"no place {place_id} in {db / 'place.jsonl'}")
    notes = " ".join(json.loads(l)["text"] for l in (db / "place_note.jsonl").open() if json.loads(l)["place_id"] == place_id)
    return place, (place.get("summary", "") + " " + notes).lower()


def matches(row: dict, place: dict, text: str) -> bool:
    m = row["match"]
    return (place["id"] in m.get("place_id", []) or place.get("place_kind_id") in m.get("place_kind_id", [])
            or any(w in text for w in m.get("note_words", [])))


def owed(place_id: str, db: Path = DB) -> list[dict]:
    place, text = _record(place_id, db)
    return [r for r in json.loads(ROWS.read_text())["rows"] if r["ruling"] is None and r["made"] is None
            and place_id not in r.get("made_at", []) and matches(r, place, text)]


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) != 1:
        raise SystemExit(__doc__)
    rows = owed(a[0])
    if "--json" in sys.argv:
        print(json.dumps(rows, indent=1))
    elif not rows:
        print(f"{a[0]}: no new art owed")
    for r in rows if "--json" not in sys.argv else []:
        by = f"by the skill {r['skill']}" if r.get("skill") else f"{r['action']} of docs/phases/nw-art.md"
        print(f"{a[0]}: owes {r['id']} ({by}): {r['what']}")
        if r["owner_check"]:
            print("  owner check, posted by owner_inbox --post when the trial is captured: " + r["owner_question"].replace("<place>", a[0]))
